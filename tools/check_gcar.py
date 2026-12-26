"""Run the paired teaching schedules in the runner's installed Chrome."""
from pathlib import Path
from shutil import which
from playwright.sync_api import sync_playwright


def check(page, key, proposed=False):
    player = page.locator('#' + key)
    if proposed:
        player.locator('select').select_option('model')
    slider = player.locator('input[type=range]')
    last = int(slider.get_attribute('max'))

    def values(site):
        return player.locator(f'[data-n="{site}"] .val').all_text_contents()

    original = '1 2 3 4 5 6 7 8' if key == 'sort' else 'U fails'
    deleted = '1 2 3 4 6 7 8' if key == 'sort' else 'both valid'
    for step in range(last + 1):
        if step:
            player.locator('.next').evaluate('el => el.click()')
        assert int(slider.input_value()) == step
        if step in (0, last // 2, last):
            assert values('R') == [deleted if step == last // 2 else original] * 2
            assert player.locator('.sig').count() == 0
            if key == 'bespoke' and proposed:
                edges = player.locator('[data-e="PA"]')
                assert all(e.is_visible() == (step == last // 2) for e in edges.all())
        if key == 'sort':
            assert values('H') == ['3 4 6 8'] * 2
        else:
            assert values('V') == ['Int'] * 2
    player.locator('.jump').click()
    assert 'Reinsert' in player.locator('.event').inner_text()
    player.locator('.back').click()
    assert values('R') == [deleted] * 2
    player.locator('.play').click()
    player.locator('.play').click()
    assert int(slider.input_value()) == last // 2 + 1
    if key == 'sort':
        player.locator('input[type=checkbox]').check()
        for step in range(int(slider.get_attribute('max')) + 1):
            slider.fill(str(step))
            assert values('R') == [original] * 2
        assert player.locator('.sig').count() == 0


with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=which('google-chrome'))
    for width, theme in [(1200, 'light'), (375, 'dark')]:
        page = browser.new_page(viewport={'width': width, 'height': 900}, color_scheme=theme)
        errors = []
        page.on('pageerror', lambda error: errors.append(str(error)))
        page.goto(Path('reports/034/index.html').resolve().as_uri())
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
        for key in ('sort', 'general', 'bespoke'):
            check(page, key)
            if key != 'sort':
                check(page, key, True)
            print(width, key, 'passed')
        proof = page.locator('#witness')
        assert proof.inner_text() == 'Facts 1 → 3 → 5'
        for fact, answer in [(1, 'Facts 2 → 4 → 5'), (5, 'No grounded proof'),
                             (5, 'Facts 2 → 4 → 5'), (1, 'Facts 1 → 3 → 5')]:
            page.locator(f'[data-fact="{fact}"]').click()
            assert proof.inner_text() == answer
            assert page.locator('#truth').inner_text() == ('false' if answer.startswith('No') else 'true')
        for order in ['add', 'drop']:
            page.locator(f'[data-order="{order}"]').click()
            assert ('cycle' in page.locator('#middle').inner_text()) == (order == 'add')
        scene = page.locator('#reversal')
        for start in range(2):
            scene.locator('#revstart').select_option(str(start))
            for first in range(2):
                scene.locator('#revfirst').select_option(str(first))
                for step in range(9):
                    scene.locator('input').fill(str(step))
                    labels = scene.locator('.tag').all_text_contents()
                    assert len(labels) == 3 and labels[0] == labels[2]
                    if step in (4, 8):
                        failed = first != start
                        assert labels[1] == (('Cycle exception' if failed else labels[0])
                            if step == 4 else ('Not reached' if failed else 'Cycle exception'))
        scene.locator('.play').click()
        scene.locator('.play').click()
        scene.locator('.jump').click()
        assert scene.locator('input').input_value() == '5'
        page.goto(Path('reports/035/index.html').resolve().as_uri())
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
        page.evaluate("""() => {
          function set(id,value){
            const el=document.getElementById(id)
            el.value=value
            el.dispatchEvent(new Event('change'))
          }
          for(const env of ['native','chrome']){
            set('build',env)
            for(const i of [0,1])for(const r of [0,1])for(const o of [0,1]){
              set('start',i);set('make',r);set('observe',o)
              if(document.querySelectorAll('#outcomes tr').length!==7)throw Error('missing trial')
            }
            set('env',env)
            for(const p of ['flip','coarse','switch','hidden','share','swap']){
              set('pattern',p)
              for(const opt of document.querySelectorAll('#size option')){
                set('size',opt.value)
                for(const e of [0,1,4,12,48,120])set('edit',e)
                if(document.querySelectorAll('#bars>div').length<3)throw Error('missing comparison')
              }
            }
          }
        }""")
        assert not errors, errors
        page.close()
    browser.close()
