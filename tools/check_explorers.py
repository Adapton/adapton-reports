"""Exercise Report 029 against the generated site in installed Chrome."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import shutil
from threading import Thread
from playwright.sync_api import sync_playwright

with ThreadingHTTPServer(('127.0.0.1',0),partial(SimpleHTTPRequestHandler,directory='_site')) as server, sync_playwright() as pw:
    Thread(target=server.serve_forever,daemon=True).start()
    browser = pw.chromium.launch(executable_path=shutil.which('google-chrome'))
    page = browser.new_page()
    errors = []
    page.on('pageerror',lambda e: errors.append(str(e)))
    url = f'http://127.0.0.1:{server.server_port}/029/'
    page.goto(url)
    page.wait_for_selector('#panel canvas')
    page.wait_for_selector('.links a:has-text("Well polished")')
    assert page.locator('nav button').count()==6
    assert page.locator('#entries section').count()==14
    page.locator('[aria-label="Edited input"]').select_option('B')
    page.wait_for_selector('#panel canvas')
    for name in ('QuickHull','mergeSort','Type checking','Quadtree','Reversal'):
        page.get_by_role('button',name=name,exact=True).click()
        if name in ('QuickHull','mergeSort'):
            page.wait_for_selector('#panel canvas')
        else:
            frame=page.frame_locator('#panel iframe')
            if name=='Reversal':
                frame.locator('#replay svg [data-node]').first.wait_for()
                assert frame.locator('#replay svg [data-node]').count()==27
                frame.locator('#shape').select_option('stream')
                frame.locator('#replay svg [data-node="output"]').wait_for()
            else:
                frame.locator('#gallery' if name=='Type checking' else '#points').wait_for()
    assert not errors, errors
    page.route('**/022/benchmarks.json',lambda route: route.fulfill(status=404,body='missing'))
    page.goto(url+'?missing=1')
    page.wait_for_selector('#panel canvas')
    assert not errors, errors
    browser.close()
    server.shutdown()
