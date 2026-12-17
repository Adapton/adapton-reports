"""Linear cumulative cost from measured first demands and median warm edits."""
import json
from statistics import median

def leaf_label(mean):
 if mean <= 0 or mean & (mean - 1):
  raise ValueError("Mean leaf size must be a power of two")
 return f'B{mean.bit_length()-1}'

def costs(rows):
 first=median(v['initialfresh'] for v in rows.values())
 fresh=median(v['editfresh'] for v in rows.values())
 return {'Fresh':[first/1000,fresh/1000],**{k:[v['first']/1000,v['full']/1000,v['build']/1000,v['output']/1000] for k,v in rows.items()}}

def depth_data(grids):
 data={}
 for l,lang in [('ml','OCaml'),('rs','Rust')]:
  for shape in ['large','shadow','scope']:
   points=[(int(m.split('@')[1]),k,g) for (s,n,m,k),g in grids[l].items() if s==shape]
   data[f'{lang} · {shape} · 4,096 · depth sweep']=costs(
       {f'K{k} D{h}':g for h,k,g in sorted(points)})
 return data

def cumulative(panels,grids):
 data={}
 for shape in ['large','small']:
  for n in [4096,1024,256,64]:
   data[f'OCaml · {shape} · {n:,}']=costs({f'{name} {leaf_label(b)}':d[shape,n,m,k] for b,d in panels.items() for m,k,name in [('cache',6,'K6'),('cache',4,'K4'),('cache',2,'K2'),('cache',0,'K0'),('fine',0,'Fine')]})
 data.update(depth_data(grids))
 return explorer(data)

def preview(data):
 # Static first group for the series index and readers without JavaScript.
 workload,rows=next(iter(data.items()))
 fixed=list(rows)[1].split()[0]
 group={k:v for k,v in rows.items() if k=='Fresh' or k.split()[0]==fixed}
 scale=260/max(b+50*a for b,a,*_ in group.values())
 colors=['#d65363','#008877','#3288d6','#c27c18','#b65eb3','#8796a6','#79ac36']
 result=f'<title>{workload} · {fixed} · cumulative time</title><path d="M45 45V350H725" stroke="currentColor" fill="none"/>'
 for color,(name,(b,a,*_)) in zip(colors,group.items()):
  result+=f'<line x1="45" x2="725" y1="{350-scale*b:.2f}" y2="{350-scale*(b+50*a):.2f}" stroke="{color}" stroke-width="6"/>'
 return result+'<text x="45" y="388">0</text><text x="620" y="388">50 edits</text>'

def explorer(data,intro=None,guide=None):
 default_intro="""<h2 id="cumulative">Crossover explorer · When does reuse pay off?</h2>
<p><b>Y = AX + B.</b> At zero edits the user has already waited B milliseconds for the first result, including DCG setup when present. Every edit adds A milliseconds for repair and output, or for one fresh check. The lower line has delivered all answers in less total time. A dot marks equality with fresh checking in a group view, or equality between the two selected methods in a pair view. The table gives the first whole edit with a strict saving.</p>
<p>Start with K6 and compare leaf sizes. Switch to a fixed leaf size to compare AST levels. <b>K and B are base-2 exponents.</b> K6 targets 2⁶ = 64 definitions per AST chunk on average. Actual chunk sizes depend on the symbol levels. B5 means 2⁵ = 32 bindings per trie leaf on average. The four leaf settings B1, B3, B5 and B6 correspond to 2, 8, 32 and 64 bindings. In the cost equation, B is the initial time in milliseconds. Each panel uses its own measured first fresh check, pooled over configurations, so the intercept can differ slightly from the steady-state fresh cost assumed in <a href="#measure">Appendix A</a>. Straight lines project constant median edit costs beyond the 30 observed edits. They exclude user think time.</p>
<p><b>Read the default plot.</b> For 4,096 large definitions in OCaml, fresh checking costs 5.36 + 3.49X ms. At K6, B6 starts lower than B5 (15.34 versus 18.96 ms), but adds more per edit (2.53 versus 2.14 ms). Both first beat fresh checking at edit 11. By edit 50 B5 saves about 16 ms over B6. The table shows more precision. Crossover calculations use the underlying measurements.</p>"""
 languages='<label>Language <select id="language"></select></label>' if intro else ''
 default_guide="""<p id="depth-guide"><b>Depth sweep.</b> Keep the same 4,096 definitions and edits. For each AST level K, try six trie depths D (0, 3, 5, 7, 9 and 11). Each additional bit of a name’s hash doubles the number of possible leaves. D0 puts every name in one leaf. D7 gives 128 possible leaves. With 4,096 distinct names that averages 32 per leaf, but eight recurring names can occupy at most eight leaves. In the B series, we choose D to keep the mean leaf size fixed as the program grows.</p>"""
 return (intro or default_intro)+"""
<style>
#cost-panel select{max-width:100%}
#cost-panel .controls{display:flex;align-items:center;gap:8px 15px;flex-wrap:wrap;font-size:.91em}
#cost-panel label{min-width:0}
#cost-panel .winners{display:inline-flex;align-items:center;gap:5px;cursor:pointer;white-space:nowrap}
#cost-panel #winners-only{width:1.1em;height:1.1em;margin:0}
#cost-panel .cross-list{max-height:360px;border-block:1px solid var(--line);margin-top:10px}
#cost-panel .cross-list th{position:sticky;top:0;background:var(--paper);z-index:1}
#cross-rows tr{cursor:pointer}
#cross-rows .jump{white-space:nowrap}
#cross-rows button:focus-visible{outline:2px solid var(--teal);outline-offset:2px}
#cross-rows td:last-child{text-align:center}
#cost-panel .cross-list th:last-child{text-align:center}
#cost-panel .cross-list :is(td,th){padding:7px 6px}
#cost-panel .cross-list :is(td,th):first-child{white-space:normal;min-width:150px}
#cost-panel .cross-list th{white-space:normal}
#cost-panel .cross-list td:nth-child(3){font-weight:600}
#cross-rows tr:is(:hover,:focus-within,.chosen){background:color-mix(in srgb,var(--teal) 12%,transparent)}
#cross-rows tr.chosen{box-shadow:inset 4px 0 var(--teal)}
#cross-rows button{background:transparent;border:0;color:var(--link);padding:0;text-align:left;text-decoration:underline;text-underline-offset:3px}
#cost-panel .cross-list td:nth-child(2),#cost-panel .cross-list th:nth-child(2){text-align:left}
#cross-note{color:var(--teal);font-weight:600;margin:.5em 0}
#cost-view{position:relative}
#cost-tip{position:absolute;z-index:2;pointer-events:none;width:min(305px,100%);padding:12px 14px;border:1px solid var(--line);border-radius:9px;background:var(--paper);color:var(--ink);box-shadow:0 5px 22px #0002;font-size:14px;line-height:1.4;font-variant-numeric:tabular-nums}
#cost-tip div{display:flex;justify-content:space-between;gap:8px}
#cost-tip .initial{border-left:4px solid;padding-left:7px;font-weight:700;margin:5px 0}
#cost-tip small{display:block;margin-top:6px}
#cost-chart .start-key{cursor:help}
#cost-chart .start-key:focus-visible{outline:2px solid var(--teal)}
#cost-chart .start-key.active text{font-weight:bold;fill:var(--ink)}
#cost-chart :is(.zero,.tie){cursor:help}
#cost-chart .tie:is(:hover,:focus-visible) circle:last-child{stroke:var(--ink);stroke-width:2.2}
@media print{#cost-tip,#cost-hint{display:none}}
#cost-panel summary{margin-top:12px}
@media(max-width:650px){
 #cost-panel{padding:10px}
 #cost-panel .cross-list td:first-child,#cost-panel .cross-list td:nth-child(2){white-space:normal;min-width:115px}
 #cost-panel .cross-list :is(td,th){font-size:13px;padding:6px}
 #cost-panel .cross-list th{white-space:normal}
 #cost-chart text{font-size:19px}
 #cost-chart.group{min-width:570px}
 #cost-chart.group text{font-size:14px}
}
@media print{#cost-panel .cross-list{max-height:none;overflow:hidden}#cross-rows tr:nth-child(n+11){display:none}}
</style>
<div class="trace" id="cost-panel">
<div class="controls">
LANGUAGES<label>Workload <select id="work" aria-describedby="depth-guide"></select></label>
<label>Hold fixed <select id="fixed"></select></label>
<label>Edits shown <select id="horizon"></select></label>
<button type="button" id="group-view" hidden>Show group</button>
</div>
GUIDE
<div id="cross-note" aria-live="polite"></div>
<small id="cost-hint">Hover or tap a starting point at edit 0 for the first-run cost. Use the legend to isolate overlapping starts. Hover, tap or focus a crossover dot for the first whole edit that saves time.</small>
<div id="cost-view"><div id="cost-tip" role="tooltip" hidden></div>
<div style="overflow:auto"><svg id="cost-chart" role="group" aria-label="Cumulative milliseconds by edits"  viewBox="0 0 760 416">PREVIEW</svg></div></div>
<h3>Find a crossover</h3>
<p>Select a row to plot the two methods. An arrow points from the earlier winner to the later winner. Initial costs are the two line heights at zero edits, in the same order as the methods. OUTPUTNOTE“First saving” gives the first whole edit at which the second method costs less. A † marks a crossing beyond the measured edit sequence.</p>
<p><b>🏆 Earliest crossover.</b> For the same workload and starting method, the earliest tie wins. Exact ties share the trophy. Select a method in “Beaten by” to jump to its row and plot it. A dash means no setting crossed Fresh.</p>
<div class="controls">
<label>Compare <select id="cross-mode"><option value="fresh">Against fresh</option><option value="pairs">Between incremental settings</option><option value="all">All crossings</option><option value="none">No crossing with fresh</option></select></label>
<label>Filter <select id="cross-filter"><option value="">All workloads</option></select></label>
<label>Order <select id="cross-order"><option value="edit">Earliest first</option><option value="work">Workload</option><option value="late">Latest first</option></select></label>
<label class="winners"><input type="checkbox" id="winners-only">🏆 Winners only <span id="winner-count"></span></label>
<small id="cross-count" aria-live="polite"></small>
</div>
<div class="scroll cross-list"><table aria-label="Crossover comparisons"><thead><tr><th>Workload</th><th>Methods</th><th>Initial ms · 0 edits</th><th>Edits at tie</th><th>ms at tie</th><th>First saving</th><th>Beaten by</th></tr></thead><tbody id="cross-rows"></tbody></table></div>
<details open><summary>Costs for the plotted methods</summary>
<div class="scroll"><table><thead><tr><th>Method</th><th>Initial ms · 0 edits</th><th>A · ms/edit</th><th>First saving</th><th id="last-cost"></th></tr></thead><tbody id="cost-rows"></tbody></table></div></details></div>
<script>
(()=>{
const data=DATA, by=id=>document.getElementById(id), work=by('work'), fixed=by('fixed'), horizon=by('horizon')
const colors=['#d65363','#008877','#3288d6','#c27c18','#b65eb3','#8796a6','#79ac36']
const options=(s,a)=>s.replaceChildren(...a.map(k=>new Option(k,k)))
const workloads=Object.keys(data), spans=[10,50,100,500,2000,10000]
const mode=by('cross-mode'),filter=by('cross-filter'),order=by('cross-order'),list=by('cross-rows')
const fmt=x=>x.toLocaleString('en-US',{maximumSignificantDigits:6})
const costAt=(w,k,x)=>data[w][k][0]+x*data[w][k][1]
const language=by('language'),lang=w=>w.split(' · ')[0]
const legacy=w=>w.endsWith('graph only')
const measured=w=>legacy(w)?9:30
const comparisons=[]
let selected=null, returnGroup, returnSpan
// Each workload has its own fresh baseline. Compare each unordered pair once.
for(const w of workloads){

 const keys=Object.keys(data[w])
 for(let i=0;i<keys.length;i++)for(let j=i+1;j<keys.length;j++){
  let left=keys[i],right=keys[j]
  const [b,a]=data[w][left],[B,A]=data[w][right]
  const x=a===A?NaN:(B-b)/(a-A)
  const valid=Number.isFinite(x)&&x>=0
  if(!valid && i!==0)continue
  if(valid && a<A)[left,right]=[right,left]
  const kind=!valid?'none':i===0?'fresh':'pairs'
  comparisons.push({id:comparisons.length,w,left,right,kind,x:valid?x:null})
 }
}
// Rank unrounded crossing times against a common baseline, independent of display order.
const best=new Map()
const contest=r=>JSON.stringify([r.w,r.left])
for(const r of comparisons){
 if(r.x===null)continue
 const key=contest(r)
 if(!best.has(key)||r.x<best.get(key).x)best.set(key,r)
}
const winnersOnly=by('winners-only')
const isWinner=r=>r.x!==null&&r.x===best.get(contest(r)).x
function beatenBy(r){
 const first=best.get(contest(r))
 if(!first)return '<span title="No crossover with Fresh">—</span>'
 if(isWinner(r))return '<span role="img" aria-label="Earliest crossover" title="Earliest crossover">🏆</span>'
 const direction=r.x===null?'↗':order.value==='late'?'↓':'↑'
 const hint=`Plot ${first.left} → ${first.right} at ${fmt(first.x)} edits · ${r.w}`
 return `<button type="button" class="jump" data-winner="${first.id}" title="${hint}" aria-label="${hint}">${direction} ${first.right}</button>`
}
function browse(){
 const eligible=comparisons.filter(r=>(!language||lang(r.w)===language.value)&&(!filter.value||r.w===filter.value)&&
   (mode.value==='all'?r.x!==null:r.kind===mode.value))
 const winners=eligible.filter(isWinner)
 by('winner-count').textContent='('+winners.length.toLocaleString('en-US')+')'
 const matches=winnersOnly.checked?winners:eligible
 matches.sort((a,b)=>(order.value==='work'&&a.w.localeCompare(b.w))||
   (order.value==='late'?b.x-a.x:a.x-b.x)||a.id-b.id)
 by('cross-count').textContent=matches.length.toLocaleString('en-US')+(matches.length===1?' row':' rows')
 list.innerHTML=matches.length===0?'<tr><td colspan="7">No matches. Try a different filter or comparison.</td></tr>':matches.map(r=>{
  const {w,left,right,x}=r
  const separator=x===null?' vs ':' → '
  const label=left+separator+right
  const initial=[left,right].map(k=>data[w][k][0].toFixed(3)).join(separator)
  const win=x===null?(data[w][right][0]<data[w][left][0]?'0':'Never'):Math.floor(x)+1
  return `<tr data-id="${r.id}" class="${selected===r?'chosen':''}"><td><button type="button" aria-label="Plot ${w}, ${label}">${w}</button></td><td>${label}</td><td>${initial}</td><td>${x===null?'—':fmt(x)+(x>measured(w)?' †':'')}</td><td>${x===null?'—':fmt(costAt(w,left,x))}</td><td>${win}</td><td>${beatenBy(r)}</td></tr>`
 }).join('')
 list.parentElement.parentElement.scrollTop=0
}
function groups(preferred){
 const keys=Object.keys(data[work.value]).slice(1)
 const groups=legacy(work.value)?['All K']:[...new Set(keys.flatMap(k=>k.split(' ')))]
 options(fixed,groups)
 if(groups.includes(preferred))fixed.value=preferred
}
function selectedGroup(other,r){
 const preferred=fixed.value==='pair'?returnGroup:fixed.value
 const tokens=other.split(' ')
 if(tokens.includes(preferred))return preferred
 return tokens.find(t=>r.right.split(' ').includes(t))||tokens[0]
}
function choose(r,jump=false){
 selected=r
 work.value=r.w
 const other=r.left==='Fresh'?r.right:r.left
 const group=selectedGroup(other,r)
 groups(group)
 returnGroup=group
 if(!returnSpan)returnSpan=horizon.value
 fixed.add(new Option('Selected pair','pair'))
 fixed.value='pair'
 const span=r.x===null?50:r.x<1?Math.max(0.005,Math.ceil(r.x*1600)/1000):5*Math.ceil(r.x*1.6/5)
 options(horizon,[...new Set([...spans,span])].sort((a,b)=>a-b))
 horizon.value=span
 list.querySelector('.chosen')?.classList.remove('chosen')
 const target=list.querySelector(`tr[data-id="${r.id}"]`)
 target.classList.add('chosen')
 if(jump){
  const box=list.closest('.cross-list')
  const header=list.parentElement.tHead.offsetHeight
  box.scrollTop+=target.getBoundingClientRect().top-box.getBoundingClientRect().top-(box.clientHeight+header-target.offsetHeight)/2
  box.scrollLeft=0
  target.querySelector('button').focus({preventScroll:true})
 }
 plot()
 by('cost-panel').scrollIntoView({block:'start'})
}
list.onclick=e=>{
 const jump=e.target.closest('[data-winner]')
 if(jump){
  const winner=comparisons[jump.dataset.winner]
  if(mode.value==='none'){
   mode.value='fresh'
   browse()
  }
  choose(winner,true)
  return
 }
 const row=e.target.closest('tr[data-id]')
 if(row)choose(comparisons[row.dataset.id])
}
winnersOnly.onchange=mode.onchange=filter.onchange=order.onchange=browse
function reset(){
 const group=fixed.value==='pair'?returnGroup:fixed.value
 if(selected)horizon.value=returnSpan
 returnSpan=null
 selected=null
 list.querySelector('.chosen')?.classList.remove('chosen')
 groups(group)
 const span=+horizon.value
 options(horizon,spans)
 horizon.value=spans.includes(span)?span:50
 plot()
}
function switchLanguage(){
 const subset=workloads.filter(w=>!language||lang(w)===language.value)
 options(work,subset)
 options(filter,['',...subset])
 filter.options[0].text='All workloads'
 if(language){
  const preferred=subset.find(w=>w.includes('large')&&!legacy(w))||subset.find(w=>w.includes('large'))
  work.value=preferred||subset[0]
  fixed.value=''
  returnGroup=null
  mode.value='fresh'
 }
 reset()
 if(language&&!comparisons.some(r=>lang(r.w)===language.value&&r.kind==='fresh'))mode.value='none'
 browse()
}

const chart=by('cost-chart'), tip=by('cost-tip'), view=by('cost-view')
function hideInitial(){
 tip.hidden=true
 chart.querySelectorAll('.active').forEach(el=>el.classList.remove('active'))
}
function initialInfo(starts,fresh){
 const keys=chart.querySelectorAll('.start-key')
 function show(point,nearby){
  hideInitial()
  keys[point.i].classList.add('active')
  const delta=point.B-fresh
  const value=x=>x.toFixed(3)+' ms'
  const row=p=>`<div class="initial" style="border-color:${p.c}"><span>${p.k}</span><span>${value(p.B)}</span></div>`
  tip.innerHTML='<small>First result · 0 edits</small>'+row(point)+
   (point.k==='Fresh'?'<div>From scratch, without DCG setup</div>':
    legacy(work.value)?`<div>Graph build · excludes output retrieval</div><small>${value(Math.abs(delta))} ${delta<0?'less':'more'} than fresh</small>`:
    `<div>Build and check <span>${value(point.build)}</span></div>
     <div>Retrieve output <span>${value(point.output)}</span></div>
     <small>${value(Math.abs(delta))} ${delta<0?'less':'more'} than fresh</small>
     <small>Separate medians may not sum to the total.</small>`)+
   (nearby.length?'<small>Nearby starts · select a legend label for details</small>'+nearby.map(row).join(''):'')
  tip.hidden=false
  const box=view.getBoundingClientRect(),scale=chart.getBoundingClientRect().width/760
  const start=chart.getBoundingClientRect().left-box.left+78*scale
  tip.style.left=Math.max(0,Math.min(start+16,box.width-tip.offsetWidth))+'px'
  tip.style.top=Math.max(0,Math.min(point.y*scale-tip.offsetHeight/2,box.height-tip.offsetHeight))+'px'
 }
 keys.forEach((el,i)=>{
  const point=starts[i]
  el.setAttribute('aria-label',point.k+', first result at zero edits, '+point.B.toFixed(3)+' milliseconds')
  el.setAttribute('aria-describedby','cost-tip')
  el.onpointerenter=el.onfocus=el.onclick=()=>show(point,[])
  el.onpointerleave=el.onblur=hideInitial
  el.onkeydown=e=>{
   if(e.key==='Enter'||e.key===' '){e.preventDefault();show(point,[])}
  }
 })
 const axis=chart.querySelector('.zero')
 axis.onpointermove=axis.onclick=e=>{
  const y=new DOMPoint(e.clientX,e.clientY).matrixTransform(chart.getScreenCTM().inverse()).y
  const close=starts.filter(p=>Math.abs(p.y-y)<=13).sort((a,b)=>Math.abs(a.y-y)-Math.abs(b.y-y))
  if(close.length)show(close[0],close.slice(1))
  else hideInitial()
 }
 axis.onpointerleave=hideInitial
}
document.addEventListener('pointerdown',e=>{if(!e.target.closest('#cost-chart .zero,#cost-chart .start-key'))hideInitial()})
document.addEventListener('keydown',e=>{if(e.key==='Escape')hideInitial()})
chart.parentElement.onscroll=hideInitial
window.addEventListener('resize',hideInitial)

function tieInfo(points){
 chart.querySelectorAll('.tie').forEach((el,i)=>{
  const {x,early,late}=points[i],whole=Math.floor(x)+1
  const ms=t=>fmt(t)+' ms'
  const total=ms(early.B+x*early.A)
  const saved=ms((whole-x)*(early.A-late.A))
  const heading='Tie at '+fmt(x)+' edits · '+total
  const description=late.k+' saves '+saved+' at edit '+whole
  const row=p=>`<div class="initial" style="border-color:${p.c}">${p.k}</div>
    <div>Initial cost <span>${ms(p.B)}</span></div><div>Per edit <span>${ms(p.A)}</span></div>`
  function show(){
   hideInitial()
   tip.innerHTML=`<b>${heading}</b>${row(early)}${row(late)}
    <small>${early.k} starts ${ms(early.B===late.B?0:late.B-early.B)} ahead. ${late.k} saves ${ms(early.A-late.A)} per edit.</small>
    <small><b>First strict saving</b> · ${description}.</small>
    <small>Linear estimate${x>measured(work.value)?' · beyond '+measured(work.value)+' measured edits':''}</small>`
   tip.hidden=false
   const box=view.getBoundingClientRect(),dot=el.getBoundingClientRect()
   const left=dot.left-box.left+dot.width/2,top=dot.top-box.top+dot.height/2
   const side=left+tip.offsetWidth+16<=box.width?left+16:left-tip.offsetWidth-16
   tip.style.left=Math.max(0,Math.min(side,box.width-tip.offsetWidth))+'px'
   tip.style.top=Math.max(0,Math.min(top-tip.offsetHeight/2,box.height-tip.offsetHeight))+'px'
  }
  el.setAttribute('aria-label',early.k+' and '+late.k+'. '+heading+'. '+description)
  el.setAttribute('aria-describedby','cost-tip')
  el.onpointerenter=el.onfocus=el.onclick=show
  el.onpointerleave=el.onblur=hideInitial
  el.onkeydown=e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();show()}}
 })
}

function plot(){
 hideInitial()
 const starts=[],points=[]
 const rows=data[work.value],span=+horizon.value
 if(language)by('depth-guide').textContent=legacy(work.value)?
  'Graph only · 9 edits. Vary K with the original checker. Incremental costs exclude output retrieval.':
  'First result and every repair include output retrieval · 30 edits. Hold K fixed to vary trie depth D, or hold D fixed to vary chunk level K.'
 by('group-view').hidden=!selected
 by('cross-note').textContent=!selected?'':selected.x===null?'No crossing with fresh checking':
  `Equal at ${fmt(selected.x)} edits · ${fmt(costAt(selected.w,selected.left,selected.x))} ms${selected.x>measured(work.value)?' · projected beyond '+measured(work.value)+' edits':''}${selected.x>span?' · outside the displayed range':''}`
 const keys=selected?[selected.left,selected.right]:['Fresh',...Object.keys(rows).filter(k=>k!=='Fresh'&&(legacy(work.value)||k.split(' ').includes(fixed.value)))]
 const total=(k,x)=>costAt(work.value,k,x)
 const ymax=Math.max(...keys.map(k=>total(k,span)))*1.06
 const X=x=>78+650*x/span,Y=y=>352-272*y/ymax
 const text=(x,y,s,a='middle')=>`<text x="${x}" y="${y}" text-anchor="${a}">${s}</text>`
 const line=(x,y,u,v,c,w)=>`<line x1="${x}" y1="${y}" x2="${u}" y2="${v}" stroke="${c}" stroke-width="${w}"/>`
 let svg=text(78,60,'Cumulative time (ms)','start')+text(403,405,'Edits so far'),html=''
 for(let i=0;i<=5;i++){
  const v=ymax*i/5,y=Y(v)
  svg+=line(78,y,728,y,'#8996a670',1)+text(68,y+5,Number(v.toPrecision(3)),'end')+text(X(i*span/5),374,Number((i*span/5).toPrecision(4)))
 }
 const [b,a]=rows[keys[0]]
 keys.forEach((k,i)=>{
  const [B,A]=rows[k],c=k==='Fresh'?colors[0]:selected?colors[i+1]:colors[i],x=20+i*(selected?280:105)
  starts.push({i,k,c,B,A,y:Y(B),build:rows[k][2],output:rows[k][3]})
  svg+=`<g class="start-key" role="button" tabindex="0"><rect x="${x-4}" y="4" width="103" height="34" fill="transparent"/>`+
   line(x,21,x+18,21,c,3)+text(x+23,26,k,'start')+'</g>'
  svg+=line(X(0),Y(B),X(span),Y(total(k,span)),c,2.6)
  const cross=selected?selected.x:(B-b)/(a-A)
  if(i && cross>=0 && cross<=span && Number.isFinite(cross)){
   const [early,late]=a>A?[starts[0],starts[i]]:[starts[i],starts[0]]
   points.push({x:cross,early,late,y:total(k,cross),c})
  }
  const win=!i?'—':B<b?'0':A<a?Math.floor(cross)+1:'Never'
  html+=`<tr><td style="border-left:4px solid ${c}">${k}</td><td>${B.toFixed(3)}</td><td>${A.toFixed(4)}</td><td>${win}</td><td>${total(k,span).toFixed(2)}</td></tr>`
 })
 by('cost-chart').classList.toggle('group',!selected)
 for(const p of starts)svg+=`<circle cx="78" cy="${p.y}" r="4.3" fill="${p.c}" stroke="var(--paper)" stroke-width="1.3"/>`
 chart.innerHTML=svg+'<rect class="zero" x="65" width="26" y="65" height="301" fill="transparent"/>'
 chart.insertAdjacentHTML('beforeend',points.map(p=>`<g class="tie" tabindex="0" role="button" transform="translate(${X(p.x)} ${Y(p.y)})"><circle r="9" fill="transparent"/><circle r="4.5" fill="${p.c}" stroke="white"/></g>`).join(''))
 initialInfo(starts,rows.Fresh[0])
 tieInfo(points)
 by('cost-rows').innerHTML=html
 by('last-cost').textContent='ms at '+span+' edits'
}
work.onchange=reset
fixed.onchange=reset
horizon.onchange=plot
by('group-view').onclick=reset
if(language){
 options(language,[...new Set(workloads.map(lang))])
 language.onchange=switchLanguage
 document.addEventListener('click',e=>{
   const link=e.target.closest('a[data-work]')
   if(!link||e.ctrlKey||e.metaKey||e.shiftKey||e.altKey)return
   const w=link.dataset.work
   language.value=lang(w)
   switchLanguage()
   work.value=filter.value=w
   groups(link.dataset.level)
   if(!comparisons.some(r=>r.w===w&&r.kind==='fresh'))mode.value='none'
   reset()
   browse()
   e.preventDefault()
   fixed.focus({preventScroll:true})
   by('cost-panel').scrollIntoView({block:'start'})
 })
}
switchLanguage()
})()
</script>""".replace('LANGUAGES',languages).replace('GUIDE',guide or default_guide).replace('OUTPUTNOTE','' if intro else 'They include the first output. ').replace('PREVIEW',preview(data)).replace('DATA',json.dumps(data))
