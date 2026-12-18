# Adapton implementation notes

[Browse the report index](https://adapton.github.io/adapton-reports/) · [Related work by year](related-work/README.md)

This repository publishes the Adapton report series. The [consensus repository](https://github.com/Adapton/adapton-consensus) maintains the standard, drivers and conformance histories.

## Publishing

Edit a report under `reports/NNN/` and its generator if present. Add new reports to [the series index](reports/series.json). A report uses its first SVG as the index thumbnail. Keep the blurb under 51 words.

Run `python3 tools/make_report_site.py _site` and serve the result with `python3 -m http.server --directory _site`. Pull requests build the static pages. Merging into main publishes them with GitHub Actions. Retrying the deploy job reuses the build artifact.

## Reproducing the experiments

The standalone HTML pages, recorded data and report generators came from [adapton-consensus](https://github.com/Adapton/adapton-consensus/tree/b4f291950d7a25a2ff108367b2ec71239da826a7). The archived study scripts retain their original driver paths. For scripts that require drivers or oracles, use that pinned checkout and copy the study directory into its matching location. Report 009 also needs the external Hazel corpus for full regeneration. Publishing the checked-in pages requires only Python.

Regenerate Report 010 directly from the archived trials with `python3 tools/tc10/report.py`. The drawing conventions live in the [standard](https://github.com/Adapton/adapton-consensus/blob/main/standard/README.md#drawing-a-demanded-computation-graph).
