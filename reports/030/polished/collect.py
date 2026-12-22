"""Convert complete workflow output (or artifact logs) to one raw file per case."""
from pathlib import Path
import json,sys
root=Path(__file__).resolve().parent

def parse(lines):
    batches={}
    for line in lines:
        if 'SCOPE [' not in line: continue
        driver,n,w,seed,i,c,v=json.loads(line.split('SCOPE ',1)[1])
        key=f'{driver}-{n}-{w}'
        samples=batches.setdefault(key,{})
        assert len(v)==129 and all(type(x)==int and x>=0 for x in v) and sorted(v)==v
        tag=f'{seed}/{i}/{c}'
        assert tag not in samples
        samples[tag]=v
    assert batches
    for k,v in batches.items():
        validate(k,v)
        (root/(k+'.json')).write_text(json.dumps(v,separators=(',',':'))+'\n')

def validate(key,samples):
    seeds=[17,42,73] if key.startswith(('original','reach')) else [12345,12346,12347]
    clients=['fresh','adapton','peer'] if key.startswith('reverse') else ['fresh','general','bespoke','peer']
    if key.startswith("rust"):clients.append("incremental")
    assert set(samples)=={f'{s}/{i}/{c}' for s in seeds for i in range(len(clients)) for c in clients}
    assert all(len(v)==129 and sorted(v)==v and v[0]>0 for v in samples.values())
    return seeds,clients

if __name__=='__main__':
    for f in sys.argv[1:]: parse(Path(f).read_text().splitlines())
