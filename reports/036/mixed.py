"""Validate the mixed replay summary and refresh Report 036."""
import json
from pathlib import Path
import re

here=Path(__file__).resolve().parent
data=json.loads((here/'mixed.json').read_text())
assert [d['program']['n'] for d in data]==[8,16]
modes=['closed','occasional','always','early','pause']
for d in data:
    assert len(d['expected'])==len(d['program']['edits'])+1
    assert all(len(a)==2*d['program']['n'] for a in d['expected'])
    assert set(d['policies'])==set(modes)
    for mode,q in d['policies'].items():
        assert sum('eventEnd' in s for s in q['steps'])==q['checkpoints']
        for k,total in q['totals'].items():
            assert sum(s['operations'][k] for s in q['steps'])==total
        assert all(0<=s['edit']<len(d['expected']) for s in q['steps'])
    assert d['policies']['early']['totals']==d['policies']['occasional']['totals']

def summary(x):
    return [sum(s['command']=='panel' for s in x['steps']),
            *[x['totals'][k] for k in ['gets','forces','reevaluations']],x['checkpoints']]
rows=[]
for mode in modes:
    pairs=zip(*(summary(d['policies'][mode]) for d in data))
    rows.append('<tr><th>'+mode.title()+'</th>'+''.join(f'<td>{a:,} / {b:,}</td>' for a,b in pairs)+'</tr>')
page=here/'index.html'
html=page.read_text()
for tag,body in [('tbody id="mix-totals"','\n'.join(rows)),
                 ('script type="application/json" id="mix-data"',json.dumps(data,separators=(',',':')).replace('<',r'\u003c'))]:
    end=tag.split()[0]
    html,n=re.subn('<'+tag+'>.*?</'+end+'>',lambda _: '<'+tag+'>'+body+'</'+end+'>',html,flags=re.S)
    assert n==1
page.write_text(html)