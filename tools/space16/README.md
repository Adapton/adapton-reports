# Report 016 · When should a graph forget a reader?

From the reports repository root, run `python3 tools/space16/report.py` to
validate the counters and build the standalone report, then
`python3 tools/make_report_site.py _site` to assemble the site.

To regenerate data.json, use moc 2.3.1 on PATH and the Python package
wasmtime 51.0.0. Check out [the merged engine](https://github.com/Adapton/adapton-mo/tree/32326cce63b499c63b627e01d94624c606d5fe58)
and run the following command with its source path.

```sh
python3 tools/space16/probe.py ../adapton-mo/src/lib.mo
```

The probe builds temporary variants of the same file. Deferred removes
the immediate unlink block. Batch replaces that block with per-slot counters
and a filter preserving reader order. Neither changes the port checkout.
The cases are keyed by schedule (0 fixed, 1 switch, 2 replace) and width.
Rows contain edits, live entries, inactive entries and the cumulative
Motoko allocation counter in bytes. The report subtracts the edit-zero
counter. Each entry's hash covers the complete tagged history stream in
order with LF line endings. The probe compares that stream across policies
on a fresh graph after the measured run.
