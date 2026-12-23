"""Run with Python 3 from any directory to regenerate results.md."""
from itertools import product
from pathlib import Path
from statistics import median
import json
import sys

here = Path(__file__).resolve().parent
lazy = sys.argv[1:] == ["--lazy"]
if sys.argv[1:] and not lazy:
    raise SystemExit("usage: reduce.py [--lazy]")
if lazy:
    here = here.parent / "lazy"
seeds = (17, 42, 73)
targets = ("chrome", "native")
methods = [s + "-" + k for k in ("plain", "index", "lazy" if lazy else "rebuild")
           for s in ("adapton", "peer")]
rows = {}
for width, kind in product((64, 512), ("near", "far", "uses")):
    times, work = {}, {}
    for line in (here / f"{width}-{kind}.txt").read_text().splitlines():
        tag, data = line.split(" ", 1)
        if tag not in ("TRACE", "WORK"):
            continue
        w, k, seed, *rest, method, values = json.loads(data)
        assert (w, k) == (width, kind) and len(values) == 129
        if tag == "TRACE":
            rotation, target = rest
            key = (seed, rotation, target, method)
            assert key not in times and 0 < values[0] and values == sorted(values)
            times[key] = values
        else:
            assert not rest and (seed, method) not in work and values[0][1] == 50000
            work[seed, method] = values
    assert set(times) == set(product(seeds, range(6), targets, methods))
    assert set(work) == set(product(seeds, methods))
    for seed, method in work:
        baseline = "adapton-plain" if method.endswith("plain") else "adapton-index"
        if method.endswith("lazy"):
            baseline = "adapton-lazy"
        assert work[seed, method] == work[seed, baseline]
    operations = "AAARMMRR" if kind == "uses" else "BAARMMRB"
    for target, method in product(targets, methods):
        def ms(fn):
            return median(median(fn(times[s, r, target, method]) for r in range(6))
                          for s in seeds) / 1000
        def total(op):
            return ms(lambda v: sum(v[i+1]-v[i] for i in range(128)
                                    if operations[i % 8] == op))
        slots = median(sum(pair[1] for pair in work[s, method][1:]) for s in seeds)
        rows[target, width, kind, method] = (
            ms(lambda v: v[-1]), ms(lambda v: v[0]), ms(lambda v: v[-1]-v[0]),
            *(total(op) if op in operations else None for op in "ARMB"), slots)

out = ["# Scope through edit 128", "",
       "Lower is better. Each time is in ms. Session includes opening and all repairs. "
       "Each operation column totals the repairs of that kind over the session. "
       "Independent medians need not add up. Slots count checker rescans during repairs, "
       "excluding index maintenance. [Method and interpretation](README.md)", ""]
for target, title in zip(targets, ("Chrome after js_of_ocaml", "Native OCaml")):
    out.extend(["## " + title, ""])
    for width, kind in product((64, 512), ("near", "far", "uses")):
        out.extend([f"### {width} base names · {kind}", "",
                    "| Client | Session | Opening | Repairs | Add | Remove | Move | Binding | Slots |",
                    "|---|---:|---:|---:|---:|---:|---:|---:|---:|"])
        for method in sorted(methods, key=lambda m: rows[target, width, kind, m][0]):
            *values, slots = rows[target, width, kind, method]
            client = method.replace("peer", "Incremental").replace("adapton", "Adapton").replace("-", " · ")
            cells = ["—" if v is None else f"{v:.2f}" for v in values]
            out.append("| " + " | ".join([client, *cells, f"{slots:,}"]) + " |")
        out.append("")
(here / "results.md").write_text("\n".join(out))
