import {ocaml} from './ocaml.js'
import {player} from './player.js'
const $=s=>document.querySelector(s)
// The inventory annotates recordings. It must never gate their loading.
const ratings=new Map()
const variants={
 matrix:['Dense matrix multiplication · edit A','Dense matrix multiplication · edit B'],
 quad:['Quadtree construction · uniform','Quadtree construction · clustered']
}
let current
function links(x){
 const host=$('.links')
 host.replaceChildren()
 const names=variants[x.key]||[x.name]
 for(const name of names){
  const row=ratings.get(name)
  const link=document.createElement('a')
  link.href='../'+(row?.[5]||'022/#inventory')
  link.textContent=(names.length>1?name.split(' · ').at(-1):'Measurement and workload')+(row?' · '+row[4]:' · inventory')
  host.append(link)
 }
 const code=document.createElement('a')
 code.href='#code-'+x.key
 code.textContent='OCaml and margin notes ↓'
 host.append(code)
}
async function annotate(){
 try{
  const response=await fetch('../022/benchmarks.json')
  if(!response.ok)return
  const rows=await response.json()
  for(const row of rows)if(Array.isArray(row)&&typeof row[5]==='string')ratings.set(row[1],row)
  links(current)
 }catch(error){console.warn('Benchmark ratings unavailable',error)}
}
const groups=['Matrix product','QuickHull','mergeSort','Type checking','Quadtree','Reversal']
const items=[]
function add(group,key,name,label,path,lo,hi,note,original){
 items.push({group,key,name,label,path,lo,hi,note,original})
}
add(0,'matrix','Dense matrix multiplication','Dense','022/polish/scaled.ml',81,90,'Follow product down to a tile. The last two reads explain the strip. Every tile on the same block row shares one left cell. Every tile on a block column shares one right cell.')
for(const [key,label]of [['gaussian','Gaussian'],['disk','uniform disk']])
 add(1,key,'QuickHull · isolated pivots · '+label,label,'022/polish/hull.py',21,32,key==='gaussian'?'The geometry thunk caches a winner and its runner-up before testing absence. Removing the winner can reuse that plan. Start with point 149.':'The disk replay removes actual vertices. Compare the geometry thunks reached by the second deletion with the Gaussian run. The projected read asks only about the winning point.','prototype')
for(const n of [0,10,25,50,100]){
 const label=n===0?'First chunk':n===100?'Full demand (100%)':n+'%'
 const note={0:'Only an empty primary pass forces the fallback. Distinct names let the two reductions keep their own histories.',10:'Rank 26 for 256 keys. The filter prunes keys before merging. A boundary can take the answer beyond the requested rank.',25:'Rank 64. Compare the reached sites with 10%. Both demands can stop in the same output chunk.',50:'Rank 128. More of the merge stream is forced. If too few keys survive, fallback repeats the reduction without a bound.',100:'The root asks for the complete chunk stream as a tree. The named leaf sort and the output tree allow a later demand to reuse separate parts of the result.'}
 const [file,a,b]=n===0?['027/ports/defer.py',6,12]:n===100?['025/sweep.sh',42,47]:['027/ports/guard.ml',25,35]
 add(2,'sort'+n,'mergeSort-tree · '+label,label,file,a,b,note[n],'ms')
}
for(const width of ['Single','Eight'])for(const client of ['General','Bespoke']){
 const multi=width==='Eight',general=client==='General',label=width+'-name scope · '+client
 const [a,b,note]=multi?general?[47,65,'Each bit in the mask identifies a changed spelling. The batch rebuilds each affected trie leaf once before publishing its parent.']:[42,45,'A changed spelling gets its own export cell. Unchanged entries keep the previous cell. Compare the readers of export with the General trie.']:general?[34,42,'The context name comes from the start of the chunk. A lookup reads the binding for x from the current persistent trie.']:[34,40,'A single export cell carries the binding. Removing the definition on line 3 can change a use’s binder without changing its type.']
 add(3,(multi?'':'single-')+client.toLowerCase(),label,label,'026/'+(multi?'multi':'scope')+'.ml',a,b,note,multi?null:client.toLowerCase())
}
add(4,'quad','Quadtree construction','Guard + fuse','024/points/fuse.ml',3,14,'Two empty children need no writer. Otherwise the quadrant path names a thunk that finishes the join and publishes the cell. Follow the collapse after removing point 13.','points')
add(5,'reverse','Reverse chunked list','Chunked list','022/study/reverse.ml',8,19,'This listing shows Original · stream. Choose Eager · reduceUp in the replay to see a single reduction write the mirrored tree directly. Remove occurrence 16 to see what happens when the last item in a chunk disappears.','replay')
const cache=new Map()
function source(path){
 if(!cache.has(path))cache.set(path,fetch('../'+path).then(r=>r.text()))
 return cache.get(path)
}
for(const [j,x]of items.entries()){
 const el=document.createElement('section')
 el.id='code-'+x.key
 el.innerHTML=`<h3>A${j+1}　${x.name} <a href="#run-${x.key}">Replay ↑</a></h3><div class="listing"><pre></pre><aside>${x.note}<a href="../${x.path}">Source · ${x.path.split('/').pop()}</a></aside></div>`
 $('#entries').append(el)
 source(x.path).then(s=>{
  let code=s.split('\n').slice(x.lo-1,x.hi).join('\n')
  if(x.key==='sort0')code=code.slice(code.lastIndexOf('let sort'))
  el.querySelector('pre').replaceChildren(ocaml(code))
 })
}
const buttons=groups.map((name,j)=>{
 const b=document.createElement('button');b.textContent=name
 b.onclick=()=>open(items.find(x=>x.group===j))
 $('nav').append(b);return b
})
function open(x){history.replaceState(null,'','#run-'+x.key);show(x)}
function original(host,id){
 const f=document.createElement('iframe')
 const scope=['general','bespoke'].includes(id)
 f.title='Original '+id+' explorer'
 f.src=scope?'../027/gallery.html?embed=1&scene='+id+'&lines=9':id==='points'?'../024/':'../023/'
 f.onload=()=>{
  const doc=f.contentDocument,target=scope?doc.querySelector('#gallery'):doc.getElementById(id)
  if(!target)return
  if(!scope){
   const area=target.previousElementSibling,bar=area.previousElementSibling
   for(let el=target;el!==doc.body;el=el.parentElement)
    for(const child of el.parentElement.children)if(child!==el&&child!==bar&&child!==area)child.style.setProperty('display','none','important')
   doc.body.style.cssText='margin:0;padding:8px;max-width:none'
   const ro=new ResizeObserver(()=>f.style.height=Math.ceil(doc.body.getBoundingClientRect().height+12)+'px')
   ro.observe(doc.body)
  }
 }
 host.append(f)
}
function show(x){
 buttons.forEach((b,i)=>b.setAttribute('aria-pressed',i===x.group))
 const options=items.filter(y=>y.group===x.group)
 $('#choice').innerHTML='<h2>'+groups[x.group]+'</h2>'
 function menu(label,choices,change){
  const sel=document.createElement('select');sel.setAttribute('aria-label',label)
  for(const [k,v]of choices)sel.add(new Option(v,k))
  sel.onchange=()=>change(sel.value);$('#choice').append(sel);return sel
 }
 if(options.length>1)menu('Workload',options.map(y=>[y.key,y.label]),k=>open(items.find(y=>y.key===k))).value=x.key
 const context=['K3 · Omit one entry, then restore it.','Select the circle replay for the geometric explanation. The two rated distributions use the isolated iterator.','Compare the same replacements at different stopping points. The original explorer shows the full merge.','Compare the environment trie with direct exports.','Remove a point to collapse a region, then restore it.','Compare a chunk that shrinks with one that disappears.']
 $('#intro').textContent=context[x.group]
 current=x
 links(x)
 function render(key){
  const host=document.createElement('div');$('#panel').replaceChildren(host)
  if(key==='original')original(host,x.original)
  else player(host,key).catch(e=>{host.textContent='Recording unavailable. '+e.message})
 }
 if(!x.group){
  const change=()=>render(size.value+side.value)
  const size=menu('Dimension',[32,64,128,256].map(n=>[n,n+' × '+n]),change)
  const side=menu('Edited input',[['A','Edit A · rows'],['B','Edit B · columns']],change)
  size.value=64;change()
 }else if(x.original&&(x.group===1||x.group===2&&x.key!=='sort100')){
  menu('Recording',[[x.key,'Benchmark replay'],['original',x.group===1?'Original · circle':'Original · full merge']],render)
  render(x.key)
 }else render(x.original?'original':x.key)
}
function route(){
 const x=items.find(x=>location.hash==='#run-'+x.key)
 show(x||items[0])
 if(x)$('#explore').scrollIntoView()
 else if(location.hash)document.getElementById(location.hash.slice(1))?.scrollIntoView()
}
route()
annotate()
window.onhashchange=()=>{if(location.hash.startsWith('#run-'))route()}
