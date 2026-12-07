"""Flag numbers in the paper's prose that no fact sheet or result file contains (critique only; edits nothing).

Reads the body of main.tex (from \\begin{document}, LaTeX comments, labels, references, citations, file names
and \\input'ed tables skipped) and looks up every number with at least two significant characters in:
paper/NUMBERS.md, paper/CLAIMS.md, results/<cal>_findings.md, results/<cal>/*.md, paper/tables/*.tex
(as text). A number is "found" if it appears as a token there. With --csv, a number also counts as found if some
value in results/<cal>/*.csv (or 100 times it) rounds to it; that is lenient (the CSVs hold many thousands of
values, so most short numbers match by chance) and only useful to look up where a number came from.

Usage: CANARY_CALIBRATION=iter5r uv run python scripts/check_paper_numbers.py [path/to/main.tex] [--csv]
Writes nothing; prints the unmatched numbers with line numbers and context.
"""

from __future__ import annotations

import os
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
CAL = os.environ.get("CANARY_CALIBRATION", "iter5r")
NUM = re.compile(r"(?<![\w.])(\d{1,3}(?:,\d{3})+|\d+(?:\.\d+)?)(?![\w])")
SKIP_CMDS = re.compile(r"\\(?:label|ref|eqref|cref|Cref|cite[tp]?|input|include|includegraphics|url|href)"
                       r"(?:\[[^\]]*\])?\{[^}]*\}")


def prose_lines(tex: Path) -> list[tuple[int, str]]:
    lines = tex.read_text(encoding="utf-8").splitlines()
    start = next((i for i, s in enumerate(lines) if r"\begin{document}" in s), 0)
    out = []
    for i, s in enumerate(lines[start:], start + 1):
        s = re.sub(r"(?<!\\)%.*", "", s)
        s = SKIP_CMDS.sub(" ", s)
        s = re.sub(r"\\(?:vspace|hspace|resizebox|setlength)\{[^}]*\}", " ", s)
        s = re.sub(r"\[(?:width|height)=[^\]]*\]", " ", s)
        if s.strip():
            out.append((i, s))
    return out


def text_tokens() -> set[str]:
    srcs = [ROOT / "paper/NUMBERS.md", ROOT / "paper/CLAIMS.md", ROOT / f"results/{CAL}_findings.md"]
    srcs += sorted((ROOT / "results" / CAL).glob("*.md")) + sorted((ROOT / "paper/tables").glob("*.tex"))
    toks: set[str] = set()
    for p in srcs:
        if p.exists():
            toks |= {m.replace(",", "") for m in NUM.findall(p.read_text(encoding="utf-8"))}
    return toks


def csv_values() -> np.ndarray:
    vals = []
    for p in sorted((ROOT / "results" / CAL).glob("*.csv")):
        try:
            df = pd.read_csv(p, low_memory=False)
        except (pd.errors.ParserError, UnicodeDecodeError, ValueError) as e:
            print(f"  (skipped {p.name}: {e})")
            continue
        v = df.select_dtypes("number").to_numpy(dtype=float).ravel()
        vals.append(v[np.isfinite(v)])
    v = np.abs(np.concatenate(vals)) if vals else np.array([])
    return np.unique(np.concatenate([v, 100 * v]))


def matches_csv(token: str, values: np.ndarray) -> bool:
    x = float(token)
    decimals = len(token.split(".")[1]) if "." in token else 0
    half = 0.5 * 10.0**-decimals
    i = np.searchsorted(values, x - half)
    return i < len(values) and values[i] < x + half - 1e-12


def trivial(token: str) -> bool:
    """Small integers, years and section-like numbers are not facts worth checking."""
    if "." in token:
        return False
    n = int(token)
    return n <= 10 or 2000 <= n <= 2030


def main() -> None:
    args = [a for a in sys.argv[1:] if a != "--csv"]
    tex = Path(args[0]) if args else ROOT.parent / "pomdp-canary-paper" / "main.tex"
    toks = text_tokens()
    values = csv_values() if "--csv" in sys.argv else np.array([])
    unmatched, checked = [], 0
    for ln, s in prose_lines(tex):
        for m in NUM.finditer(s):
            t = m.group(1).replace(",", "")
            if trivial(t):
                continue
            checked += 1
            if t in toks or matches_csv(t, values):
                continue
            ctx = s[max(0, m.start() - 40): m.end() + 40].strip()
            unmatched.append((ln, m.group(1), ctx))
    print(f"{tex}: {checked} numbers checked, {len(unmatched)} not found in the fact sheets or results ({CAL})")
    for ln, t, ctx in unmatched:
        print(f"  line {ln}: {t:>8}   ...{ctx}...")


if __name__ == "__main__":
    main()
