"""Run with Playwright after make_report_site.py, passing the site directory."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import sys
from threading import Thread

from playwright.sync_api import sync_playwright


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def check(root):
    with ThreadingHTTPServer(('127.0.0.1', 0), partial(QuietHandler, directory=root)) as server, sync_playwright() as pw:
        Thread(target=server.serve_forever, daemon=True).start()
        base = f'http://127.0.0.1:{server.server_port}/'
        browser = pw.chromium.launch()
        page = browser.new_page(color_scheme='light', reduced_motion='reduce')
        page.set_default_timeout(8000)
        count = 0
        for path in sorted(root.rglob('*.html')):
            text = path.read_text()[:500]
            if '<html' not in text or path.name == 'template.html' or 'location.replace(' in text:
                continue
            page.goto(base + path.relative_to(root).as_posix(), wait_until='domcontentloaded')
            choice = page.locator('#report-appearance select')
            choice.wait_for()
            assert choice.input_value() == 'auto', path
            for width, system in [(375, 'dark'), (1200, 'light')]:
                page.set_viewport_size(dict(width=width, height=800))
                page.emulate_media(color_scheme=system)
                colors = {}
                for mode in ['light', 'dark', 'auto']:
                    choice.select_option(mode)
                    colors[mode] = page.evaluate('getComputedStyle(document.body).backgroundColor')
                assert colors['light'] != colors['dark'], (path, colors)
                assert colors['auto'] == colors[system], (path, colors)
            count += 1
        assert count >= 45
        page.goto(base)
        page.locator('#report-appearance select').select_option('dark')
        page.goto(base + '045/')
        assert page.locator('#report-appearance select').input_value() == 'dark'
        browser.close()
        server.shutdown()
        print(f'Checked {count} pages at two widths with both system themes')


if __name__ == '__main__':
    check(Path(sys.argv[1]))
