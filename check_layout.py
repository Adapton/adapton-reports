from playwright.sync_api import sync_playwright
from pathlib import Path
from subprocess import Popen
import time
server = Popen(['python','-m','http.server','8765','--bind','127.0.0.1','--directory','reports'])
try:
    with sync_playwright() as p:
        b=p.chromium.launch(channel='chrome')
        for width in (375,820,1024,1440):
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
            controls = page.locator('.listing-options input')
            assert controls.count() == 4
            for mask in (15,3,5,9,6,1,2,4,8,0,12,13,11,10,7,14):
                for i in range(4):
                    controls.nth(i).set_checked(bool(mask & (1<<i)))
                actual=page.locator('.listings').evaluate_all("""groups=>groups.map(group=>Array.from(group.children).reduce((m,el,i)=>m+(el.getClientRects().length ? 1<<i : 0),0))""")
                assert actual == [mask]*8,(width,mask,actual)
                assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
            page.get_by_role('button',name='Show all',exact=True).click()
            assert page.locator('[data-listing]:visible').count()==32
            controls.nth(0).press('Space')
            assert page.locator('[data-listing]:visible').count()==24
            page.get_by_role('button',name='Show all',exact=True).click()
            page.goto('http://127.0.0.1:8765/043/#fixed')
            assert page.locator('#fixed').bounding_box()['y'] >= page.locator('.listing-options').bounding_box()['height']
            print(width,'passed')
            ctx.close()
finally:
    server.terminate()
