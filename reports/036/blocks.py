"""Summarize matched blocks. All raw times are microseconds."""
from pathlib import Path
from statistics import median
import csv
import json
import re

here = Path(__file__).resolve().parent
seeds = [17,42,73]
runs, schedules = {}, {}
for filename,case in [('ordinary.log','scope100'),('reach.log','reach')]:
    for line in (here/filename).read_text().splitlines():
        if line.startswith('CHECK '):
            _,c,e,s,*edits=line.split()
            assert case==c and len(edits)==128 and not set(edits[:64]).intersection(edits[64:])
            assert schedules.setdefault((case,int(s)),edits)==edits
        elif line.startswith('BLOCK '):
            c,e,s,path,i,k,opening,blocks=json.loads(line[6:])
            key=(c,e,s,path,k,i)
            assert c==case and key not in runs and len(blocks)==9 and min(blocks)>0
            runs[key]=[opening,*blocks]
assert len(schedules)==6 and len(runs)==768
clients={'peer':'JSI','deferred':'Deferred','once':'Force once','standing':'Export'}
data={}
with (here/'blocks.csv').open('w',newline='') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow('case runtime client seed opening_ms first_A_ms last_A_after_B_ms last_A_after_A_ms later_1024_A_ms session_A_ms'.split())
    for c in ['reach','scope100']:
        for e in ['chrome','native']:
            d=data[c+e]={}
            for k,label in clients.items():
                rows=[]
                for s in seeds:
                    trials=[]
                    for i in range(8):
                        a=runs[c,e,s,'same',k,i]
                        b=runs[c,e,s,'other',k,i]
                        trials.append([a[0],a[1],b[-1],a[-1],sum(a[2:]),sum(a)])
                    row=[median(xs)/1000 for xs in zip(*trials)]
                    rows.append(row)
                    w.writerow([c,e,k,s,*row])
                totals=list(map(median,zip(*rows)))
                w.writerow([c,e,k,'median',*totals])
                d[label]=[totals,*rows]
page=here/'index.html'
tag='<script type="application/json" id="block-data">'
html,n=re.subn(tag+'.*?</script>',lambda _: tag+json.dumps(data,separators=(',',':'))+'</script>',page.read_text(),flags=re.S)
assert n==1
page.write_text(html)
