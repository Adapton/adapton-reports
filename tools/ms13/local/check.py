"""Run two logging builds. Each driver checks every output against a fresh sort."""
import re
import hashlib, json, subprocess, sys
from pathlib import Path

key, before, after = sys.argv[1:]
lean = key=='lean'
sizes = [32,64,128,256] if lean else [4096,8192,16384,32768]
cases = [(n,s) for n in sizes for s in range(11,16)]
data = ''.join(f'{n} {s} 16 0\n' for n,s in cases)
def run(cmd):
    p = subprocess.Popen([cmd],text=True,stdin=subprocess.PIPE,stdout=subprocess.PIPE)
    p.stdin.write(data)
    p.stdin.close()
    for line in p.stdout:
        if line.lstrip().startswith('{'):
            # One new graph owner per run. Verify all printed handles share it.
            if key in ('swift','ex'):
                pattern = r'owner: [A-F0-9-]{36}' if key=='swift' else r'#Reference<[0-9.]+>'
                owners = set(re.findall(pattern,line))
                assert len(owners)==1
                line = line.replace(owners.pop(),'<owner>')
            yield json.loads(line)
    assert p.wait()==0

def digest(x):
    return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()

index = [(n,s,c) for n,s in cases for c in ([n] if lean else [256,n//10,n])]
records = []
for (n,s,c),a,b in zip(index,run(before),run(after),strict=True):
    counts = [len(a[k]) for k in ('events','nodes','edges')]
    assert min(counts)>0 and {r['edge']['status'] for r in a['edges']}=={'aligned','signaled'}
    if a!=b:
        for k in a:
            if a[k]!=b[k]:
                for x,y in zip(a[k],b[k]):
                    if x!=y:
                        i = next((i for i,(u,v) in enumerate(zip(str(x),str(y))) if u!=v),0)
                        print(k,i,str(x)[max(0,i-30):i+80],str(y)[max(0,i-30):i+80])
                        break
        raise ValueError((n,s,c,counts))
    records.append([n,s,c,*counts,digest(a),digest(b)])
    print(key,n,s,c,counts,flush=True)
(Path(__file__).parent/'raw'/f'{key}-history.json').write_text(json.dumps(records)+'\n')
