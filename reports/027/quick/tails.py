"""Find pivot-related tails from independent count runs."""
from pathlib import Path
import os,json,subprocess,statistics
root=Path(os.getenv('BIN','../ports')).resolve()
out=[]
for n in [10000,50000]:
 for k in [9,10]:
  all_edits=[]
  for seed in [12345,12346,12347]:
   lines=subprocess.check_output([root/'qml-count','count','anchor',str(seed),'random','1',str(k),str(n)],text=True).splitlines()
   rust=subprocess.check_output([root/'qrs-count','sort',str(n),str(k),str(seed),'inc','count'],text=True).splitlines()
   for row,r in list(zip(lines,rust,strict=True))[1:]:
    a=list(map(int,row.split(',')[3:]))
    counts=[a[j] for j in [3,6,7,8,9,14]]
    assert counts==list(map(int,r.split()))
    all_edits.append([seed,*a[:3],*counts])
  out.append(dict(n=n,k=k,edits=all_edits))
  print(n,k,sorted(all_edits,key=lambda r:-r[-1])[:2],flush=True)
Path('tails.json').write_text(json.dumps(out,separators=(',',':')))
