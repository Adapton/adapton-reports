(()=>{
const data=DATASET
const el=id=>document.getElementById(id)
const language=el('language'),work=el('work'),demand=el('demand'),horizon=el('horizon')
const mode=el('cross-mode'),filter=el('cross-filter'),order=el('cross-order'),only=el('winners-only')
const table=el('cross-rows'),chart=el('cost-chart'),tip=el('cost-tip'),view=el('cost-view')
const palette=['#d65363','#008877','#3288d6','#c27c18','#b65eb3','#789741','#816dd6','#168eaf']
const fmt=n=>n.toLocaleString('en-US',{maximumSignificantDigits:5})
const ms=n=>fmt(n)+' ms'
const options=(e,items)=>e.replaceChildren(...items.map(s=>new Option(s,s)))
let panels,comparisons,selected
const panel=()=>panels.find(p=>p.label===work.value)
function cost(p,key,t){
 const i=p.x.findIndex(x=>x>=t),y=p.y[key]
 if(i===0)return y[0]
 return y[i-1]+(y[i]-y[i-1])*(t-p.x[i-1])/(p.x[i]-p.x[i-1])
}
// Retain reversals. At a tie checkpoint, compare the nearest nonzero differences.
function crossings(p,a,b){
 const found=[]
 let last=null
 p.x.forEach((x,i)=>{
  const diff=p.y[a][i]-p.y[b][i]
  if(diff===0)return
  if(last && Math.sign(last.diff)!==Math.sign(diff)){
   const t=last.i+1<i?p.x[last.i+1]:last.x+(x-last.x)*last.diff/(last.diff-diff)
   const [left,right]=diff>0?[a,b]:[b,a]
   found.push({p,left,right,t,from:last.x,to:x})
  }
  last={i,x,diff}
 })
 return found
}
const experiment=el('experiment')
const study=p=>p.experiment||'Preserve DCG history'
function build(){
 const studies=[...new Set(data[language.value].map(study))]
 options(experiment,studies)
 el('experiment-label').hidden=studies.length===1
 choose()
}
function choose(){
 panels=data[language.value].filter(p=>study(p)===experiment.value)
 const trace=panels[0].kind==='trace'
 mode.options[0].disabled=trace
 mode.options[3].text=trace?'No crossing':'No crossing with fresh'
 only.checked=false
 options(work,panels.map(p=>p.label))
 options(filter,['All settings',...panels.map(p=>p.label)])
 comparisons=[]
 const best=new Map()
 panels.forEach((p,index)=>{
  p.index=index
  const keys=Object.keys(p.y)
  keys.forEach((a,i)=>keys.slice(i+1).forEach(b=>{
   const found=crossings(p,a,b)
   if(!found.length && !i)found.push({p,left:a,right:b,t:null})
   for(const r of found){
    r.id=comparisons.length
    r.kind=r.t===null?'none':(i||trace)?'pairs':'fresh'
    comparisons.push(r)
    const key=index+'|'+r.kind+'|'+r.left
    if(r.t!==null&&(!best.has(key)||best.get(key).t>r.t))best.set(key,r)
   }
  }))
 })
 for(const r of comparisons)r.best=best.get(r.p.index+'|'+r.kind+'|'+r.left)
 const primary=trace?'pairs':'fresh'
 mode.value=comparisons.some(r=>r.kind===primary)?primary:'none'
 configure()
 browse()
}
function configure(){
 const p=panel()
 demand.parentElement.hidden=p.kind==='trace'
 options(demand,p.kind==='trace'?['Before vs After']:['All three','Before','After','Before vs After'])
 options(horizon,p.kind==='model'?[2,4,8]:p.kind==='trace'?[1,2,4,8,16,24]:p.x.slice(1))
 horizon.value=p.x.at(-1)
 group()
}
function group(){
 selected=null
 demand.disabled=false
 el('group-view').hidden=true
 table.querySelector('.chosen')?.classList.remove('chosen')
 plot()
}
function statusForRow(p,key){
 const ref=p.kind==='trace'?'Before':'Fresh'
 const ds=p.y[key].map((v,i)=>v-p.y[ref][i])
 return ds.every(d=>d===0)?'Tied':ds.some(d=>d<0)?key+' ahead':ref+' ahead'
}
function browse(){
 const visible=comparisons.filter(r=>(filter.selectedIndex===0||filter.value===r.p.label)&&
   (mode.value==='all'?r.t!==null:r.kind===mode.value))
 const won=r=>r.t!==null && r.best?.t===r.t
 const winners=visible.filter(won)
 el('winner-count').textContent='('+winners.length+')'
 const rows=only.checked?winners:visible
 rows.sort((a,b)=>(order.value==='size'&&a.p.index-b.p.index)||
    (order.value==='late'?b.t-a.t:a.t-b.t)||a.id-b.id)
 el('cross-count').textContent=rows.length+(rows.length===1?' row':' rows')
 table.innerHTML=rows.map(r=>{
  const {id,p,left,right,t,best}=r,sep=t===null?' vs ':' → '
  const win=won(r)?'<span title="Earliest crossover" aria-label="Earliest crossover">🏆</span>':
    t!==null && best?`<button data-winner="${best.id}" title="Jump to ${best.left} → ${best.right} at ${fmt(best.t)} edits">${order.value==='late'?'↓':'↑'} ${best.right}</button>`:'—'
  return `<tr data-id="${id}" class="${selected===r?'chosen':''}"><td><button aria-label="Plot ${p.label} ${left+sep+right}">${p.label}</button></td>
    <td>${left+sep+right}</td><td>${fmt(p.y[left][0])+sep+fmt(p.y[right][0])}</td>
    <td>${t===null?statusForRow(p,right):fmt(t)}</td><td>${t===null?'—':fmt(cost(p,left,t))}</td><td>${win}</td></tr>`
 }).join('')||'<tr><td colspan="6">No matching rows. Try a different comparison or filter.</td></tr>'
 table.closest('.scroll').scrollTop=0
}
table.onclick=e=>{
 const row=e.target.closest('tr[data-id]')
 if(!row)return
 const jump=e.target.closest('[data-winner]')
 const r=comparisons[jump?.dataset.winner??row.dataset.id]
 if(jump && mode.value!==r.kind && mode.value!=='all'){mode.value=r.kind;browse()}
 work.value=r.p.label
 configure()
 selected=r
 demand.disabled=true
 demand.add(new Option('Selected pair','pair'))
 demand.value='pair'
 el('group-view').hidden=false
 const target=table.querySelector(`tr[data-id="${r.id}"]`)
 target.classList.add('chosen')
 if(jump){
  target.scrollIntoView({block:'center'})
  target.querySelector('button').focus({preventScroll:true})
 }
 plot()
 el('cost-panel').scrollIntoView({block:'start'})
}
function hide(){tip.hidden=true}
function bind(node,html){
 node.setAttribute('aria-label',html.replace(/<[^>]*>/g,' '))
 node.setAttribute('aria-describedby','cost-tip')
 node.onfocus=node.onpointerenter=node.onclick=()=>{
  tip.innerHTML=html
  tip.hidden=false
  const box=view.getBoundingClientRect(),dot=node.getBoundingClientRect()
  const x=dot.left+dot.width/2-box.left,y=dot.top-box.top
  tip.style.left=Math.max(0,Math.min(x+tip.offsetWidth+14<box.width?x+14:x-tip.offsetWidth-14,box.width-tip.offsetWidth))+'px'
  tip.style.top=Math.max(0,Math.min(y-tip.offsetHeight/2,box.height-tip.offsetHeight))+'px'
 }
 node.onblur=node.onpointerleave=hide
}
function breakdown(p,limit){
 const trace=p.kind==='trace', names=trace?['Input tree','Output tree','Edits','Repairs']:['Setup','First demand','Edits','Repairs']
 const pick=el('sample'),tag=trace?'Run ':'Seed '
 const selected=pick.value
 options(pick,['Mean',...p.phase[0].map((_,i)=>tag+(trace?i+1:i+11))])
 if([...pick.options].some(o=>o.value===selected))pick.value=selected
 const values=p.phase.map(runs=>{
   const samples=pick.selectedIndex?[runs[pick.selectedIndex-1]]:runs
   const v=[0,0,0,0]
   for(const a of samples)for(let j=0;j<2+2*limit;j++)
     v[j<2?j:2+j%2]+=a[j]/1e6/samples.length
   return v
 })
 const sum=a=>a.reduce((x,y)=>x+y,0)
 const totals=values.map(sum),max=Math.max(...totals)
 el('phase-title').textContent='Where the time went through edit '+limit
 el('phase-bars').innerHTML=values.map((a,i)=>`<div class="barrow"><b>${i?'After':'Before'}</b><div class="track">${a.map((v,j)=>`<span class="c${j}" style="width:${100*v/max}%" title="${names[j]} · ${ms(v)}"></span>`).join('')}</div><b>${ms(totals[i])}</b></div>`).join('')
 el('phase-cells').innerHTML=names.map((name,j)=>`<div><b><i class="c${j}"></i>${name}</b>${values.map((a,i)=>`<div>${i?'After':'Before'} <strong>${ms(a[j])}</strong> · ${(100*a[j]/totals[i]).toFixed(1)}%</div>`).join('')}</div>`).join('')
 const n=p.phase[0].length
 el('basis').textContent=(pick.selectedIndex?pick.value:'Mean of '+n+(trace?' runs on one trace':' seeds'))+' · Separate instrumented runs. '+(trace?'Only the four named spans are timed.':'Edits include signaling. Repairs include all work to produce each updated output.')
 el('units').textContent=limit===p.x.at(-1)?
  'Across '+p.events.toLocaleString('en-US')+' recorded events, the profiled time per event was '+fmt(1000*totals[0]/p.events)+' µs Before and '+fmt(1000*totals[1]/p.events)+' µs After. This includes local sorting and runtime overhead.':
  'Select the full edit range to compare elapsed time per logged event.'
 el('deep').hidden=!p.detail
 if(p.detail){
   const labels=['Local sort and merge','Signaling','Demand and repair','Equality helper','Recording helpers','Other']
   el('deepbody').innerHTML=labels.map((x,i)=>`<div class="meter"><span>${x}</span><div class="track"><span class="c1" style="width:${p.detail[i]}%"></span></div><b>${p.detail[i]}%</b></div>`).join('')+
     `<p>Median peak traced memory · ${fmt(p.detail[6]/1048576)} MiB. Cyclic garbage collection · ${p.detail[7]}% of elapsed time in a separate run after collection.</p>`
 }
 el('lifetime').hidden=!p.life
 if(p.life){
   const labels=['Engines still alive','Nodes still attached','Peak traced bytes','Bytes after dropping outputs','Allocator requests','Requested bytes']
   el('lifedata').innerHTML=labels.map((label,i)=>`<tr><td>${label}</td>${p.life.map(v=>`<td>${v[i].toLocaleString('en-US')}${i===0?' / 5':''}</td>`).join('')}</tr>`).join('')
 }
 el('curve-heading').textContent=p.origin+' · Cumulative time'
}

function plot(){
 hide()
 const p=panel(),limit=+horizon.value,model=p.kind==='model'
 breakdown(p,limit)
 const keys=selected?[selected.left,selected.right]:demand.selectedIndex===3?['Before','After']:demand.selectedIndex?['Fresh',demand.value]:Object.keys(p.y)
 const trace=p.kind==='trace',ref=trace?'Before':'Fresh'
 const color=k=>palette[['Fresh','Before','After'].indexOf(k)]
 el('reference').textContent='Saving vs '+ref+' at end (ms)'
 el('evidence').hidden=!p.evidence
 el('hist-file').href=p.evidence||p.url
 el('repeat-file').href=p.repfile||p.url
 el('history-line').querySelector('a').href=['TypeScript','Python'].includes(language.value)?'#history':'#verification'
 el('guide').textContent=p.guide
 el('history-line').hidden=!p.history
 el('history-counts').textContent=p.history||''
 el('probe').hidden=!p.probe
 el('probe').textContent=p.probe||''
 el('source').href=p.url
 el('source').textContent=trace?'Timings and digests':model?'Original timings':'Before timings'
 el('after').href=p.after
 el('after').textContent=trace?'Trace harness':model?'Removal harness':'After timings'
 el('patch').href=p.code
 el('patch').textContent=model?'Projection code':'Tested patch'
 const status=k=>{
   const y=p.y[k],base=p.y.Fresh
   if(model){const ties=crossings(p,'Fresh',k);if(ties.length)return (ties[0].right===k?'ahead after ':'behind after ')+fmt(ties[0].t)+' edits'}
   const i=y.findIndex((v,j)=>v<base[j])
   if(i<0)return 'behind or tied throughout'
   const last=y.findLastIndex((v,j)=>v>=base[j])
   if(last===-1)return 'ahead throughout'
   if(last===y.length-1)return 'lost the lead'
   return 'ahead from edit '+p.x[last+1]+' through the end'
 }
 const a=cost(p,'Before',limit),b=cost(p,'After',limit)
 el('result').textContent='At '+limit+' edits, After '+(a===b?'ties Before':(b<a?'saves ':'costs an extra ')+ms(Math.abs(a-b))+' ('+fmt(Math.abs(a-b)/a*100)+'%) vs Before')+'.'
 el('result').textContent+=model&&p.values.Before!==p.values.After?' Output lengths differ.':''
 el('lead').textContent=trace?'Both versions were checked against the same v6 outputs.': 'Against Fresh over the full range · Before '+status('Before')+' · After '+status('After')
 el('driver').href=p.driver
 const count=k=>p.values[k].toLocaleString('en-US')
 const counts=keys.map(k=>k+' → '+count(k)).join(' · ')
 el('outputs').textContent=(model?p.chunks+' input chunks. ':'')+'Initial output in values · '+counts
 el('method-link').href=trace?'#traces':model?'#removals':p.kind==='lean'?'#lean':'#blocks'
 el('note').textContent=!selected?'':selected.t===null?'No change of lead in the recorded range.':
  `${selected.left} → ${selected.right} · Tie near ${fmt(selected.t)} edits · ${ms(cost(p,selected.left,selected.t))}${selected.t>limit?' · outside this view':''}`
 const xs=[...p.x.filter(x=>x<limit),limit]
 const max=Math.max(...keys.flatMap(k=>xs.map(x=>cost(p,k,x))))*1.06
 const X=x=>85+645*x/limit,Y=y=>295-250*y/max
 let svg='<text x="85" y="22">Cumulative time (ms)</text><text x="407" y="349" text-anchor="middle">Edits so far</text>'
 const info=[]
 function point(x,y,c,html,tie=false){
  svg+=`<circle tabindex="0" cx="${X(x)}" cy="${Y(y)}" r="${tie?6:4.5}" fill="${tie?'var(--paper)':c}" stroke="${tie?c:'var(--paper)'}" stroke-width="${tie?2.6:1.3}"/>`
  info.push(html)
 }
 for(let i=0;i<=5;i++){
  const t=i*max/5
  svg+=`<path d="M85 ${Y(t)}H730" stroke="#8996a670"/><text x="74" y="${Y(t)+5}" text-anchor="end">${+t.toPrecision(3)}</text>`
 }
 for(let x=0;x<=limit;x+=Math.max(1,limit/8))svg+=`<text x="${X(x)}" y="319" text-anchor="middle">${x}</text>`
 el('legend').replaceChildren()
 for(const k of keys){
  const c=color(k)
  svg+=`<polyline points="${xs.map(t=>X(t)+','+Y(cost(p,k,t))).join(' ')}" stroke="${c}" stroke-width="2.7" fill="none" ${k.includes('resh')?'stroke-dasharray="7 4"':''}/>`
  const key=document.createElement('button')
  key.textContent=k
  key.style.setProperty('--c',c)
  el('legend').append(key)
  const detail=t=>`<b>${k} · ${t===0?'First result':t+' edits'}</b><br>${ms(cost(p,k,t))} cumulative<br>Initial output · ${count(k)} values<br>${model?'Projection from measured costs':k==='Fresh'?'Median of ten runs':'Median of five runs'}${k===ref?'':'<br>'+ref+' at this point · '+ms(cost(p,ref,t))}`
  bind(key,detail(0))
  for(const t of xs)point(t,cost(p,k,t),c,detail(t))
 }
 for(const [i,first] of keys.entries())for(const k of keys.slice(i+1)){
  for(const r of crossings(p,first,k)){
   if(r.t>limit)continue
   const {left,right,t,from,to}=r
   const at=model?Math.min(p.x.at(-1),Math.floor(t)+1):to
   const delta=cost(p,left,at)-cost(p,right,at)
   point(t,cost(p,k,t),color(k),`<b>${left} → ${right}</b><br>Estimated tie at ${fmt(t)} edits · ${ms(cost(p,k,t))}<br>Initial costs · ${ms(p.y[left][0])} and ${ms(p.y[right][0])}<br>${model?'Projected':'Sampled'} at edit ${at} · ${right} saves ${ms(delta)}${model?'':'<br>Interpolated between edits '+from+' and '+to}`,true)
  }
 }
 chart.innerHTML=svg
 chart.querySelectorAll('circle').forEach((node,i)=>bind(node,info[i]))
 el('end-title').textContent='ms at '+limit+' edits'
 el('cost-rows').innerHTML=keys.map(k=>`<tr><td style="border-left:4px solid ${color(k)}">${k}</td><td>${count(k)}</td><td>${fmt(p.y[k][0])}</td><td>${fmt(cost(p,k,limit))}</td><td>${k===ref?'—':fmt(cost(p,ref,limit)-cost(p,k,limit))}</td></tr>`).join('')
}
document.addEventListener('keydown',e=>{if(e.key==='Escape')hide()})
document.addEventListener('pointerdown',e=>{if(!e.target.closest('#legend button,#cost-chart circle'))hide()})
chart.parentElement.onscroll=hide
window.onresize=hide
options(language,Object.keys(data))
language.value='Python'
for(const button of document.querySelectorAll('[data-try]'))button.onclick=()=>{
 language.value=button.dataset.try
 build()
 if(button.dataset.study){experiment.selectedIndex=+button.dataset.study;choose()}
 work.selectedIndex=+button.dataset.index
 configure()
 filter.value=work.value
 only.checked=false
 browse()
 el('cost-panel').scrollIntoView()
}
el('sample').onchange=plot
experiment.onchange=choose
language.onchange=build
work.onchange=configure
demand.onchange=horizon.onchange=plot
mode.onchange=filter.onchange=order.onchange=only.onchange=browse
el('group-view').onclick=configure
build()
experiment.selectedIndex=5
choose()
work.selectedIndex=9
configure()
})()
