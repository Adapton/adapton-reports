"""Validate and embed the command-level results of the shared replay."""
from pathlib import Path
import json
import re

here=Path(__file__).resolve().parent
data=json.loads((here/'observer-audit.json').read_text())
scripts=data['scripts']
commands=json.loads((here/'observer-commands.json').read_text())
assert len(scripts)==len(commands)==2
for replay,original in zip(scripts,commands):
    assert len(replay)==len(original)==36
    previous={}
    for row,base in zip(replay,original):
        assert all(row[k]==v for k,v in base.items())
        ops=row['operations']
        assert set(ops)==set(data['setup']) and all(v>=0 for v in ops.values())
        assert ('checkpoint' in row)==bool(row['demands'])
        assert ('spanCounts' in row)==(row['command'][0]=='stabilize')
        if 'spanCounts' in row:
            assert row['spanCounts']==[ops[k] for k in ['puts','gets','forces','misses','reevaluations','reuses']]
        if 'checkpoint' in row:
            cp=row['checkpoint']
            root=row['demands'][-1][0]
            assert cp['root'][0]==root and cp['eventCount']==row['eventEnd']
            assert cp['previousEventCount']==previous.get(root)
            assert len(cp['comparisons'])==6
            previous[root]=row['eventEnd']
    assert sum('spanCounts' in r for r in replay)==9
    assert sum('checkpoint' in r for r in replay)==18
assert all(a['operations']==b['operations'] for a,b in zip(*scripts))
page=here/'index.html'
tag='<script type="application/json" id="observer-audit-data">'
payload=json.dumps(data,separators=(',',':')).replace('<',r'\u003c')
html,n=re.subn(tag+'.*?</script>',lambda _:tag+payload+'</script>',page.read_text(),flags=re.S)
assert n==1
page.write_text(html)
