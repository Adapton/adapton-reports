from results import summarize
from pathlib import Path
from statistics import median
from math import floor,ceil
import json
out="""<!doctype html><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>Deep edits in Hazel</title>
<style>body{margin:4vw auto;max-width:780px;padding:0 4%;font:17px/1.52 system-ui;color:#172c3c;background:#f8faf9}h1,h2{line-height:1.13}header{position:sticky;top:0;background:#f8faf9;padding:.7em 0;z-index:1}section{padding:1em;background:white;border-radius:12px;margin:1em 0}svg{width:100%;font:15px system-ui}table{width:100%;text-align:right;font-variant-numeric:tabular-nums}th:first-child,td:first-child{text-align:left}td,th{border-bottom:1px solid #ddd;padding:.3em}body:not(.all) .full,.all .zoom{display:none}small{color:#436274}button{font:inherit}</style>
<small>HAZEL &nbsp; / &nbsp; ISSUE 97 &nbsp; / &nbsp; LOCAL PILOT</small><h1>How much work does one edited binding save?</h1>
<p>For a digit edit in a 200-let helper, the binding graph checks one binding twice, once per scope. An index updates the result without visiting the enclosing lets in the checker. The adapter still copies 622 arrays and updates 104 expression-map entries. Type changes recheck the edited binding and its reader, then finish all 200 lets twice.</p>
<p><b>Binding</b> tracks actual variable lookups and indexes the edited literal. <b>Context</b> is the previous inner graph. <b>Item</b> selects top-level items. All three use the same DefStatics adapter.</p>
<script>function showFresh(on){document.body.classList.toggle('all',on);document.querySelectorAll('input').forEach(el=>el.checked=on)}</script><header><label><input type=checkbox onchange="showFresh(this.checked)"> Show Fresh on all plots</label></header>
<p>Each line starts at median startup and adds the median repair cost per edit. The horizontal axis counts edits. The vertical axis shows projected cumulative milliseconds. Each plot gives the first whole edit at which Binding is strictly cheaper than DefStatics, assuming one edit class repeats. Small differences can be noise.</p>"""
colors=['#606a75','#1d58ab','#9260b9','#ae521e','#008365']
for n in [5,50,200]:
 values=list(summarize(n))
 print(n,values)
 out+=f'<h2>{n} inner lets</h2><table><tr><th>Engine</th><th>Start</th><th>Digit</th><th>Type</th></tr>'
 for color,label,v in zip(colors,['Fresh','DefStatics','Item','Context','Binding'],values):
  out+=f'<tr style="color:{color}"><th>{label}</th>'+''.join(f'<td>{x:.2f}</td>' for x in v)+'</tr>'
 out+='</table>'
 for col,label in [(1,'Digit edit'),(2,'Type change')]:
  gap=values[4][0]-values[1][0];save=values[1][col]-values[4][col]
  first=max(0,floor(round(gap/save,7))+1) if save>0 else ('Never' if gap>=0 else 0)
  out+=f'<section><b>{label}</b> · Binding first leads DefStatics at edit <strong>{first}</strong>' if first!='Never' else f'<section><b>{label}</b> · Binding never overtakes DefStatics in this model'
  out+='<div><label><input type=checkbox onchange="showFresh(this.checked)"> Show Fresh on all plots</label></div>'
  end=max(10,ceil(first/5)*5 if first!='Never' else 0)
  for css,start in [('zoom',1),('full',0)]:
   lo=floor(min(v[0] for v in values[start:])/5)*5
   hi=ceil(max(v[0]+end*v[col] for v in values[start:])/5)*5
   def y(t):return 230-205*(t-lo)/(hi-lo)
   out+=f'<svg class="{css}" viewBox="0 0 670 285" role="img" aria-label="{label} cumulative cost for {n} lets">'
   for k in range(6):
    v=lo+(hi-lo)*k/5
    out+=f'<path d="M70 {y(v)}h570" stroke="#ddd"/><text x="61" text-anchor="end" y="{y(v)+5}">{v:g}</text><text x="{70+k*114}" y="252" text-anchor="middle">{end*k//5}</text>'
   for idx in range(start,5):
    v=values[idx]
    out+=f'<path d="M70 {y(v[0])}L640 {y(v[0]+v[col]*end)}" stroke="{colors[idx]}" stroke-width="3"/>'
   out+=' <text x="10" y="14">ms</text><text x="335" y="279">Edits</text></svg>'
  out+='</section>'
out+='<h2>What was measured</h2><p>216 sites, one varying arithmetic helper. Ten starts and digit edits per engine. The type median pools 40 actions including undo and redo. All five methods passed the Fresh audit for diagnostics, elaboration and six sampled context names. These are replayed statics calls. The two inner engines also passed a comparison of source, elaboration, context and type for the edited helper’s expression entries, excluding its hollow root. The editor and rendering are outside the clock.</p><p>The prototype assumes a fixed midpoint edit. The digit path follows the input prefix and copies result paths. Type changes still traverse the enclosing body. Both scan the outer items. It is experimental and unsuitable for arbitrary edits.</p>'
Path('bindings.html').write_text(out)
