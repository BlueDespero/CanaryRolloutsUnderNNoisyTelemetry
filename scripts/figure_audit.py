"""Decision D69, T5: smallest text size of each paper figure once printed in the IEEE two-column layout.

Reads every PDF in paper/figures, takes its width and the smallest font size in its content
streams, and scales it to the printed width: 7.16 in for full-width figures (figure*), 3.5 in for
one column. Below 6 pt is flagged SMALL. Usage: uv run python scripts/figure_audit.py [paper/figures]
"""
import pathlib
import re
import sys
import zlib

TARGET = {"model_diagram": 7.16, "scorecard": 7.16, "policy_map_row": 7.16, "belief_traces_vs_sprt": 7.16, "realdata_forest": 7.16}  # figure*; others one column
for p in sorted(pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "paper/figures").glob("*.pdf")):
    b = p.read_bytes()
    mb = re.search(rb"/MediaBox\s*\[\s*([\d.]+)\s+([\d.]+)\s+([\d.]+)\s+([\d.]+)", b)
    w_in = (float(mb.group(3)) - float(mb.group(1))) / 72
    sizes = []
    for m in re.finditer(rb"stream\r?\n(.*?)\r?\nendstream", b, re.DOTALL):
        try:
            s = zlib.decompress(m.group(1))
        except zlib.error:  # an uncompressed stream
            s = m.group(1)
        sizes += [float(x) for x in re.findall(rb"/\w+\s+([\d.]+)\s+Tf", s)]
    t = TARGET.get(p.stem, 3.5)
    scale = t / w_in
    mn = min(sizes) if sizes else float("nan")
    eff = mn * scale
    flag = "OK" if eff >= 7 else ("WARN" if eff >= 6 else "SMALL")
    print(f"{p.stem:<22} pdf {w_in:4.2f} in -> printed {t:4.2f} in (x{scale:.2f}); smallest text {mn:4.1f} pt -> {eff:4.1f} pt {flag}")
