"""Import REPLAY lines from work/run.py. Run with no arguments to summarize archived data."""
from pathlib import Path
from statistics import median, mean
import sys,json

here=Path(__file__).resolve().parent
seeds=range(12345,12352)
programs={'rs':['adapton','incremental','physical'],'ml':['adapton','structural','physical','packed']}
def read(lang,lines):
    methods=programs[lang]
    data={}
    for line in lines:
        mode,s,r,c,v=json.loads(line)
        key=(mode,s,r,c)
        assert key not in data
        if mode=='check':
            assert len(v)==len(set(x[0] for x in v))==128
            assert all(len(x)==9 and min(x)>=0 and x[5]>=x[6] for x in v)
        else:
            assert len(v)==129 and v==sorted(v)
        data[key]=v
    assert set(data)=={(m,s,r,c) for s in seeds for c in methods for m in ('time','check')
                       for r in range(len(methods) if m=='time' else 1)}
    return data

def analyze(lang,path=None):
    target=here/(lang+'.jsonl')
    if path:
        lines=[line.split('REPLAY ')[1].strip() for line in Path(path).read_text().splitlines() if 'REPLAY [' in line]
        read(lang,lines)
        target.write_text('\n'.join(lines)+'\n')
    data=read(lang,target.read_text().splitlines())
    counts={};times={};totals={}
    for c in programs[lang]:
        counts[c]=[];times[c]=[];totals[c]=[]
        for s in seeds:
            counts[c]+=data['check',s,0,c]
            runs=[data['time',s,i,c] for i in range(len(programs[lang]))]
            t=list(zip(*runs))
            times[c].extend(median(b-a for a,b in zip(x,y))/1000 for x,y in zip(t,t[1:]))
            totals[c].append([median(v)/1e6 for v in [t[0],[a[-1]-a[0] for a in runs],t[-1]]])
        print(lang,c,'setup, edits, session ms',*[round(median(x),3) for x in zip(*totals[c])])
        print('mean per edit',*[round(mean(x),2) for x in list(zip(*counts[c]))[1:]])
    peer=programs[lang][1]
    for c in programs[lang]:
        assert all(x[0]==y[0] for x,y in zip(counts[c],counts[peer]))
        print(c,'sessions ahead of adapton',sum(x[2]<y[2] for x,y in zip(totals[c],totals['adapton'])))
    for group in [False,True]:
        indices=[i for i,v in enumerate(counts[peer]) if bool(v[1])==group]
        print(len(indices),'edits with peer merges',group)
        for c in programs[lang]:
            print(c,'median us, mean merges/items, bytes',round(median(times[c][i] for i in indices),2),
                  *[round(mean(counts[c][i][k] for i in indices),2) for k in (1,2,8)])
    return counts

if __name__=='__main__':
    for lang in programs:
        if len(sys.argv)>1 and lang!=sys.argv[1]: continue
        analyze(lang,sys.argv[2] if len(sys.argv)>1 else None)
    if len(sys.argv)==1:
        ml,rs=[read(lang,(here/(lang+'.jsonl')).read_text().splitlines()) for lang in ('ml','rs')]
        for a,b in [('structural','incremental'),('adapton','adapton'),('physical','physical')]:
            pairs=[(x,y) for s in seeds for x,y in zip(ml['check',s,0,a],rs['check',s,0,b])]
            print(a,'edits matching by column',*[sum(x[i]==y[i] for x,y in pairs) for i in range(9)])
        assert all(x[:8]==y[:8] for s in seeds for x,y in zip(ml['check',s,0,'structural'],ml['check',s,0,'packed']))
