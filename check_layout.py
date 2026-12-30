from playwright.sync_api import sync_playwright
from pathlib import Path
from subprocess import Popen
server = Popen(['python','-m','http.server','8765','--bind','127.0.0.1','--directory','reports'])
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
        assert controls.count() == 6
        for mask in (63 ^ (v ^ (v >> 1)) for v in range(64)):
            for i in range(6):
                controls.nth(i).set_checked(bool(mask & (1<<i)))
            actual=page.locator('.listings').evaluate_all("""groups=>groups.map(group=>Array.from(group.children).reduce((m,el,i)=>m+(el.getClientRects().length ? 1<<i : 0),0))""")
            assert actual == [mask]*8,(width,mask,actual)
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
        page.get_by_role('button',name='Show all',exact=True).click()
        assert page.locator('[data-listing]:visible').count()==48
        controls.nth(0).press('Space')
        assert page.locator('[data-listing]:visible').count()==40
        page.get_by_role('button',name='Show all',exact=True).click()
        page.goto('http://127.0.0.1:8765/043/#fixed')
        assert page.locator('#fixed').bounding_box()['y'] >= page.locator('.listing-options').bounding_box()['height']
        print(width,'passed')
        if width == 1440:
            for file in ('quote_salsa.rs','quote_incr_db.ml','check_queries.sh','quote.ml','quote.rs','quote_jsi.ml','quote_jsi.rs','check.sh'):
                result = ctx.request.get('http://127.0.0.1:8765/043/'+file)
                assert result.ok and result.body() == Path('reports/043',file).read_bytes(),file
            assert page.locator('figure').count()==4
            print('All live source files match')
        ctx.close()

server.terminate()
