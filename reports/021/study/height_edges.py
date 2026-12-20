"""Compare ordered query records across two different storage representations."""
import json,re
from pathlib import Path

def queries(name):
    h=json.loads(Path(name+'-example.json').read_text())
    for record in h['edges']:
        e=record['edge']
        action=e['action'].copy()
        if action['type']=='put':
            continue
        target=e['target'][0]
        match=re.fullmatch(r'(\d+)-ys',target)
        if match:
            idx=re.fullmatch(r'\[(\d+)\](.*)',action.pop('projection'))
            target=str(int(match[1])+int(idx[1]))+'-y'
            if idx[2]:
                action['projection']=idx[2]
        yield (e['source'][0],target,action,e['status'])
old=list(queries('large'))
new=list(queries('height'))
assert len(old)==len(new)>0
for i,(a,b) in enumerate(zip(old,new)):
    assert a==b,(i,a,b)
print(len(new),'query records agree')
