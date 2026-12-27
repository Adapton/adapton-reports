"""Summarize paired Chrome sessions from the loop equality experiment."""
from collections import Counter
from pathlib import Path
from statistics import mean, median
import json
import sys

modes = ['DefStatics','Prefix','Standing','Standing-Reuse','Standing-Slots','Standing-ReuseSlots']
records = [json.loads(line) for line in (Path(sys.argv[1])/'rows.jsonl').read_text().splitlines()]
if '--chain' in sys.argv:
    modes = ['DefStatics','Standing-ReuseSlots','Standing-ChainReuseSlots']
by_key = {(s['trial'],s['policy']):s for s in records}
assert len(by_key)==len(records)==2*len(modes)
trace = None
for trial in range(2):
    for mode in modes:
        s = by_key[trial,mode]
        rows = s['rows']
        assert s['name']=='chain400' and s['gap']==65 and len(rows)==10
        for half,location in enumerate(['last','first']):
            assert [r['kind'] for r in rows[half*5:half*5+5]] == [
                location,location,location+' undo',location+' redo',location]
        signature = (s['original'], [(r['kind'],r['keys'],r['sha'],r['diag']) for r in rows])
        if trace is None:
            trace = signature
        assert trace == signature
        assert all(int(mode=='DefStatics') in r['paths'] for r in rows)
        assert all(r['refreshes']==1 for r in rows)
        assert all(len(r['checks'])>0 for r in rows)
        if 'Reuse' not in mode:
            assert all(r['reuses']==0 for r in rows)
out={}
for mode in modes:
    pair = [by_key[t,mode] for t in range(2)]
    summary = {}
    for label in ['last','first','history']:
        group = [r for s in pair for r in s['rows'] if
                 (r['kind']==label if label!='history' else ' ' in r['kind'])]
        assert len(group)==(8 if label=='history' else 6)
        why = Counter()
        for r in group:
            why.update(r.get('reasons', {}))
        summary[label] = dict(n=len(group), **({'reasons':dict(why)} if '--chain' in sys.argv else {}),
            statics_ms=round(mean(sum(r['checks']) for r in group),2),
            frame_ms=round(mean(r['settled'] for r in group),2),
            evaluated=sum(r['evaluated'] for r in group),
            reuses=sum(r['reuses'] for r in group),
            individual_ms=[round(sum(r['checks']),2) for r in group])
    summary['heap_after_mib']=round(median(s['after']['MiB'] for s in pair),2)
    summary['sum_frames_ms']=[round(sum(r['settled'] for r in s['rows']),2) for s in pair]
    out[mode]=summary
print(json.dumps(out,indent=2))
