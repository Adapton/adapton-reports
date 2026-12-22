# Report 030 · Replaying polished clients

Use the pinned port checkouts for all experiments. This directory only collects measurements, summarizes them and prepares the manuscript. The human-readable listings are a one-way export from the measured checkout.

* [adapton-ml 7bcc108](https://github.com/Adapton/adapton-ml/tree/7bcc1088bfa0c0fdfca3dd7dee7b0adeecf154b3/tools/report030) includes the original OCaml scope clients, reversal, the Incremental adapter and run.py. Use the commands at the top of its README. [Measurement job](https://github.com/Adapton/adapton-ml/actions/runs/51110291052).
* [adapton-rs 0e8087b](https://github.com/Adapton/adapton-rs/tree/0e8087b06ef1e3b7f6b0099bf02c3348fde71e1e/tools/report030) contains the Rust scope clients, Salsa queries and scope.py. Run that script from tools/report030. [Measurement job](https://github.com/Adapton/adapton-rs/actions/runs/51110081959).

From reports/030 run `python3 polished/collect.py /path/to/polished.log /path/to/scope.log` to import the job artifacts. Each JSON file is one driver, size and spelling count. Keys give seed, rotation and method. Values are 129 cumulative timestamps including demand zero. OCaml uses CPU microseconds and Rust elapsed nanoseconds. The targeted schedule is reach. Reverse uses spelling count zero.

Use `python3 polished/results.py` to inspect the medians. Run `python3 study/build.py` to regenerate index.html. Reference ratios and leads come only from earlier data files in 022, 026 and 027. To refresh the reader excerpts separately, install Pygments and run `python3 polished/listings.py /path/to/adapton-ml /path/to/adapton-rs` with the pinned commits available locally. No experiment consumes these excerpts.

## QuickHull variations

Run the [OCaml port driver](https://github.com/Adapton/adapton-ml/tree/5798806787bed066f1ef819b3d5094ba339388c4/tools/report030/quickhull) using its README. From reports/030, import the [job artifact](https://github.com/Adapton/adapton-ml/actions/runs/51118271237) with `python3 polished/quickhull.py /path/to/quickhull.log`. The 33 cumulative timestamps per run are elapsed nanoseconds. Each file contains 3 seeds, 7 rotations and 7 correct clients. The first 3 clients demand the hull alone and the other 4 include publication and readback. The separate watch contributes check counts only. Each seed’s check pair records successor changes and stale watch answers including the initial empty read. The historical reference comes from 022/polish/hull.json. The earlier precomputed-branch replay in the expandable note retains its own separate samples and oracle.
