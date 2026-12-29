"""Exercise the linked Fresh controls locally or against a published report URL."""
from playwright.sync_api import sync_playwright
from pathlib import Path
import sys
url=sys.argv[1] if len(sys.argv)>1 else Path(__file__).with_name('index.html').resolve().as_uri()
with sync_playwright() as pw:
 b=pw.chromium.launch()
 for w in [390,1280]:
    p=b.new_page(viewport=dict(width=w,height=860))
    errors=[]
    p.on('pageerror',lambda e:errors.append(str(e)))
    p.goto(url+'#pt-item-1600-type-3')
    p.wait_for_timeout(250)
    boxes=p.locator('.models37')
    first=boxes.first
    fan=p.locator(".models37:has(svg[data-model=cost-item-400-fan])")
    assert '714.15' in first.locator('output').text_content()
    toggle=p.get_by_role('checkbox',name='Show Fresh on all plots')
    assert toggle.count()==boxes.count()
    toggle.first.uncheck()
    assert p.locator('svg[data-model] [data-engine=Fresh]').count()==0
    assert p.locator('.models37 input:checked').count()==0
    assert all('Fresh' not in t for t in p.locator('.models37 output').all_text_contents())
    assert '232.05' in first.locator('output').text_content()
    assert first.locator('input[type=range]').input_value()=='3'
    p.evaluate("location.hash='pt-item-400-fan-8'")
    p.wait_for_timeout(300)
    assert 'Fresh' not in fan.locator('output').text_content()
    assert fan.locator('input[type=range]').input_value()=='8'
    for el in p.locator('svg[data-model]').all():
        expected=5 if el.get_attribute('data-model').startswith('cost-local-') else 2
        assert el.locator('[data-engine]').count()==expected
        assert 'Beat DS' in el.text_content()
        assert el.evaluate("""el=>Array.from(el.querySelectorAll('[data-engine] path:first-child')).every(path=>{
          const d=path.getAttribute('d').split(/[ML,]/).slice(1).map(Number);
          return d[1]<=284&&d[3]>=78&&d[3]<d[1]
        })""")
    toggle.last.check()
    assert p.locator('svg[data-model] [data-engine=Fresh]').count()==21
    assert p.locator('.models37 input:checked').count()==boxes.count()
    assert all('Fresh' in t for t in p.locator('.models37 output').all_text_contents())
    assert fan.locator('input[type=range]').input_value()=='8'
    assert first.locator('input[type=range]').input_value()=='3'
    assert p.evaluate('document.documentElement.scrollWidth<=window.innerWidth')
    p.evaluate("location.hash='pt-local-200-type-3'")
    p.wait_for_timeout(300)
    pilot=p.locator(".models37:has(svg[data-model=cost-local-200-type])")
    assert 'Binding 141.60 ms' in pilot.locator('output').text_content()
    assert 'Reads 136.00 ms' in pilot.locator('output').text_content()
    assert p.locator('img[src="binding-demand.svg"]').evaluate('im=>im.naturalWidth>0')
    pilot.get_by_role('checkbox').uncheck()
    assert 'DefStatics 138.90 ms' in pilot.locator('output').text_content()
    assert p.locator('svg[data-model] [data-engine=Fresh]').count()==0
    assert p.evaluate('document.documentElement.scrollWidth<=window.innerWidth')
    p.evaluate("location.hash='pt-item-400-fan-8'")
    p.wait_for_timeout(300)
    # Copying a heading URL must leave the selected chart point alone.
    p.evaluate("""() => {
        Object.defineProperty(navigator, 'clipboard', {configurable:true,
            value:{writeText:async text=>{window.copiedLink=text}}})
        for (const h of document.querySelectorAll('h2,h3')) {
            const link=h.querySelector('.section-links a')
            if (!h.id || document.querySelectorAll('#'+CSS.escape(h.id)).length!==1 ||
                link?.hash!=='#'+h.id || !h.querySelector('.copyanchor:not([hidden])'))
                throw Error('Missing section link: '+h.id)
        }
    }""")
    original=p.url
    artwork=p.locator('#artwork')
    link=artwork.locator('a[href="#artwork"]')
    link.focus()
    p.keyboard.press('Tab')
    assert artwork.locator('.copyanchor').evaluate('b=>b===document.activeElement')
    p.keyboard.press('Enter')
    p.wait_for_function("window.copiedLink===location.href.split('#')[0]+'#artwork'")
    assert p.url==original
    link.click()
    p.wait_for_function("location.hash === '#artwork'")
    assert not errors,errors
    print(w,'synchronized',boxes.count(),'controls across 21 plots')
    p.close()
 b.close()
