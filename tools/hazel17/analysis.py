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

def appendix_b():
    html=(here/'analysis.html').read_text().replace('SOURCE17','https://github.com/Adapton/adapton-reports/blob/main/tools/hazel17')
    js=(here/'analysis.js').read_text().replace('PROBE_SAMPLES',json.dumps(aggregate(False))).replace('RENAME_SAMPLES',json.dumps(aggregate(True))).replace('STABLE_SAMPLES',json.dumps(aggregate(True,True)))
    return html+'<script>'+js+'</script>'
