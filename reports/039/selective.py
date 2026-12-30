"""Embed the measured step counts from the two pinned benchmark runs."""
import csv
import io
import json
import subprocess
from pathlib import Path

here = Path(__file__).resolve().parent
study = here.parent/'041'
pins = {'rs':'adb076e16a984c2e4c6b8fc458ea31553729ac35','ml':'a4bf085d3f9e28eeaf2666da6c5be3ebf59ac047'}

def replay(raw):
    reader = csv.DictReader(io.StringIO(raw.decode()))
    policies = ['direct','group','visible','region','deferred']
    data = {'fixed':{},'moving':{}}
    for r in reader:
        if (r['case'],r['trial'],r['n'])!=('List','5','1024000'):
            continue
        schedule = r['schedule']
        step = int(r['step'])
        start = 50*(step//4%2) if schedule=='moving' else 0
        edit = int(r['edited'])
        k = int(r['visible'])
        assert int(r['observed'])==int(step>0 and (edit-start)%100<k)
        series = data[schedule].setdefault(k, {})
        row = series.setdefault(step,[edit,start]+[None]*len(policies))
        assert row[:2]==[edit,start]
        if r['mode'] in policies:
            row[2+policies.index(r['mode'])]=[int(r['leaves']),int(r['joins'])]
    for schedule in data:
        assert sorted(data[schedule])==[1,5,10,25,50,100]
        for rows in data[schedule].values():
            assert sorted(rows)==list(range(33))
            for row in rows.values():
                assert [i for i,x in enumerate(row) if x is None]==([4] if schedule=='moving' else [])
    return data

def insert(page, checkouts):
    figures = []
    samples = []
    page=page.replace('SELECTIVE_SECTION',(study/'selective.inc').read_text())
    for port,lang in [('rs','Rust'),('ml','OCaml')]:
        def source(file):
            return subprocess.check_output(['git','-C',checkouts[port],'show',
                pins[port]+':docs/anderson/blocks/'+file])
        samples.append(replay(source('selective.csv')))
        page=page.replace('SELECT_'+port,f'https://github.com/Adapton/adapton-{port}/blob/{pins[port]}')
        for plot,description in [
            ('gain','Change the percentage read at 1,024,000 bytes. The blue line registers only the fixed window.'),
            ('speedup','Change input size at each read share. Fresh scans the requested subtrees only.'),
            ('crossover','At 1,024,000 bytes include construction and first demand. Each panel has its own logarithmic scale.')]:
            key=f'{port}-selective-{plot}'
            (here/(key+'.png')).write_bytes(source(f'selective-{plot}.png'))
            figures.append(f'<figure id="{key}"><a href="{key}.png"><img loading="lazy" src="{key}.png" alt="{lang} selective demand {plot}"></a><figcaption><b>{lang}</b> · {description}</figcaption></figure>')
    assert samples[0]==samples[1]
    return (page.replace('SELECTIVE_REPLAY',(study/'replay.inc').read_text())
            .replace('SELECTIVE_DATA',json.dumps(samples[0],separators=(',',':')))
            .replace('SELECTIVE_FIGURES','\n'.join(figures)))
