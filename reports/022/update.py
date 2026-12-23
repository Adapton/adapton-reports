"""Refresh the inline dashboard after editing benchmarks.json."""
from pathlib import Path
import json
p=Path(__file__).parent
rows=json.loads((p/'benchmarks.json').read_text())
assert len({r[1] for r in rows})==len(rows)
for r in rows:
 assert len(r)==12 and all(r) and r[11]["status"] in ("Unassessed","Evidence","Polished","Well polished","Constraint")
 assert r[9] in ("Whole benchmark","Component","Stale component","Retired benchmark","Reference","Planned")
 assert r[4]!="Well polished" or r[9]=="Whole benchmark"
 assert r[4] in ('Polished','Well polished','Constraint','Evidence','Audit','Planned')
f=p/'index.html'
start='<script type="application/json" id="data">'
a,b=f.read_text().split(start)
f.write_text(a+start+json.dumps(rows,ensure_ascii=False).replace('<',r'\u003c')+'</script>'+b.split('</script>',1)[1])
head=['Size','K','Mean','Max','Startup','Crossing','By seed','8 edits','32 edits','128 edits']
trials=json.loads((p/'study/reverse.json').read_text())
from html import escape
def block(k):
 # Double one dimension at a time. All glyphs share a unit scale.
 x,y,z=[2**((k+i)//3) for i in (2,1,0)]
 assert x*y*z==2**k
 def face(w,h,m,color):
  grid=''.join(f'M{i} 0V{h}' for i in range(1,w))+''.join(f'M0 {j}H{w}' for j in range(1,h))
  return (f'<g transform="matrix({m})"><path fill="{color}" d="M0 0H{w}V{h}H0Z"/>'
          f'<path fill="none" stroke-width=".12" stroke-opacity=".72" d="{grid}"/></g>')
 return (f'<g id="block-{k}" transform="translate({3*(y-x)} {(1.5*(x+y)-3.5*z)/2})" stroke="#174c49" stroke-width=".26" stroke-linejoin="round">'
         +face(y,z,'-3 -1.5 0 3.5 0 0','#4ba994')
         +face(x,z,'3 -1.5 0 3.5 0 0','#77d9ba')
         +face(x,y,'3 -1.5 -3 -1.5 0 0','#c4f5df')+'</g>')

def chip(label,style):
 return f'<span class="cross {style}">{escape(str(label))}</span>'

def crossing(value):
 if value=='—':return chip(value,'neutral')
 n=int(value)
 for limit in (1,5,10,20):
  if n<=limit:return chip(value,f'c{limit}')
 return chip(value,'slow' if n>50 else 'neutral')

def speedup(value):
 n=float(value.removesuffix('×'))
 for stop,style in [(0.5,'slow'),(1,'c20'),(2,'neutral'),(5,'c10')]:
  if n<stop:return chip(value,style)
 return chip(value,'c5' if n<=10 else 'c1')

def cell(h,v):
 if h=='Crossing':return crossing(v)
 if h=='By seed':return ' / '.join(crossing(x) for x in v.split(' / '))
 if h.endswith(' edits'):return speedup(v)
 if h!='K':return escape(str(v))
 return (f'<b>K{v}</b> · <span class="approx">≈ {2**v:,}</span>'
         f'<svg width="74" height="64" viewBox="-38 -33 76 66" aria-hidden="true"><use href="#block-{v}"/></svg>')

defs='<svg width="0" height="0" style="position:absolute" aria-hidden="true"><defs>'+''.join(block(k) for k in sorted({t[1] for t in trials}))+'</defs></svg>'
table='<thead><tr>'+''.join(f'<th>{h}</th>' for h in head)+'</tr></thead><tbody>'
for trial in trials:
 assert len(trial)==len(head)
 table+='<tr>'+''.join(f'<td data-label="{h}">{cell(h,v)}</td>' for h,v in zip(head,trial))+'</tr>'
start='<table class="trial" id="trial">'
a,b=f.read_text().split(start)
a=a.split('<!-- chunk glyphs -->')[0]+'<!-- chunk glyphs -->'+defs
f.write_text(a+start+table+'</tbody></table>'+b.split('</table>',1)[1])
