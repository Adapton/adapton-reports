"""Aggregate matched samples at build time. Keep trial totals paired across checkpoints."""
import csv,json
from pathlib import Path
from statistics import median
from collections import defaultdict
here=Path(__file__).parent

def aggregate(rename, stable=False):
    groups=defaultdict(list)
    totals=defaultdict(float)
    path=here/('stable.csv' if stable else 'renames.csv' if rename else 'probe.csv')
    with path.open() as f:
        for row in csv.DictReader(f):
            n,m=row['n'],row['method']
            ms=float(row['cpu_ms'])
            if rename:
                if row['end']=='0': continue
                key=n,row['mode'],m,row['trial']
                totals[key]+=ms
                ms=totals[key]
                group=n,row['mode'],row['end']
            else:
                group=n,row['stage'],row['variant']
            fields=['nodes','edges','bytes']+([] if rename else ['gets','puts','analyses'])
            groups[group,m].append([int(row[k]) for k in fields]+[ms])
    out={}
    for (group,m),samples in groups.items():
        assert len(samples)==(9 if rename else 12)
        columns=list(zip(*samples))
        out.setdefault('-'.join(group),{})[m]=[median(c) for c in columns]+[min(columns[-1]),max(columns[-1])]
    expected={'direct','B5','stable' if stable else 'B1'}
    assert all(set(row)==expected for row in out.values())
    assert len(out)==(18 if rename else 24)
    return out

def scale_samples():
    """Pair each measurement with its own baseline before summarizing across trials."""
    out={}
    for source in ['scale','spread']:
        totals=defaultdict(float)
        work=defaultdict(int)
        previous={}
        baseline={}
        groups=defaultdict(list)
        with (here/(source+'.csv')).open() as f:
            for r in csv.DictReader(f):
                method=r['method']
                mode='spread' if source=='spread' else r['mode']
                key=mode,method,int(r['trial'])
                end=int(r['end'])
                assert r['n']=='5000' and int(r['start'])==previous.get(key,0)
                previous[key]=end
                size=int(r['bytes'])
                nodes=int(r['nodes'])
                if end==0:
                    assert key not in baseline
                    baseline[key]=(size,nodes)
                else:
                    totals[key]+=float(r['cpu_ms'])
                initial,count=baseline[key]
                if method=='direct':
                    assert nodes-count==(min(2,end) if mode=='toggle' else end)
                if method=='stable':
                    assert nodes==count
                counts=[]
                if mode=='spread':
                    for field in ['gets','puts','checks']:
                        work[key,field]+=int(r[field])
                        counts.append(work[key,field])
                    assert counts[-1]==end
                groups[mode,end,method].append((totals[key],size,size-initial,nodes,int(r['edges']),*counts))
        assert len(previous)==(16 if source=='spread' else 64)
        assert set(previous.values())==({100} if source=='spread' else {150000})
        for (mode,end,m),values in groups.items():
            assert len(values)==(4 if mode=='spread' else 8)
            cols=list(zip(*values))
            out.setdefault(mode,{}).setdefault(end,{})[m]=[median(c) for c in cols[:5]]+[min(cols[0]),max(cols[0])]+[median(c) for c in cols[5:]]
    assert {k:len(v) for k,v in out.items()}=={'spread':6,'fresh':12,'toggle':12}
    assert all(set(row)=={'B1','B5','direct','stable'} for samples in out.values() for row in samples.values())
    return out

def appendix_b():
    html=(here/'analysis.html').read_text().replace('SOURCE17','https://github.com/Adapton/adapton-reports/blob/main/tools/hazel17')
    js=(here/'analysis.js').read_text().replace('PROBE_SAMPLES',json.dumps(aggregate(False))).replace('RENAME_SAMPLES',json.dumps(aggregate(True))).replace('STABLE_SAMPLES',json.dumps(aggregate(True,True)))
    js=js.replace('SCALE_SAMPLES',json.dumps(scale_samples()))
    return html+'<script>'+js+'</script>'
