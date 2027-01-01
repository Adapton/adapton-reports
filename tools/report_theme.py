"""Apply the reader controls to the published copy, never the historical inputs."""
from pathlib import Path
import os
import re
import shutil


def install(root):
    for asset in ('appearance.js', 'appearance.css'):
        shutil.copyfile(Path(__file__).with_name(asset), root / asset)
    for page in root.rglob('*.html'):
        # The figure index includes a native, script-free theme selector.
        if page.name != "template.html" and page != root / "figures/index.html":
            decorate(root, page)


def decorate(root, page):
    source = page.read_text()
    if not re.search(r'<html\b', source[:500], re.I) or 'location.replace(' in source[:500]:
        return  # Fragments and redirect stubs have no reading interface.
    if 'data-report-theme' in source:
        return
    relative = page.relative_to(root)
    base = os.path.relpath(root, page.parent)
    # 026–028 predate light mode. Report 043 keeps its themes in report.css.
    if relative.parts[0] in ('026', '027', '028'):
        palette = 'night'
    elif 'prefers-color-scheme' in source or relative.parts[0] == '043':
        palette = 'adaptive'
    else:
        palette = 'day'
    head = (f'<link rel="stylesheet" href="{base}/appearance.css">\n'
            f'<script src="{base}/appearance.js" data-report-theme="{palette}"></script>\n')
    start = source.lower().index('<title')
    page.write_text(source[:start] + head + source[start:])
