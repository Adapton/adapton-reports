"""Validate the matched first-edit sample and extract comparison counters."""
import ast
import json
import sys
from pathlib import Path

root = Path(sys.argv[1])
counts = {}
for line in (root/'browser.log').read_text().splitlines():
    if line.startswith('COST '):
        _, mode, counters = line.split(' ', 2)
        counts[mode] = ast.literal_eval(counters)
sessions = [json.loads(line) for line in (root/'rows.jsonl').read_text().splitlines()]
assert len(sessions) == 4
assert {s['policy'] for s in sessions} == set(counts) == {'DefStatics','Combined','Prefix','Standing'}
def signature(s):
    return (s['original'], [(r['kind'], r['keys'], r['sha'], r['diag']) for r in s['rows']])
out = {}
for s in sessions:
    mode = s['policy']
    assert signature(s) == signature(sessions[0])
    assert s['name']=='chain400' and len(s['rows'])==6
    assert all(int(mode=='DefStatics') in r['paths'] for r in s['rows'])
    row = s['rows'][-1]
    assert row['kind']=='first' and row['keys']==['2']
    ms = sum(row['checks'])
    cost = sum(v[1] for v in counts[mode].values())
    out[mode] = dict(statics_ms=round(ms,1), frame_ms=round(row['settled'],1),
                     evaluated=row['evaluated'], share_pct=round(cost/ms*100,2),
                     by_arity={k:[n,round(t,1),eq] for k,(n,t,eq) in counts[mode].items()})
print(json.dumps(out,indent=2,sort_keys=True))
