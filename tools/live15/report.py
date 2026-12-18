"""Assemble the self-contained Report 015 from validated measurements."""
import json
from readers import illustrations
from pathlib import Path
here=Path(__file__).resolve().parent
reports=here.parents[1]/'reports'
rows={}
for path in sorted((here/'raw').glob('*.json')):
    block=json.loads(path.read_text())
    assert [r[0] for r in block]==[0,1,10,100,1000,10000]
    assert all(len(r)==12 and r[1:3]==[15,14] and r[4]>0 and 0<=r[8]<=r[9]<=r[10]<=r[11] for r in block),path
    assert all(a[5]<=b[5] and a[6]<=b[6] for a,b in zip(block,block[1:])),path
    rows[path.stem]=block
for kind in ['sort','type']:
    assert [r[3] for r in rows['mofixed-'+kind]]==[0,6,33,303,3003,30003]
    for key in ['ml','lean','rs','py','ts','jl','ex','swift','hs','rkt','mo','scala','fum','clean','cleanfixed']:
        assert key+'-'+kind in rows
        if key.startswith('clean'):assert all(r[3]==0 for r in rows[key+'-'+kind])
assert len(rows)==32 and len((here/'history.txt').read_text().splitlines())==4
base=(reports/'014/index.html').read_text().split('<style>')[1].split('@media print')[0]
page=(here/'body.html').read_text().replace('FIGURES_HERE',illustrations()).replace('BASE_STYLE',base).replace('SCRIPT_HERE',(here/'plot.js').read_text()).replace('DATA_HERE',json.dumps(rows,separators=(',',':')))
out=reports/'015'
out.mkdir(exist_ok=True)
(out/'index.html').write_text(page)
