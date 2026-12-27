"""Regenerate the standalone report from checked aggregates. Requires pandoc."""
import json,subprocess,re
from pathlib import Path
from html import escape
def data(f):return json.loads(Path(f+'.json').read_text())
def pct(a,b):return f'{100*(a/b-1):+.1f}%'
def table(headers,rows):
 return '\n'.join(['| '+' | '.join(headers)+' |','|:---'+('|---:'*(len(headers)-1))+'|']+['| '+' | '.join(str(x) for x in row)+' |' for row in rows])
names={'dev':'dev','adaptive':'Adaptive','225':'Adapton 225','dev-adaptive':'dev + timer','DefStatics':'DefStatics','monolithic':'Branch whole'}
def session(d):
 return table(['Policy','Spaced ms','History ms','Forward s','Mixed s','CPU s','Heap MiB'],[[names[k],*[round(r[i],1) for i in 'edit history ft wall cpu heap'.split()]] for k,r in d.items()])
def burst(d):
 return table(['Policy','Whole ms','Last ms','p95 ms','CPU s','Early','Repeats','Calls'],[[names[k],*[round(r[i],1) for i in 'whole last p95 bcpu early extra checks'.split()]] for k,r in d.items()])
def speeds(x):
 return table(['Pause ms','Policy','Actual gap ms','Frame ms','Whole ms','Last ms','CPU s','Early'],[[g,names[k],*[round(d[i],1) for i in 'gap frame whole last bcpu early'.split()]] for g,v in x['speeds'].items() for k,d in v.items()])
def graph(x,metric,label,base='dev',alt='adaptive'):
 series=[(g,(d[alt][metric]/d[base][metric]-1)*100) for g,d in x['speeds'].items()]
 extent=max(10,max(abs(v) for g,v in series))
 out=[f'<svg viewBox="0 0 480 226" role="img" aria-label="{escape(label)}"><text x="12" y="23" font-weight="bold">{escape(label)}</text><path d="M245 40V194" stroke="currentColor"/><text x="244" y="216" text-anchor="middle">0%</text>']
 for i,(g,v) in enumerate(series):
  w=145*abs(v)/extent
  y=48+38*i
  out.append(f'<text x="12" y="{y+15}">{g} ms</text><rect x="{245-w if v<0 else 245}" y="{y}" width="{w}" height="20" rx="3" fill="{"#18836d" if v<0 else "#c46238"}"/><text x="{238-w if v<0 else 252+w}" text-anchor="{"end" if v<0 else "start"}" y="{y+15}">{v:+.1f}%</text>')
 return ''.join(out)+'</svg>'
def pair(x):
 return '<div class="charts">'+graph(x,'bt','Total burst time vs dev')+graph(x,'bcpu','Burst CPU vs dev')+'</div>'
x=data('stress')
a=x['all']['adaptive']
d=x['all']['dev']
stress=f"""### What changes on bigger programs?

**History remains faster, but adaptive scheduling can cost more CPU.** We repeated the same end-of-program edit on the ADT, polymorphism and color configuration sources. The first two end in holes. The last gets a sequence and a hole. The driver types `response`, then erases it and types `true`. Canonical printed lengths are {x['sizes']['adts']:,}, {x['sizes']['poly']:,} and {x['sizes']['colors']:,} characters. Pasting can normalize source. We verified the same printed program across policies, not equivalence to loading each file in its native UI.

Four requested pauses, three rotated trials and three programs give 36 sessions, 648 checkpoints and 72 bursts per arm. Spaced and history columns are medians. History includes undo and redo. Forward and mixed columns sum active intervals. Heap is median final main-isolate JS heap after two explicit collections. It excludes workers, native allocations and backing stores.

{session(x['all'])}

Against dev, the combined policy changed forward time by {pct(a['ft'],d['ft'])}, mixed time by {pct(a['wall'],d['wall'])} and mixed CPU by {pct(a['cpu'],d['cpu'])}. It beat dev on mixed time in {a['wins']} of 36 paired sessions. Medians over different programs can obscure large individual differences.

{burst(x['all'])}

Whole and last are medians. The p95 is the nearest-rank last-key latency. Calls count all instrumented Statics.mk calls, including auxiliary work. The adaptive burst CPU change was {pct(a['bcpu'],d['bcpu'])}. At 140 ms the extra work is especially visible. The polymorphism program alone rose from 11.36 to 24.86 CPU seconds. At 260 ms, some intermediate feedback is likely desirable.

{pair(x)}

*Each bar is adaptive relative to dev at the requested pause. Left of zero means less time. Each plot uses its own scale.*

{speeds(x)}

Each row covers 18 bursts. The driver pauses after the browser accepts a key. Actual gap is median keydown spacing. Frame is median time to the edit’s double animation callback. A blocked main thread can stretch both. No Chrome processes exited during these bursts. One exited during another action, so mixed CPU can undercount.

The color example recorded **zero memo requests**. It tests scheduling and fallback behavior and supplies no evidence of definition reuse. The ADT example recorded reuse. Per-program calls and counts are available in [stress.json](stress.json)."""
def gapplot(key,title,scale):
 rows=data('spines')['examples']
 base=rows['DefStatics'][key]
 svg=[f'<svg viewBox="0 0 440 190" role="img" aria-label="{title}"><text x="16" y="27" font-weight="bold">{title}</text>']
 for i,(arm,label) in enumerate([('Adapton','Binding memos'),('Prefix','Prefix'),('Standing','Standing')]):
  x=100*(rows[arm][key]/base-1)
  y=50+i*37
  w=207*x/scale
  svg.append(f'<text x="16" y="{y+15}">{label}</text><rect x="145" y="{y}" width="{w:.2f}" height="19" rx="3" fill="#238574"/><text x="{153+w:.2f}" y="{y+15}">+{x:.1f}%</text>')
 svg.append(f'<path d="M145 43V155H352" fill="none" stroke="currentColor"/><text x="145" y="177" text-anchor="middle">0%</text><text x="352" y="177" text-anchor="middle">{scale}%</text></svg>')
 return ''.join(svg)
pair37='<div class="charts">'+gapplot('forward_stats_ms','Forward statics vs DefStatics',35)+gapplot('mixed_s','Mixed session vs DefStatics',3)+'</div>'

doc=Path('draft.md').read_text().replace('@@STRESS@@',stress)
for tag in ['scope','misses','world','prefix','mod','standing','repro']:
 doc=doc.replace('@@'+tag.upper()+'@@',Path(tag+'.md').read_text() if Path(tag+'.md').exists() else '')
from results import expand
doc=expand(doc,table)
doc=doc.replace('@@GAPS@@',pair37+'\n\n*Each bar shows the percentage above DefStatics on the three repository programs. The two plots have different scales.*')
Path('README.md').write_text(re.sub(r'<div class="charts">.*?</div>\n\n\*Each bar.*?\*','',doc).replace(' {#modular}','').replace(' {#standing}','').replace(' {#decision}','').replace(' {#reproduction}','').replace('(#modular)','(#modular-editors-and-defstatics)').replace('(#standing)','(#does-standing-demand-help)').replace('(#decision)','(#discussion-and-recommendation)').replace('(#reproduction)','(#reproduction-and-implementation-notes)').replace('](../036/)','](https://adapton.github.io/adapton-reports/036/)'))
html=subprocess.check_output(['pandoc','-f','markdown+raw_html-simple_tables','-t','html5','--wrap=none'],input=doc,text=True)
html=re.sub('<colgroup>.*?</colgroup>','',html,flags=re.S).replace('<table>','<div class="scroll"><table>').replace('</table>','</table></div>')
Path('index.html').write_text(Path('header.html').read_text()+html+'</main></body></html>\n')
