"""Summarize paired runs within each runner. Setup and edits are separate."""
from statistics import median
from pathlib import Path
import json
def metrics(samples):
    runs=[s for i,s in samples.items() if int(i)]
    def md(j):return median(t[j][0] for t in runs)
    return [md(0),median(md(j) for j in range(1,13,2)),median(md(j) for j in range(2,13,2)),median(sum(m for m,c in t) for t in runs),md(3),median(t[3][1] for t in runs)]
def show(data):
    for case,rows in data.items():
        print(case)
        for name,row in rows.items():
            print(name,*(round(x,2) for x in metrics(row)))
    if 'dev' in next(iter(data.values())):
        for a,b in [('dev','fixed'),('direct','DefStatics'),('K0B1','DefStatics'),('direct','K0B1')]:
            pairs=[(metrics(m[a]),metrics(m[b])) for m in data.values()]
            print(a,b,[(sum(x[i]<y[i] for x,y in pairs),round(median(y[i]/x[i] for x,y in pairs if x[i]),2)) for i in range(5)])
if __name__=='__main__':
    for f in ['data','engines']:
        path=Path(__file__).with_name(f+'.json')
        if path.exists():show(json.loads(path.read_text()))
