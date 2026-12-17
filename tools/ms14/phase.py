"""Run a driver with marks.py applied. Save phase durations in nanoseconds."""
from pathlib import Path
import json,sys,subprocess
here=Path(__file__).parent
k,*cmd=sys.argv[1:]
cases=[(n,s,16,s%4) for n in (4096,8192,16384,32768) for s in range(10,16)]
out=subprocess.check_output(cmd,input=''.join('%d %d %d %d\n'%c for c in cases),text=True)
lines=iter(l for l in out.splitlines() if l.startswith('M '))
records=[]
for n,s,m,r in cases:
    caps=[0,256,n//10,n]
    for cap in caps[r:]+caps[:r]:
        if not cap:continue
        stamps=list(map(int,next(lines).split()[1:]))
        assert len(stamps)==35,(n,s,cap,len(stamps))
        spans=[b-a for a,b in zip(stamps,stamps[1:])]
        assert min(spans)>=0 and sum(spans)>0
        if s>10:records.append([n,s,cap,spans])
assert next(lines,None)==None
(here/'raw'/f'{k}.json').write_text(json.dumps(records)+'\n')
