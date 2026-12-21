const tests=[
 ['reverse','List reversal','Fresh reverses the chunk order and the items in each chunk. Adapton converts a chunked list to a tree, reverses leaves and demands a tree over the output stream. Remove 64 distinct random items, restoring each immediately.'],
 ['sort','mergeSort-tree · Full demand (100%) · original','Fresh clones the edited array and uses stable sort_by_key. Adapton uses direct leaf handles, balanced splits and sticky separators. Both keep ties in input order. Replace 128 distinct random keys cumulatively.'],
 ...['quad','cluster'].map((id,i)=>[id,'Quadtree · '+(i?'eight clusters':'uniform'),(i?'Eight equal squares occupy one eighth of the domain.':'Points span the full 16-bit square.')+' Fresh partitions live points from scratch. Adapton guards vacant children and fuses the last join with publication. K controls both input chunks and spatial marks, so the output can change across K. Remove and restore 64 distinct random points.']),
 ...[1,8].flatMap(w=>['General','Bespoke'].map(kind=>['scope-'+kind.toLowerCase()+w,'Scope · '+kind+' · '+(w===1?'one name':'eight names'),'After eight initial bindings, roughly one slot in eight binds an integer or Boolean. Others use a name in addition. Remove and restore 64 sampled shadowing definitions with replacement. Fresh scans the chunks with an array environment. Loop steps over the same chunks. '+(kind==='General'?'General batches trie writes and projects lookups.':'Bespoke passes a small environment vector.')]))
]
import {plotTable} from './plot.js'
for(const [id,name,desc] of tests){
 const el=document.createElement('section');el.id=id;document.querySelector('main').append(el)
 document.querySelector('#links').insertAdjacentHTML('beforeend','<a href="#'+id+'">'+name+'</a>')
 el.innerHTML='<h2><a href="#top">↑</a>'+name+'</h2><p>'+desc+'</p>'
}
function median(xs){
 xs.sort((a,b)=>a-b)
 const mid=xs.length/2
 return (xs[mid-1]+xs[mid])/2
}
await Promise.all(tests.map(async ([id,name])=>{
 const el=document.getElementById(id),rows=await (await fetch('ports/'+id+'.json')).json()
 const edits=await (await fetch('ports/'+id+'-edits.json')).json()
 for(const r of rows){
  const samples=edits.find(x=>x.n===r.n&&x.k===r.k).samples
  const typical=c=>median(samples.flatMap(sample=>sample[c].slice(1)))
  r.fresh=typical('fresh');r.repair=typical('inc')
 }
 plotTable(el,name,rows,`<a href="ports/${id}.json">Curves</a> · <a href="ports/${id}-edits.json">Edit times</a>`,id==='sort'?5:6)
}))
const getData=key=>fetch('ports/'+key+'.json').then(r=>r.json())
const guardRows=await getData('guard')
const guardFilters=[...document.querySelectorAll('#guardFilters select')]
const guardViews=new Map()
function showGuard(){
 const [k,d]=guardFilters.map(e=>+e.value)
 const id=k+'-'+d
 for(const [key,el] of guardViews)el.hidden=key!==id
 if(guardViews.has(id)){window.dispatchEvent(new Event('resize'));return}
 const el=document.createElement('div')
 guardViews.set(id,el)
 document.querySelector('#guardPlot').append(el)
 const rows=guardRows.filter(r=>r.k===k&&r.d===d).map(r=>{
  const language=r.lang==='rs'?'Rust':'OCaml'
  return {...r,language,rule:'rank',variant:language+' · '+(r.client==='filter'?'Filtered':'Stream')}
 })
 plotTable(el,'Filter before sorting at '+d+'%',rows,'<a href="ports/guard.json">Data</a>',1)
 const info=document.createElement('p')
 const filtered=rows[1]
 info.textContent='Filtered · '+filtered.start[7].toLocaleString('en-US')+' live items retained at startup (median) · '+filtered.fallback+' fallback answers in 896 edits · peak merge work at seed '+filtered.worst[1]+', edit '+filtered.worst[2]
 el.append(info)
}
guardFilters.forEach(e=>e.onchange=showGuard)
showGuard()
const firstData=await getData('first')
const firstFilter=document.querySelector('#firstK')
const firstViews=new Map()
function selectFirst(){
 const k=+firstFilter.value
 for(const [key,el] of firstViews)el.hidden=key!==k
 if(firstViews.has(k)){window.dispatchEvent(new Event('resize'));return}
 const el=document.createElement('div')
 firstViews.set(k,el)
 document.querySelector('#firstPlot').append(el)
 const names={cap:'Stream',first:'Filter',compact:'Compact',defer:'Deferred'}
 const rows=firstData.filter(r=>r.k===k).map(r=>{
  const language=r.lang==='ml'?'OCaml':'Rust'
  return {...r,language,variant:language+' · '+names[r.client]}
 })
 plotTable(el,'First chunk at K'+k,rows,'<a href="ports/first.json">Data</a>',3)
}
firstFilter.onchange=selectFirst
selectFirst()
const prefixData=await getData('prefix')
const prefixFilters=[...document.querySelectorAll('#prefixFilters select')]
const prefixViews=new Map()
function selectPrefix(){
 const [d,base]=prefixFilters.map(x=>+x.value)
 prefixFilters[1].disabled=d===100
 if(d===100)prefixFilters[1].value='1'
 const full=d===100||base===1
 const id=d+'-'+full
 for(const [key,el] of prefixViews)el.hidden=key!==id
 if(prefixViews.has(id)){window.dispatchEvent(new Event('resize'));return}
 const el=document.createElement('div')
 prefixViews.set(id,el)
 document.querySelector('#prefixPlot').append(el)
 const rows=prefixData.filter(r=>r.d===d).map(r=>{
  const lang=r.lang==='ml'?'OCaml':'Rust'
  return {...r,...(full?r.control:{}),rule:'rank',short:0,
   language:lang+(full?' · full sort':' · select prefix'),variant:lang+(r.limit?' · K+'+r.limit:'')}
 })
 plotTable(el,'Fresh prefix comparison',rows,'<a href="ports/prefix.json">Data</a>',rows.findIndex(r=>r.k===9&&r.lang==='ml'))
}
prefixFilters.forEach(el=>el.onchange=selectPrefix)
selectPrefix()
const both=await getData('combined')
const variants={original:'Original',fork:'Memoize forks',share:'Share chunks',both:'Forks + sharing'}
const grid=both.flatMap(r=>Object.entries(variants).map(([key,variant])=>({
 ...r[key],n:r.n,k:r.k,variant,language:'Rust',a:r[key].curve,b:r.fresh.curve,fresh:r.fresh.median,repair:r[key].median
})))
plotTable(document.getElementById('combinedPlot'),'Rust · full demand',grid,'<a href="ports/combined.json">Data</a>',27)
const cases=await getData('demands')
const ranks=await getData('ranks')
for(const d of [0,10,25,50,100]){
 const el=document.getElementById('d'+d)
 const paired=d>0&&d<100
 const rows=(paired?ranks:cases).filter(r=>paired?r.d%100===d:r.d===d).map(r=>{
  const language=r.lang==='ml'?'OCaml':'Rust'
  const rule=r.d>100?'rank':'level'
  return {...r,language,variant:language+(paired?' · '+rule:''),rule:paired?rule:null,d}
 })
 plotTable(el,el.querySelector('h2').textContent,rows,'<a href="ports/'+(paired?'ranks':'demands')+'.json">Data</a>',paired?9:4)
}
const limits=await getData('caps')
const views=new Map()
const inputs=[...document.querySelectorAll('#capFilters select')]
function selectCap(){
 const [n,k,d]=inputs.map(el=>Number(el.value))
 const id=[n,k,d].join('-')
 for(const [key,el] of views)el.hidden=key!==id
 if(views.has(id)){window.dispatchEvent(new Event('resize'));return}
 const el=document.createElement('div')
 views.set(id,el)
 document.querySelector('#capPlot').append(el)
 const labels=['','Carried rank','Unrestricted','K+1','K+2','K+3']
 const rows=limits.filter(r=>r.n===n&&r.k===k&&r.d%100===d).map(r=>{
  const language=r.lang==='ml'?'OCaml':'Rust'
  return {...r,language,d,rule:'rank',variant:language+' · '+labels[Math.floor(r.d/100)]}
 })
 plotTable(el,'Speculation limits at '+d+'%',rows,'<a href="ports/caps.json">Data</a>',3)
}
inputs.forEach(el=>el.onchange=selectCap)
selectCap()
const scaleRows=await getData('scale')
const scaleInputs=[...document.querySelectorAll('#scaleFilters select')]
const scaleViews=new Map()
function selectScale(){
 const [k,d]=scaleInputs.map(el=>Number(el.value))
 const id=k+'-'+d
 for(const [key,el] of scaleViews)el.hidden=key!==id
 if(scaleViews.has(id)){window.dispatchEvent(new Event('resize'));return}
 const el=document.createElement('div')
 scaleViews.set(id,el)
 document.querySelector('#scalePlot').append(el)
 const rows=scaleRows.filter(r=>r.k===k&&r.d%100===d).map(r=>{
  const language=r.lang==='ml'?'OCaml':'Rust'
  return {...r,language,d,rule:'rank',variant:language+' · K+'+(Math.floor(r.d/100)-2)}
 })
 plotTable(el,'Seven seeds through '+d+'%',rows,'<a href="ports/scale.json">Data</a>',5)
}
scaleInputs.forEach(el=>el.onchange=selectScale)
selectScale()
const sizeRows=await getData('sizes')
const choice=document.querySelector('#fraction')
const panels=new Map()
function showFraction(){
 const d=+choice.value
 for(const [key,el] of panels)el.hidden=key!==d
 if(!panels.has(d)){
  const panel=document.createElement('div')
  panel.id='sizes'+d
  panels.set(d,panel)
  document.querySelector('#sizePlots').append(panel)
  const rows=sizeRows.filter(r=>r.d%100===d).map(r=>{
   const language=r.lang==='ml'?'OCaml':'Rust'
   const policy=r.d>200?'Cached sizes':'Carried rank'
   return {...r,language,d,rule:'rank',variant:language+' · '+policy}
  })
  plotTable(panel,'Through the '+d+'% rank',rows,'<a href="ports/sizes.json">Paired data</a>',9)
 }else window.dispatchEvent(new Event('resize'))
}
choice.onchange=showFraction
showFraction()
const quick=await (await fetch('quick/trial.json')).json()
plotTable(document.getElementById('quickPlot'),'Full demand · native sorts',quick.map(r=>{
 const language=r.lang==='rs'?'Rust':'OCaml'
 return {...r,language,variant:language+' · '+(r.algorithm==='quick'?'quicksort':'mergeSort')}
}),'<a href="quick/trial.json">Data</a>',12)
if(location.hash)document.getElementById(location.hash.slice(1))?.scrollIntoView()
