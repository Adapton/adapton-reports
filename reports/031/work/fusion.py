"""Validate the three job logs, summarize the matrix pairs and classify scope edits."""
from pathlib import Path
from statistics import median,mean
import json,sys
root=Path(__file__).resolve().parent
cases=[(n,s) for n in [128,512] for s in 'AB']
clients=dict(adapton='Adapton',separate='Separate',fused='Fused',peer='Incremental')
seeds=range(12345,12348)
m={}
scope={}
def ingest(row,kind):
    key=tuple(row[:-1])
    d=m if kind=='LINK' else scope
    assert key not in d
    d[key]=row[-1]
if sys.argv[1:]:
    for arg in sys.argv[1:]:
        for line in Path(arg).read_text().splitlines():
            for tag in ('LINK','SCOPE'):
                if tag+' [' in line: ingest(json.loads(line.split(tag+' ',1)[1]),tag)
else:
    for name,kind in [('fusion','LINK'),('scope-checks','SCOPE')]:
        for line in (root/(name+'.jsonl')).read_text().splitlines(): ingest(json.loads(line),kind)
assert set(m)=={(n,s,k,c,r) for n,s in cases for k in seeds for c in clients for r in range(-1,12)}
assert set(scope)=={(w,d,k,c) for w,d in [(1,'original'),(8,'original'),(8,'reach')] for k in (17,42,73) for c in ('general','bespoke')}
for (*_,r),v in m.items():
    if r==-1: assert len(v)==33 and all(len(x)==21 and min(x)>=0 for x in v)
    else: assert len(v)==35 and min(v)>=0 and sum(v[:2])<=v[2] and v[2:]==sorted(v[2:])
def tr(cells):
    return '<tr>'+''.join(f'<td>{x}</td>' for x in cells)+'</tr>'
def med(rows):return list(map(median,zip(*rows)))
def times(v):return v[2],v[-1]-v[2],v[-1]
mt,work,st=[],[],[]
alltimes={}
for n,s in cases:
    label=f'{n} · {s}'
    for k in seeds:
        for x,y in zip(m[n,s,k,'separate',-1],m[n,s,k,'fused',-1]):
            assert x[:4]+x[5:15]+x[19:]==y[:4]+y[5:15]+y[19:]
            assert x[15]==y[15]+y[17] and x[16]==y[16]+y[18]
            assert sum(y[19:])==y[8]
    for c,title in clients.items():
        a=[med(times(m[n,s,k,c,r]) for r in range(12)) for k in seeds]
        alltimes[n,s,c]=a
        stats=list(map(mean,zip(*(x for k in seeds for x in m[n,s,k,c,-1][1:]))))
        cells=[label,title,*[f'{x/1e6:.3f}' for x in med(a)],f'{stats[4]/1000:.1f}']
        mt.append(tr(cells))
        print(*cells)
        if c=='fused':
            work.append(tr([label,*[f'{stats[i]:.1f}' for i in (19,20,17,18,15,16)]]))
            print('work',*[round(z,2) for z in stats])
for c in ('separate','fused'):
    vals=[x for n,s in cases for k in seeds for x in m[n,s,k,c,-1][1:]]
    print(c,'totals',list(map(sum,zip(*vals))))
for a,b in [('fused','separate'),('fused','peer'),('separate','peer'),('adapton','peer')]:
    savings=[[100*(1-x/y) for x,y in zip(i,j)] for n,s in cases for i,j in zip(alltimes[n,s,a],alltimes[n,s,b])]
    print(a,'vs',b,'wins',[sum(x>0 for x in col) for col in zip(*savings)],'median % saved',med(savings))
groups={}
for (w,d,k,c),rows in scope.items():
    assert len(rows)==128
    for i,row in enumerate(rows,1):
        assert len(row)==14 and row[0]==i and min(row)>=0
        assert sum(row[8:])==row[4] and row[3]<=row[2]
        assert row[1:4]==scope[w,d,k,'general'][i-1][1:4]
        category=2 if row[3] else int(row[2]>0)
        groups.setdefault((c,category),[]).append(row)
for (c,category),rows in sorted(groups.items()):
    z=list(map(sum,zip(*rows)))
    passes=sum(z[8::2])
    print(c,category,len(rows),z,'pass',passes,'edits with passes',sum(sum(x[8::2])>0 for x in rows))
    st.append(tr([c.title(),['Same answers','Binder only','Type changed'][category],len(rows),z[4],passes,z[6],z[7]]))
for key,rows in sorted(scope.items()):
    print(key,'checked, held, aligned, reran',*[sum(x[i] for x in rows) for i in (4,5,6,7)])
if sys.argv[1:]:
    for d,name in [(m,'fusion'),(scope,'scope-checks')]:
        (root/(name+'.jsonl')).write_text(''.join(json.dumps([*k,v],separators=(',',':'))+'\n' for k,v in sorted(d.items())))
page=root.parent/'index.html'
s=page.read_text()
for tag,rows in [('fusion',mt),('forward',work),('scopechecks',st)]:
    start,end=f'<!-- {tag} -->',f'<!-- /{tag} -->'
    first,rest=s.split(start)
    _,last=rest.split(end)
    s=first+start+'\n'+'\n'.join(rows)+'\n'+end+last
page.write_text(s)
