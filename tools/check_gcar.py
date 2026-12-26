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
        assert page.locator('main > h2').all_text_contents()==[
            'Abstract','Introduction','Techniques and experimental setup','Results',
            'Discussion','Related work','Conclusion','Reproduction and appendices']
        walk = page.locator('#walk')
        original = page.locator('#labelF').inner_text()
        for i in range(7):
            if i:
                page.locator('#nextF').click()
            order = ('ABCDEFGH','DCBAEFGH','DCBHEFGA','DCBHAGFE')[min(i,6-i)]
            values = [2,5,1,4,3,6,2,1]
            x = total = 0
            for j,c in enumerate(order):
                k = ord(c)-65
                x = (x if j%4 else 0)+values[k]
                total += x
                assert walk.locator(f'#dotF{k} .result').text_content() == str(x)
            assert page.locator('#labelF').inner_text().endswith('total '+str(total))
        page.locator('#nextF').click()
        assert page.locator('#labelF').inner_text() == original
        page.evaluate("""() => {
          function choose(id,value){
            const el=document.getElementById(id)
            el.value=value
            el.dispatchEvent(new Event('change'))
          }
          for(const env of ['chrome','native']){
            choose('frun',env)
            for(const n of [10000,50000,100000,1000000]){
              choose('fn',n)
              const layouts=document.querySelectorAll('#flayout option')
              if(layouts.length!==(n>=100000?9:8))throw Error('missing forest layout')
              for(const w of layouts){
                choose('flayout',w.value)
                for(let i=0;i<8;i++){
                  choose('fmetric',i)
                  const bars=document.querySelectorAll('#forestBars>div')
                  const rows=document.querySelectorAll('#frows tr')
                  if(!document.querySelector('#frows').innerText.includes('JSI '))throw Error('unlabeled client')
                  if(+w.value===-10){
                    if(rows[2].cells[0].textContent!=='Adapton Compact'||rows[5].cells[0].textContent!=='JSI Patch')throw Error('wrong clients')
                    if(env==='chrome'&&rows[2].cells[3].textContent!==(n===100000?'7.250':'28.900'))throw Error('wrong Compact time')
                  }
                  const count=+w.value<=-9?6:+w.value < -1 ? 3 : +w.value<0?9:8
                  if(bars.length!==count||rows.length!==count||/NaN|undefined|Infinity/.test(
                    document.querySelector('#forestResults').innerText))throw Error('incomplete forest results')
                }
              }
            }
          }
        }""")
        for widget, last, labels in [
            ('logicLab', 6, ['Return a · no scan']*3),
            ('pivot', 6, ['Forest total 66','Cycle exception','Forest total 66']),
            ('scopeLab', 5, ['2 of 32 slots visited','32 of 32 slots visited','2 of 32 slots visited'])
        ]:
            panel=page.locator('#'+widget)
            for k in range(last+1):
                panel.locator('input').fill(str(k))
                assert panel.locator('svg').count()==3
            assert panel.locator('.sub').all_text_contents()==labels
            panel.locator('.next').click()
            panel.locator('.play').click()
            panel.locator('.play').click()
            assert panel.locator('.play').inner_text()=='Play'
        page.goto(Path('reports/022/index.html').resolve().as_uri())
        page.locator('#family').select_option('Logic and dependencies')
        assert page.locator('#rows tr').count()==8
        assert '10.8×' in page.locator('#rows').inner_text()
        assert page.locator('#crossings tbody tr').count()==87
        page.locator('#client-filter').fill('forest')
        assert page.locator('#crossings tbody tr:visible').count()==28
        page.locator('#runtime-filter').select_option('OCaml · Chrome')
        assert page.locator('#crossings tbody tr:visible').count()==14
        page.locator('#client-filter').fill('Compact')
        assert page.locator('#crossings tbody tr:visible').count()==2
        assert '21.34×' in page.locator('#crossings tbody').inner_text()
        page.locator('#client-filter').fill('Datalog')
        assert page.locator('#crossings tbody tr:visible').count()==8
        page.locator('#clear-crossings').click()
        assert page.locator('#crossings tbody tr:visible').count()==87
        page.goto(Path('reports/036/index.html').resolve().as_uri())
        page.locator('#historyBox36 > summary').click()
        assert page.locator('#sessions tr').count()==8
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
        def at(i):
            page.locator('#edit').fill(str(i))
            return page.locator('#trace tr').first.locator('td').first.inner_text()
        assert at(0)=='17.8' and at(128)=='37.8'
        page.locator('#includeFresh').check()
        page.locator('#includeFixed').check()
        assert page.locator('#trace tr').count()==5
        for i in (19,20):
            t=float(at(i))
            fresh=float(page.locator('#trace tr').last.locator('td').first.inner_text())
            assert (t<fresh)==(i==20)
        page.locator('#case').select_option('reach')
        page.locator('#algo').select_option('bespoke')
        page.locator('#env').select_option('native')
        assert at(128)=='8.026'
        for n in [5,9,9,12,14,14,17,18]:
            page.locator('#next').click()
            assert f'{n} total' in page.locator('#explain').inner_text()
        page.locator('#restart').click()
        assert '3 total' in page.locator('#explain').inner_text()
        for runtime in ('native','chrome'):
            page.locator('#block-env').select_option(runtime)
            for program in ('scope100','reach'):
                page.locator('#block-case').select_option(program)
                for seed in ('0','1','2','3'):
                    page.locator('#block-seed').select_option(seed)
                    cells=page.locator('#block-rows td').all_text_contents()
                    assert len(cells)==20 and all(float(x)>0 for x in cells)
        assert page.locator('#mix-totals tr').count()==5
        assert 'b0 (1)' in page.locator('#mix-answer').inner_text()
        assert page.locator('#mix-rows tr').nth(1).locator('td').nth(2).inner_text()=='4'
        page.locator('#mix-mode').select_option('early')
        assert page.locator('#mix-rows tr').nth(1).locator('td').nth(2).inner_text()=='5'
        page.locator('#mix-mode').select_option('pause')
        page.locator('#mix-edit').select_option('5')
        assert 'released' in page.locator('#mix-status').inner_text()
        assert 'No errors' in page.locator('#mix-answer').inner_text()
        page.locator('#mix-next').click()
        assert 'registered' in page.locator('#mix-status').inner_text()
        page.locator('#mix-back').click()
        page.locator('#mix-shape').select_option('1')
        page.locator('#mix-edit').select_option('12')
        assert page.locator('#mix-next').is_disabled()
        page.locator('#mix-mode').select_option('closed')
        assert 'No panel demand' in page.locator('#mix-status').inner_text()
        assert page.locator('#audit-step').input_value()=='22'
        assert 'Right (14)' in page.locator('#audit-result').inner_text()
        assert page.locator('#audit-rows tr').count()==6
        page.locator('#audit-back').click()
        assert page.locator('#audit-sites').is_hidden()
        page.locator('#audit-next').click()
        page.locator('#audit-order').select_option('1')
        assert page.locator('#audit-result').inner_text().startswith('Left (8)')
        assert 'Right' in page.locator('#audit-baseline').inner_text()
        page.locator('#audit-step').select_option('20')
        assert 'Rejected' in page.locator('#audit-result').inner_text()
        assert page.locator('#audit-ops td').all_text_contents()==['0']*6
        assert page.locator('#audit-repair td').all_text_contents()==['0']*4
        page.locator('#audit-step').select_option('0')
        assert page.locator('#audit-back').is_disabled()
        page.locator('#audit-step').select_option('35')
        assert page.locator('#audit-next').is_disabled()
        assert page.locator('#buf-rows tr').count()==8
        assert page.locator('#size-rows tr').count()==8
        assert page.locator('#buf-work tr').count()==3
        assert '1846' in page.locator('#buf-work').inner_text()
        for env in ('native','chrome'):
            page.locator('#buf-env').select_option(env)
            for case in ('scope100','reach','scope','single'):
                page.locator('#buf-case').select_option(case)
                for mode in ('export','deferred','sizes'):
                    page.locator('#buf-mode').select_option(mode)
                    for phase in ('0','1','2','3','4'):
                        page.locator('#buf-phase').select_option(phase)
                        assert page.locator('#buf-times tr').count()==(5 if mode=='sizes' else 4)
                        assert page.locator('#buf-bars .rp-num').last.inner_text().endswith('1.00×')
                        assert 'NaN' not in page.locator('#buf-panel').inner_text()
        assert page.locator('#fork-rows tr').count()==8
        assert '2578' in page.locator('#fk-counter').inner_text()
        for env in ('native','chrome'):
            page.locator('#fk-env').select_option(env)
            for case in ('scope100','reach','scope','single'):
                page.locator('#fk-case').select_option(case)
                for mode in ('export','deferred'):
                    page.locator('#fk-mode').select_option(mode)
                    for phase in ('0','1','2','3','4'):
                        page.locator('#fk-phase').select_option(phase)
                        assert page.locator('#fk-times tr').count()==4
                        assert page.locator('#fk-bars .rp-num').last.inner_text().endswith('1.00×')
                        assert 'NaN' not in page.locator('#fork-panel').inner_text()
        assert page.locator('#parent-rows tr').count()==8
        assert '2578' in page.locator('#pa-chart').inner_text()
        for env in ('native','chrome'):
            page.locator('#pa-env').select_option(env)
            for case in ('scope100','reach','scope','single'):
                page.locator('#pa-case').select_option(case)
                for seed in ('17','42','73'):
                    page.locator('#pa-seed').select_option(seed)
                    assert page.locator('#pa-times tr').count()==5
                    assert '1.00×' in page.locator('#pa-times tr').last.inner_text()
                    assert 'NaN' not in page.locator('#parents').inner_text()
        assert page.locator('#repair-rows tr').count()==8
        assert page.locator('#rp-bars .rp-row').count()==5
        for env in ('chrome','native'):
            page.locator('#rp-env').select_option(env)
            for case in ('scope100','reach','scope','single'):
                page.locator('#rp-case').select_option(case)
                assert 'empty buckets' in page.locator('#rp-counts').inner_text()
                for phase in ('0','1','2','3','4'):
                    page.locator('#rp-phase').select_option(phase)
                    values=page.locator('#rp-bars .rp-num').all_text_contents()
                    assert values[-1].endswith('1.00×')
                    assert all('NaN' not in v for v in values)
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
        assert not errors, errors
        page.close()
    browser.close()
