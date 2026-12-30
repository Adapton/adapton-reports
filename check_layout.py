from playwright.sync_api import sync_playwright
from pathlib import Path
from subprocess import Popen
import time
server = Popen(['python','-m','http.server','8765','--bind','127.0.0.1','--directory','reports'])
try:
    with sync_playwright() as p:
        b=p.chromium.launch(channel='chrome')
        for width in (390,1366):
            ctx=b.new_context(viewport={'width':width,'height':850},permissions=['clipboard-write','clipboard-read'])
            page=ctx.new_page()
            page.goto('http://127.0.0.1:8765/043/#batch')
            page.get_by_role('button',name='Switch to B',exact=True).click()
            assert page.locator('dd').all_text_contents()==['105','125','B','125','100']
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
            for h in page.locator('h2,h3').all():
                url='http://127.0.0.1:8765/043/#'+h.get_attribute('id')
                assert h.locator('a').evaluate('a=>a.href')==url
                chip=h.locator('button')
                chip.click()
                page.wait_for_function('url=>navigator.clipboard.readText().then(s=>s===url)',arg=url,timeout=3000)
                assert page.url.endswith('#batch')
            page.get_by_role('button',name='Copy link to Artwork',exact=True).press('Enter')
            page.wait_for_function("()=>navigator.clipboard.readText().then(s=>s.endsWith('#artwork'))",timeout=3000)
            assert page.locator('dd').all_text_contents()==['105','125','B','125','100']
            link=page.evaluate('navigator.clipboard.readText()')
            fresh=page.context.new_page()
            fresh.goto(link)
            assert 0<=fresh.locator('#artwork').bounding_box()['y']<90
            fresh.close()
            page.get_by_role('button',name='Stabilize and publish',exact=True).click()
            assert page.locator('dd').all_text_contents()[-1]=='125'
            page.locator('summary').click()
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
            print(width,'passed')
            page.goto('https://adapton.github.io/adapton-reports/043/index.html#revised')
            assert page.locator('table').count()==2
            assert page.locator('figure').count()==4
            assert page.locator('h2#revised').bounding_box()['y']<90
            ctx.close()
finally:
    server.terminate()
