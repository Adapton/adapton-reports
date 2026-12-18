"""Read the three timing logs and three memory logs from the Hazel fan-out job."""
from pathlib import Path
import re,json,sys
from collections import defaultdict
here=Path(__file__).parent
times=defaultdict(lambda:defaultdict(dict))
space=defaultdict(lambda:defaultdict(dict))
for p in sys.argv[1:]:
    for line in Path(p).read_text().splitlines():
        m = re.search(r'(HAZ17|SPACE17) (small|large|chain) (100|400|1000) ([\w-]+) (\d+) (.*)$',line)
        if not m: continue
        tag,shape,n,method,rep,cols=m.groups()
        key=shape+'-'+n
        if tag=='HAZ17':
            j,ms,count=cols.split()
            trial=times[key][method].setdefault(int(rep),[])
            assert int(j)==len(trial)
            trial.append([float(ms),int(count)])
        else:
            row=list(map(int,cols.split()))
            assert len(row)==4 and row[0]>0 and row[2]>0 and int(rep) not in space[key][method]
            space[key][method][int(rep)]=row
reference=json.loads((here/'data.json').read_text())
assert times.keys()==space.keys()==reference.keys()
for key,methods in times.items():
    assert methods.keys()==space[key].keys()==reference[key].keys()|{'Root','W1','W3','W6','WP','WL'}
    for method,runs in methods.items():
        assert set(runs)==set(range(4)) and all(len(t)==13 for t in runs.values())
        assert set(space[key][method])=={0,1,2}
        space[key][method]=[space[key][method][i] for i in range(3)]
        if method in ('W1','W3','W6','WP','WL','Root'):
            for trial,rows in runs.items():
                assert [c for _,c in rows]==[c for _,c in methods['K0B1'][trial]],(key,method)
for name,data in [('memory',space),('fan',times)]:
    (here/(name+'.json')).write_text(json.dumps(data,sort_keys=True,separators=(',',':'))+'\n')
