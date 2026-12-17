# Report 012 · Merge-sort crossover explorer

From the repository root run `python3 tools/ms12/report.py`, then
`python3 tools/make_report_site.py _site`. The report is self-contained.

[sources.json](sources.json) identifies each upstream commit. The ten
block-based ports and Lean 4 supply 120 observations apiece. Each plotted
point is the median of five elapsed totals at that checkpoint. The raw
observations are in [raw](raw/). The individual repositories document
each timed region, toolchain and verification procedure.

Rust and Fumola supply projected cost lines for the two K settings per
input size shown in their READMEs. Their published plots include numeric
axis labels and rounded SVG coordinates. We extract both endpoints and
validate the intermediate points against the line. The converted times
and fractional ties are approximate. No additional extrapolation is shown.

To refresh the snapshot, check out the revisions in sources.json into
a directory containing ml, rs, lean, hs, rkt, mo, ts, py, scala, swift,
jl and ex. Pass that directory and the Fumola checkout to
`python3 tools/ms12/collect.py PORTS FUMOLA`. Inspect the source changes
and regenerate the report. SVG collection reads the coordinate data
from Git without rendering the figures or downloading assets at runtime.
