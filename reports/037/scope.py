"""Summarize only oracle-checked runs. Compare edit traces before pairing."""
from pathlib import Path
from statistics import median
import sys,json
traces={}
counts={}
for path in sys.argv[1:]:
    for file in sorted(Path(path).rglob("scope.log")):
        count=None
        for line in file.read_text(errors="replace").splitlines():
            if line.startswith("BEGIN "):count=None
            if line.startswith("BINDERS "):count=int(line.split()[1])
            if not line.startswith("ROW "):continue
            _,n,w,seed,arm,i,omit,ms,work,m=line.split()
            key=int(n),int(w),int(seed)
            if count is not None:
                assert counts.setdefault(key,count)==count
            rows=traces.setdefault(key,{}).setdefault(arm,[])
            assert int(i)==len(rows) and float(ms)>=0
            assert (int(omit)==-1 if int(i)%2==0 else 8<=int(omit)<int(n))
            rows.append((int(omit),float(ms),int(work),int(m)))
out=[]
for key,arms in sorted(traces.items()):
    ref=arms['fresh']
    assert len(ref)==129
    d=dict(slots=key[0],width=key[1],seed=key[2],binders=counts.get(key),
           chunks=ref[0][-1],omitted=[x[0] for x in ref[1::2]],clients={})
    for arm,rows in sorted(arms.items()):
        assert all((a[0],a[-1])==(b[0],b[-1]) for a,b in zip(ref,rows))
        if len(rows)!=129:
            d['clients'][arm]=dict(completed=len(rows))
            continue
        ts=[r[1] for r in rows]
        sums=[];diff=0
        for t,b in zip(ts,ref):
            diff+=t-b[1]
            sums.append(diff)
        last=max([i for i,v in enumerate(sums) if v>=0],default=-1)
        d['clients'][arm]=dict(start=ts[0],repair=round(sum(ts[1:]),6),total=round(sum(ts),6),
              median=median(ts[1:]),late64=round(sum(ts[65:]),6),
              ahead_of_fresh_after=last+1 if last<128 else None,
              median_items=median([r[2] for r in rows[1:]]) if arm=='defstatics' else None)
    out.append(d)
print(json.dumps(out,indent=1))