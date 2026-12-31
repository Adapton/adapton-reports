# Adapton implementation notes

[Browse the report index](https://adapton.github.io/adapton-reports/) · [FAQ](https://adapton.github.io/adapton-reports/faq/) · [Design patterns](https://adapton.github.io/adapton-reports/design-patterns/) · [Benchmarks, papers and backlog](BENCHMARKS.md) · [Related work by year](related-work/README.md)

This repository publishes the Adapton report series. Reports compare implementation choices and measure their costs. The [consensus process](https://github.com/Adapton/adapton-consensus/blob/main/WORKFLOW.md) checks whether the ports produce the agreed outputs and computation histories. Timing results do not determine adoption.

## Reading comparisons

**Demanded** is Adapton’s demand-driven (DD) API. Force a result when needed. **Standing** keeps an observation registered across edits. Fresh measures recomputation. See the [terminology guide](TERMINOLOGY.md) for raw driver labels and the [same repairs compared with two baselines](https://adapton.github.io/adapton-reports/041/#next).

[Botanical artwork gallery](https://adapton.org/art/) · [Anderson studies and rebuild instructions](reports/039/README.md)

## Publishing

Follow [Writing a performance report](PERFORMANCE-REPORTS.md) for the report structure and pre-publication checklist. See [Derek Dreyer’s writing advice](DREYER.md) for revising the argument, paragraphs and sentences.

Edit a report under `reports/NNN/` and its generator if present. Add new reports to [the series index](reports/series.json). Choose the index illustration in [report_thumbnails.py](tools/report_thumbnails.py). Keep the blurb under 51 words.

### Building the site and List of Figures

The first command builds the report pages, adds missing figure anchors to the
published copies, and writes a static [List of Figures](https://adapton.github.io/adapton-reports/figures/)
and its rendering manifest. Run the remaining steps to populate and check
the images. Use a Python environment with Playwright and Google Chrome on PATH
(or set `CHROME` to the browser executable). Without Chrome, install Chromium
with `python3 -m playwright install chromium` after installing Playwright.

```sh
python3 tools/make_report_site.py _site
python3 -m pip install playwright==1.55.0
python3 tools/render_figures.py _site
python3 tools/check_figures.py _site
python3 -m http.server --directory _site
```

To review a pull request without building locally, open the **Reports** run
in GitHub Actions, download the **report-preview** artifact and extract the ZIP.
Open `figures/index.html` to compare images, or browse the PNGs in the same
folder. The preview expires after 14 days.

Open `/figures/` for the index and `/sitemap.xml` for the image sitemap.
Pull requests render and check the images. Only main can deploy to Pages.

The generator reads SVG figures from each numbered report's index and its
top-level HTML companions, including inline diagrams and SVG image references.
It omits thumbnails, unused assets, legend swatches and study subdirectories.
When a script creates a chart from an empty container, register that container
in `HOSTS` in `tools/figures.py`. The renderer captures the default light-theme
view. See `variant` for grouping related charts. Each group quotes the text
around its first view, with a short rule marking the figure's position.
Keep generated images and the manifest in `_site`.

### Updating the illustrated overview

Edit [the figure selections and excerpts](tools/key_figures.json). The overview has its
own [chapter text](tools/overview-story.json), [Standing discussion](tools/overview-standing.html)
and [interactive trace](tools/overview-demo.js). Keep the section IDs stable. After exporting,
run `python3 tools/test_overview.py ../adapton-homepage` with Playwright and Chromium installed. The first section
introduces the graph. The next five also appear at the top of the List of
Figures. Use a source filename, author-supplied SVG ID or unique alt text to
identify an illustration within its report. Keep its public `id` stable.
Missing or ambiguous matches and stale excerpts stop the build.

After rendering, run `python3 tools/test_key_figures.py _site`. To refresh
[the overview](https://adapton.org/overview/), use a clean checkout of
`Adapton/adapton-homepage` on a branch based on `gh-pages`. Run
`python3 tools/export_overview.py _site ../adapton-homepage` with that path.
Review the generated `overview/` directory and `sitemap.xml` there and open
a homepage PR. Publish any new report anchors before the homepage links to
them. The exported page includes local PNG and SVG copies, so it works offline.

## Reproducing the experiments

Start with the report’s experimental setup and the scripts and data in its study directory. Use the revisions recorded for that study when rerunning benchmarks. For studies imported from [adapton-consensus](https://github.com/Adapton/adapton-consensus), use the original driver and oracle paths in a matching checkout. Publishing the checked-in pages requires only Python.

Follow the [drawing conventions](https://github.com/Adapton/adapton-consensus/blob/main/standard/README.md#drawing-a-demanded-computation-graph) for diagrams of demanded computation graphs.

### Crossover explorers

Follow [Report 019](https://adapton.github.io/adapton-reports/019/#explorer). Before the plot, explain every line under its exact legend name and link to the implementation. Say what each method receives, builds, retains and repeats on an edit. Identify the baseline, what edit zero charges, what later points accumulate and any shared starting measurements. Keep optional lines and alternate selections covered. Link changing legend labels back to the corresponding explanations.

For chunking experiments, follow [Design patterns](https://adapton.github.io/adapton-reports/design-patterns/). Sweep local symbol level thresholds and report the observed chunk sizes. Label any fixed-count controls separately.

See [Porting performance optimizations](OPTIMIZATIONS.md) for reusable techniques, counterexamples and checks across implementations.
