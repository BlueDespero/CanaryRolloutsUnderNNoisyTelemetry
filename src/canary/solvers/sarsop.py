"""SARSOP (Kurniawati, Hsu & Lee, RSS 2008) via the prebuilt ``pomdpsol.exe``.

The binary comes from Julia's SARSOP_jll (APPL 0.96, JuliaPOMDP fork) and is
installed by ``scripts/fetch_sarsop.py``. That build crashes on Cassandra
``.pomdp`` files, so models are written as ``.pomdpx`` with explicit numeric
tables (one full-table entry per action, no ``uniform``/``identity`` keywords).
SARSOP is deterministic unless ``--randomization`` is passed, so runs are
reproducible without a seed.
"""

from __future__ import annotations

import os
import re
import subprocess
import tempfile
import time
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from pathlib import Path

import numpy as np

from canary.pomdp import TabularPOMDP
from canary.solvers.alpha import AlphaVectors

# Repository checkout layout (src/canary/solvers -> repo root). Override with CANARY_SARSOP_DIR
# when the package is not run from an editable checkout.
SARSOP_DIR = Path(
    os.environ.get("CANARY_SARSOP_DIR", Path(__file__).resolve().parents[3] / "tools" / "sarsop")
)
_STATE, _ACTION, _OBS = "s", "a", "o"


def default_binary() -> Path:
    return SARSOP_DIR / ("pomdpsol.exe" if os.name == "nt" else "pomdpsol")


def is_available(binary: Path | None = None) -> bool:
    return (binary or default_binary()).is_file()


def _numbers(arr: np.ndarray) -> str:
    return " ".join(repr(float(x)) for x in np.ravel(arr))


def _names(prefix: str, n: int) -> str:
    return " ".join(f"{prefix}{i}" for i in range(n))


def write_pomdpx(model: TabularPOMDP, path: Path) -> None:
    """Write ``model`` as a flat .pomdpx file (one state, observation and action variable)."""
    S, A, Z = model.n_states, model.n_actions, model.n_observations

    def entry(instance: str, body: str, table: str = "ProbTable") -> str:
        return f"<Entry><Instance>{instance}</Instance><{table}>{body}</{table}></Entry>"

    def block(tag: str, var: str, parent: str, entries: list[str]) -> str:
        return (
            f"<{tag}><Var>{var}</Var><Parent>{parent}</Parent><Parameter type=\"TBL\">"
            + "".join(entries)
            + f"</Parameter></{tag}>"
        )

    actions = range(A)
    xml = "\n".join(
        [
            '<?xml version="1.0" encoding="ISO-8859-1"?>',
            '<pomdpx version="0.1" id="canary">',
            f"<Discount>{model.gamma!r}</Discount>",
            "<Variable>",
            f'<StateVar vnamePrev="s_0" vnameCurr="s_1" fullyObs="false">'
            f"<ValueEnum>{_names(_STATE, S)}</ValueEnum></StateVar>",
            f'<ObsVar vname="obs"><ValueEnum>{_names(_OBS, Z)}</ValueEnum></ObsVar>',
            f'<ActionVar vname="act"><ValueEnum>{_names(_ACTION, A)}</ValueEnum></ActionVar>',
            '<RewardVar vname="rew"/>',
            "</Variable>",
            "<InitialStateBelief>"
            + block("CondProb", "s_0", "null", [entry("-", _numbers(model.b0))])
            + "</InitialStateBelief>",
            "<StateTransitionFunction>"
            + block("CondProb", "s_1", "act s_0",
                    [entry(f"{_ACTION}{a} - -", _numbers(model.T[a])) for a in actions])
            + "</StateTransitionFunction>",
            "<ObsFunction>"
            + block("CondProb", "obs", "act s_1",
                    [entry(f"{_ACTION}{a} - -", _numbers(model.O[a])) for a in actions])
            + "</ObsFunction>",
            "<RewardFunction>"
            + block("Func", "rew", "act s_0",
                    [entry(f"{_ACTION}{a} -", _numbers(model.R[:, a]), "ValueTable") for a in actions])
            + "</RewardFunction>",
            "</pomdpx>",
        ]
    )
    Path(path).write_text(xml, encoding="ascii")


def read_pomdpx(path: Path) -> dict[str, np.ndarray | float]:
    """Read back a file written by :func:`write_pomdpx` (for round-trip tests)."""
    root = ET.parse(path).getroot()
    S = len(root.find("Variable/StateVar/ValueEnum").text.split())
    A = len(root.find("Variable/ActionVar/ValueEnum").text.split())
    Z = len(root.find("Variable/ObsVar/ValueEnum").text.split())

    def tables(section: str, tag: str) -> list[np.ndarray]:
        return [np.array(e.text.split(), dtype=float) for e in root.iter(section) for e in e.iter(tag)]

    return {
        "gamma": float(root.find("Discount").text),
        "b0": tables("InitialStateBelief", "ProbTable")[0],
        "T": np.stack(tables("StateTransitionFunction", "ProbTable")).reshape(A, S, S),
        "O": np.stack(tables("ObsFunction", "ProbTable")).reshape(A, S, Z),
        "R": np.stack(tables("RewardFunction", "ValueTable")).T.reshape(S, A),
    }


def read_policy(path: Path) -> AlphaVectors:
    """Parse SARSOP's XML policy: one ``<Vector action=...>`` per alpha vector."""
    vectors = list(ET.parse(path).getroot().iter("Vector"))
    actions = np.array([int(v.attrib["action"]) for v in vectors])
    alphas = np.array([[float(x) for x in v.text.split()] for v in vectors])
    return AlphaVectors(alphas=alphas, actions=actions)


@dataclass(frozen=True)
class SarsopResult:
    policy: AlphaVectors
    lower: float  # SARSOP's lower bound at b0 (value of the returned policy)
    upper: float  # SARSOP's upper bound at b0
    converged: bool  # target precision reached (False after a timeout)
    seconds: float
    log: str

    @property
    def gap(self) -> float:
        return self.upper - self.lower

    @property
    def relative_gap(self) -> float:
        return self.gap / max(abs(self.upper), abs(self.lower), 1e-12)


_SUMMARY = re.compile(
    # The summary table SARSOP prints after "SARSOP finishing": header, rule, one data row
    # "Time #Trial #Backup LBound UBound Precision #Alphas #Beliefs".
    r"SARSOP finishing.*?\|LBound\s*\|UBound\s*\|[^\n]*\n-+\n"
    r"\s*\S+\s+\d+\s+\d+\s+(\S+)\s+(\S+)\s",
    re.S,
)


def parse_bounds(log: str) -> tuple[float, float]:
    """Lower and upper bound at b0 from the summary table SARSOP prints when it finishes."""
    match = _SUMMARY.search(log)
    if match is None:
        raise RuntimeError(f"could not find SARSOP's final bounds in its output:\n{log}")
    return float(match.group(1)), float(match.group(2))


def solve(
    model: TabularPOMDP,
    precision: float = 1e-4,
    timeout: float = 60.0,
    binary: Path | None = None,
) -> SarsopResult:
    """Solve ``model`` with SARSOP and return its policy and final bounds at b0.

    ``precision`` is SARSOP's absolute target gap at b0 (its default is 1e-3).
    A run that hits ``timeout`` still writes a policy; check ``converged`` and
    ``relative_gap`` rather than trusting it blindly.
    """
    model.validate()
    binary = binary or default_binary()
    if not is_available(binary):
        raise FileNotFoundError(f"{binary} not found; run scripts/fetch_sarsop.py")
    with tempfile.TemporaryDirectory(prefix="sarsop_") as tmp:
        model_path, policy_path = Path(tmp, "model.pomdpx"), Path(tmp, "out.policy")
        write_pomdpx(model, model_path)
        start = time.perf_counter()
        try:
            # pomdpsol checks --timeout only between iterations, so also bound the process.
            run = subprocess.run(
                [str(binary), str(model_path), "--precision", repr(precision),
                 "--timeout", repr(timeout), "--output", str(policy_path)],
                capture_output=True, text=True, cwd=tmp, timeout=2 * timeout + 30,
            )
        except subprocess.TimeoutExpired as exc:
            raise RuntimeError(f"pomdpsol did not exit within {2 * timeout + 30:.0f}s") from exc
        seconds = time.perf_counter() - start
        if run.returncode != 0 or not policy_path.is_file():
            raise RuntimeError(f"pomdpsol failed ({run.returncode}):\n{run.stdout}\n{run.stderr}")
        policy = read_policy(policy_path)
    lower, upper = parse_bounds(run.stdout)
    return SarsopResult(
        policy=policy, lower=lower, upper=upper,
        converged="target precision reached" in run.stdout,
        seconds=seconds, log=run.stdout,
    )
