"""Probe visible warnings with the binding identities preserved in each live comparison."""
from pathlib import Path
import gzip
import json
import sys
from face_cost import SHARED

PATH = Path(__file__).with_name('warning-detail.json.gz')

def extract(folders):
    rows=[]
    for folder in folders:
        for line in Path(folder,'rows.jsonl').read_text().splitlines():
            run=json.loads(line)
            assert run['trial']==0
            for i,r in enumerate([run['initial']]+run['rows']):
                rows.append(dict(method=run['policy'].split('-')[0],shape=run['shape'],edit=i,
                    sha=r['sha'] if i else run['original'], visible=r['audit']['1']))
    return rows

def check(records,main):
    by_key={(k,m):seq for k,m,t,seq,*_ in main if t==0}
    seen=set()
    for row in records:
        key=row['shape'],row['method']
        i=row['edit']
        s=by_key[key][i]
        assert row['sha']==s['sha']
        assert (key,i) not in seen
        seen.add((key,i))
        a=row['visible']
        assert a['diag']['ok']==s['audit']['1']['diag']['ok']
        assert a['elab']['ok'] and a['withoutPayload']['ok']
        assert a['n']==a['expected']
        assert len(a['warningPayloads'][0])==len(a['warningPayloads'][1])
    expected={(key,i) for key,seq in by_key.items() if key[0] in ('later','rename99','rename199')
              and key[1] in ('Prefix','Standing') for i in range(len(seq))}
    assert seen==expected and len(seen)==44
    for (k,m),seq in by_key.items():
        if m in SHARED:
            for s in seq:
                assert s['audit']['1']['withoutPayload']['ok']
    return len(seen)

if __name__=='__main__':
    records=extract(sys.argv[1:]) if sys.argv[1:] else json.loads(gzip.decompress(PATH.read_bytes()))
    main=json.loads(gzip.decompress(PATH.with_name('face.json.gz').read_bytes()))
    print('Matched visible warning locations and markers',check(records,main))
    if sys.argv[1:]:
        PATH.write_bytes(gzip.compress(json.dumps(records,separators=(',',':')).encode(),mtime=0))
