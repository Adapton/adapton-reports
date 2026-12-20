"""Refresh the inline dashboard after editing benchmarks.json."""
from pathlib import Path
import json
p=Path(__file__).parent
rows=json.loads((p/'benchmarks.json').read_text())
assert len({r[1] for r in rows})==len(rows)
for r in rows:
 assert len(r)==8 and all(r)
 assert r[4] in ('Polished here','Constraint','Evidence','Audit','Planned')
f=p/'index.html'
start='<script type="application/json" id="data">'
a,b=f.read_text().split(start)
f.write_text(a+start+json.dumps(rows,ensure_ascii=False).replace('<',r'\u003c')+'</script>'+b.split('</script>',1)[1])
