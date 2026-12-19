# Adapton implementation notes

[Browse the report index](https://adapton.github.io/adapton-reports/) · [Related work by year](related-work/README.md)

This repository publishes the Adapton report series. Reports compare implementation choices and measure their costs. The [consensus process](https://github.com/Adapton/adapton-consensus/blob/main/WORKFLOW.md) checks whether the ports produce the agreed outputs and computation histories. Timing results do not determine adoption.

## Publishing

Edit a report under `reports/NNN/` and its generator if present. Add new reports to [the series index](reports/series.json). A report uses its first SVG as the index thumbnail. Keep the blurb under 51 words.

Run `python3 tools/make_report_site.py _site` and serve the result with `python3 -m http.server --directory _site`. Pull requests build the static pages. Merging into main publishes them with GitHub Actions. Retrying the deploy job reuses the build artifact.

## Reproducing the experiments

Start with the report’s experimental setup and the scripts and data in its study directory. Use the revisions recorded for that study when rerunning benchmarks. For studies imported from [adapton-consensus](https://github.com/Adapton/adapton-consensus), use the original driver and oracle paths in a matching checkout. Publishing the checked-in pages requires only Python.

Follow the [drawing conventions](https://github.com/Adapton/adapton-consensus/blob/main/standard/README.md#drawing-a-demanded-computation-graph) for diagrams of demanded computation graphs.
