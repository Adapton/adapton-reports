"""Refresh the inline dashboard after editing benchmarks.json."""
from pathlib import Path
import json
p=Path(__file__).parent
rows=json.loads((p/'benchmarks.json').read_text())
assert len({r[1] for r in rows})==len(rows)
for r in rows:
 assert len(r)==11 and all(r)
 assert r[9] in ("Whole benchmark","Component","Stale component","Retired benchmark","Reference","Planned")
 assert r[4]!="Well polished" or r[9]=="Whole benchmark"
 assert r[4] in ('Well polished','Constraint','Evidence','Audit','Planned')
f=p/'index.html'
start='<script type="application/json" id="data">'
a,b=f.read_text().split(start)
f.write_text(a+start+json.dumps(rows,ensure_ascii=False).replace('<',r'\u003c')+'</script>'+b.split('</script>',1)[1])
head=['Size','K','Mean','Max','Startup','Crossing','By seed','8 edits','32 edits','128 edits']
trials=json.loads((p/'study/reverse.json').read_text())
from html import escape
table='<thead><tr>'+''.join(f'<th>{h}</th>' for h in head)+'</tr></thead><tbody>'
for trial in trials:
 assert len(trial)==len(head)
 table+='<tr>'+''.join(f'<td data-label="{h}">{escape(str(v))}</td>' for h,v in zip(head,trial))+'</tr>'
start='<table class="trial" id="trial">'
a,b=f.read_text().split(start)
f.write_text(a+start+table+'</tbody></table>'+b.split('</table>',1)[1])
