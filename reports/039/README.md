# Rebuilding the Anderson studies

From the reports repository root, run `python3 reports/039/render.py /path/to/adapton-rs /path/to/adapton-ml` with Python 3.10+ and Pygments. Both checkouts must contain the commits pinned in the renderer. Then run `python3 tools/make_report_site.py _site`.

Edit the individual reports’ article.html files and their section fragments. The shared template, renderer, original plot files and executable editor model live in 039. New pages refer to those paths so published asset links keep working. The renderer maps the original section and figure IDs to the new pages. Keep those IDs stable. Check the links from 039 and the copy buttons on all four pages after rebuilding.
