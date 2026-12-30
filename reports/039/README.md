# Rebuilding the Anderson studies

From the reports repository root, run `python3 reports/039/render.py /path/to/adapton-rs /path/to/adapton-ml` with Python 3.10+ and Pygments. Both checkouts must contain the commits pinned in the renderer. Then run `python3 tools/make_report_site.py _site`.

Edit the individual reports’ article.html files and their section fragments. The shared template, renderer, original plot files and executable editor model live in 039. New pages refer to those paths so published asset links keep working. The renderer maps the original section and figure IDs to the new pages. Keep those IDs stable. Check the links from 039 and the copy buttons on all four pages after rebuilding.

## Maintaining the four studies

| Report | Question |
|---|---|
| [039](https://adapton.github.io/adapton-reports/039/) | Which dissertation workloads have checked Adapton counterparts? Distinguish invariant maintenance from trace repair. |
| [040](https://adapton.github.io/adapton-reports/040/) | What does one worker spend on construction, repair and collection? Compare PSAC++ with adapton-rs using each system’s own Fresh. |
| [041](https://adapton.github.io/adapton-reports/041/) | What changes between Demanded and Standing, and when the caller also reads the left half? |
| [042](https://adapton.github.io/adapton-reports/042/) | When do fewer publications repay the cost of buffering? Hold the observation schedule fixed. |

Use the [terminology guide](../../TERMINOLOGY.md). The raw Anderson key `direct` means Demanded in Adapton. In the C++ driver it describes our per-write publication policy. Preserve the port when joining or labeling rows.

Update plots and tables in the implementation repositories first. In [render.py](render.py), check the pinned revisions for source listings, plots and later experiments independently. Refresh only the relevant pins. Compare the generated links and images with the matching implementation commit. Preserve previous trials when adding a replay and document significant findings or remaining gaps on the live WIP page.

[comparisons.py](comparisons.py) adds the [visible fractions](../../PERFORMANCE-REPORTS.md#making-comparisons-visible) and time labels. Check that every new figure ID selects the right comparison. Keep fractions inside exported ratio charts as well. [plates.py](plates.py) pairs artwork with illustrative models. Keep the explorer fragment in `explorer.inc` so standalone figure discovery only sees the assembled pages. Verify the controls and final answers after regeneration.

For [selective demand](https://adapton.github.io/adapton-reports/041/#selective), [selective.py](selective.py) pins the two benchmark revisions and checks the recorded list replay for agreement. Update the listing ranges in the shared renderer if the driver moves. The reader controls in 041/replay.inc only select imported rows. Check that step 2 hides tree 50 in the one-root moving window and step 4 shows it.

For [long sessions](https://adapton.github.io/adapton-reports/042/#sessions), [sessions.py](sessions.py) imports both compressed trial sets, checks the answer histories and derives the explorer checkpoints. Keep the copy-control source ranges in render.py aligned with those revisions. Check the two tuning objectives independently and distinguish a lead in median cumulative time from a majority of paired wins.
