"""Validate the storage experiment and summarize allocation traffic and timing."""
import json
import sys
from statistics import mean,median
from pathlib import Path
from analyze import read, seeds

root=Path(__file__).resolve().parent
clients=['original','keep','bounded','bounded_keep','incremental']
def load(lines):
    data={}
    for line in lines:
        kind,c,s,r,a=json.loads(line)
        k=(kind,c,s,r)
        assert k not in data
        if kind=='ns':
            assert len(a)==129 and sorted(a)==a and a[0]>0
        else:
            assert kind=='bytes' and len(a)==min(32,129-r)
            for row in a:
                assert len(row)==9 and len(row[-1])==15
                b=row[-1]
                assert min(b[:13])>=0 and b[14]>=max(0,b[13])
                assert sum(b[:6])>=b[12] and b[6]>=b[7]>=b[10]>=b[11]
        data[k]=a
    assert set(data)=={(kind,c,s,r) for kind in ['bytes','ns'] for c in clients
                       for s in seeds for r in (range(5) if kind=='ns' else range(0,129,32))}
    return data

def summarize(data):
    previous=read('rs',(root/'rs.jsonl').read_text().splitlines())
    result={}
    for c in clients:
        costs=[]; setup=[]; retained=[]; overall=[]; high=[]; raw=[]; repairs=[]; opened=[]
        for s in seeds:
            rows=[x for j in range(0,129,32) for x in data['bytes',c,s,j]]
            old=previous['check',s,0,'incremental' if c=='incremental' else 'adapton']
            assert [x[:8] for x in rows[1:]]==[x[:8] for x in old]
            bs=[x[-1] for x in rows]
            if c in ['original','incremental']:
                diffs=[sum(x[:6])-y[-1] for x,y in zip(bs[1:],old)]
                assert not any(diffs), (c,s,min(diffs),max(diffs))
            setup.append(bs[0][13])
            retained.append(sum(b[13] for b in bs))
            live=peak=0
            for b in bs:
                peak=max(peak,live+b[14])
                live+=b[13]
            high.append(peak)
            costs.extend(bs[1:])
            runs=[data['ns',c,s,i] for i in range(5)]
            overall.append(median(a[-1] for a in runs)/1e6)
            opened.append(median(a[0] for a in runs)/1e6)
            repairs.append(median(a[-1]-a[0] for a in runs)/1e6)
            raw.extend((y-x)/1000 for run in runs for x,y in zip(run,run[1:]))
        stats=list(map(mean,zip(*costs)))
        print(c,'requested',round(sum(stats[:6]),1),'means',*[round(v,2) for v in stats])
        print('live opening/end, peak kB',*[round(mean(a)/1000,1) for a in (setup,retained,high)])
        print('setup/repair/total ms, p95 us',*[round(median(a),3) for a in (opened,repairs,overall)],round(sorted(raw)[int(.95*len(raw))],2))
        result[c]=(costs,overall,repairs)
        for k in (1,2):
            print('wins vs original',sum(x<y for x,y in zip(result[c][k],result['original'][k])))
    return result

if __name__=='__main__':
    target=root/'storage.jsonl'
    if len(sys.argv)>1:
        lines=[x.split('ALLOC ')[1].strip() for x in Path(sys.argv[1]).read_text().splitlines() if 'ALLOC [' in x]
        summarize(load(lines))
        target.write_text('\n'.join(lines)+'\n')
    else:
        summarize(load(target.read_text().splitlines()))
