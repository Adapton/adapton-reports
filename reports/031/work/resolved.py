"""Import and validate the fixed-shape matrix replay, then rebuild its tables."""
import json,sys
from pathlib import Path
from statistics import median,mean

here=Path(__file__).resolve().parent
clients=dict(adapton='Adapton',plan='Compiled plan',bound='Bound slots',peer='Incremental',fresh='Fresh')
seeds=range(12345,12348)
cases=[(n,s) for n in (128,512) for s in 'AB']

def read(lines):
    data={}
    for line in lines:
        n,s,k,c,r,a=json.loads(line)
        assert (n,s,k,c,r) not in data
        if r<0:assert len(a)==33 and all(len(x)==5 and min(x)>=0 for x in a)
        else:assert len(a)==35 and min(a)>=0 and a[2:]==sorted(a[2:]) and sum(a[:2])<=a[2]
        data[n,s,k,c,r]=a
    assert set(data)=={(n,s,k,c,r) for n,s in cases for k in seeds for c in clients for r in range(-1,5)}
    for n,s in cases:
        for k in seeds:
            for c in ('plan','bound'):
                for x,y in zip(data[n,s,k,'adapton',-1],data[n,s,k,c,-1]):
                    assert x[1:3]==y[1:3]
    return data

def times(a):
    return [a[0],a[1],a[2]-a[0]-a[1],a[2],a[-1]-a[2],a[-1]]

def report(d):
    summary=[];counter=[]
    for n,s in cases:
        print(n,s)
        all_times={}
        for c,label in clients.items():
            mids=[list(map(median,zip(*(times(d[n,s,k,c,r]) for r in range(5))))) for k in seeds]
            all_times[c]=mids
            med=[median(col)/1e6 for col in zip(*mids)]
            work=list(map(mean,zip(*(v for k in seeds for v in d[n,s,k,c,-1][1:]))))
            print(c,*[round(x,3) for x in med], 'work',*[round(x,2) for x in work])
            summary.append([f'{n} · {s}',label,*[f'{x:,.3f}' for x in med]])
            if c in ['adapton','plan','bound']:
                counter.append([f'{n} · {s}',label,*[f'{x:,.1f}' for x in work[:4]],f'{work[4]/1000:.1f}'])
        for a,b in [('plan','adapton'),('bound','plan'),('bound','adapton'),('bound','peer')]:
            print(a,b,'wins for opening, repairs, session',
                  [sum(x[i]<y[i] for x,y in zip(all_times[a],all_times[b])) for i in (3,4,5)])
    return summary,counter

def render(rows):
    page=here.parent/'index.html'
    html=page.read_text()
    for tag,head,body in [('phase',['Size · edit','Client','Prepare','Bind','First demand','Opening','Repairs','Session'],rows[0]),
                          ('slots',['Size · edit','Client','Lookups','Reused edges','New edges','Symbols','kB'],rows[1])]:
        a,b=f'<!-- {tag} -->',f'<!-- /{tag} -->'
        assert html.count(a)==html.count(b)==1
        table=['<div class="scroll"><table><thead><tr>'+''.join(f'<th>{x}</th>' for x in head)+'</tr></thead><tbody>']
        for line in body:table.append('<tr>'+''.join(f'<td>{x}</td>' for x in line)+'</tr>')
        table.append('</tbody></table></div>')
        html=html.split(a)[0]+a+'\n'+'\n'.join(table)+'\n'+b+html.split(b)[1]
    page.write_text(html)

if __name__=='__main__':
    target=here/'resolved.jsonl'
    if sys.argv[1:]:
        lines=[l.split('LINK ')[1].strip() for f in sys.argv[1:] for l in Path(f).read_text().splitlines() if 'LINK [' in l]
        read(lines)
        target.write_text('\n'.join(lines)+'\n')
    rows=report(read(target.read_text().splitlines()))
    if '<!-- phase -->' in (here.parent/'index.html').read_text():render(rows)
