"""Separate, matched runs of the two Incremental cache policies and Adapton."""
from pathlib import Path
import json
from statistics import median
import sys

root=Path(__file__).resolve().parent
clients=['adapton','peer','structural']
seeds=range(12345,12348)
cases=[(n,d) for n in [100000,1000000] for d in ['uniform','clustered']]

def check(batch):
    assert set(batch)=={f'{s}/{r}/{c}' for s in seeds for r in range(3) for c in clients}
    for a in batch.values():
        assert len(a)==129 and sorted(a)==a and all(type(x)==int and x>0 for x in a)

def collect(files):
    batches={case:{} for case in cases}
    for path in files:
        for line in Path(path).read_text().splitlines():
            if 'CONTROL [' not in line: continue
            n,d,s,r,c,a=json.loads(line.split('CONTROL ',1)[1])
            tag=f'{s}/{r}/{c}'
            batch=batches[n,d]
            assert tag not in batch
            batch[tag]=a
    for batch in batches.values(): check(batch)
    for (n,d),batch in batches.items():
        (root/f'control-{n}-{d}.json').write_text(json.dumps(batch,separators=(',',':'))+'\n')

def metrics(batch,c):
    def aggregate(f):
        return median(median(f(batch[f'{s}/{r}/{c}']) for r in range(3)) for s in seeds)/1e6
    return [aggregate(f) for f in [lambda a:a[0],lambda a:a[-1]-a[0],lambda a:a[-1]]]

def render(explorer):
    from blocks import aggregate
    rows=[]
    for n,d in cases:
        name=f'control-{n}-{d}.json'
        batch=json.loads((root/name).read_text())
        check(batch)
        curves,repairs=aggregate(batch,clients)
        explorer.append(dict(key=name[:-5],label=f'Cache control · {n:,} · {d}',peer='Incremental · physical',
                             curves=curves,repairs=repairs,elapsed=True,baseline='peer'))
        for client,label in zip(clients,['Adapton','Incremental · physical','Incremental · structural']):
            first,edits,total=metrics(batch,client)
            rows.append(f'<tr><td><button data-case="{name[:-5]}">{n:,} · {d}</button></td><td>{label}</td><td>{first:,.2f}</td><td>{edits:,.2f}</td><td>{total:,.2f}</td><td><a href="polished/{name}">runs</a></td></tr>')
    return ''.join(rows)

if __name__=='__main__':
    collect(sys.argv[1:])
    print(render([]))
