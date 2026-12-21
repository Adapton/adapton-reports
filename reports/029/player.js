import {navigation} from '../dcg-controls.js'
const recordings=new Map()
async function trace(key){
 const file=/^\d/.test(key)?key:'variants'
 if(!recordings.has(file))recordings.set(file,(async()=>{
  const raw=await (await fetch(file+'.txt')).text()
  const bytes=Uint8Array.from(atob(raw),c=>c.charCodeAt(0))
  return new Response(new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'))).json()
 })())
 return (await recordings.get(file))[key]
}
export async function player(host,key){
 const d=await trace(key)
 if(!host.isConnected)return
 const matrix=!!d.cuts,m=matrix?d.cuts.length-1:0
 host.innerHTML=`<div class="tools"><select aria-label="Edit"></select><button>Play all</button><button>Play</button><button>‹</button><input aria-label="Event" type="range" min="0"><button>›</button><button>Signal</button><button>Repair</button><button>Settled</button></div>
 <div class="tools camera"><button>Top</button><button>Side</button><button>Orbit view</button><button>−</button><button>+</button><label><input type="checkbox" checked> Reads</label><label><input type="checkbox"> Touched only</label></div>
 <div class="event"></div><div class="stage"><canvas aria-label="Rotatable computation graph"></canvas><aside><small>REACHED AT START</small><strong></strong><p></p>
 <div class="key"><b>●</b> Thunk　<i>■</i> Cell<br><em>●</em> Signaled　<span>●</span> Repaired<br>Gold rings mark the current event.</div><p>${matrix?'A cells line the left edge. B cells run along the back. Each floor rectangle is one product tile. Its area shows the number of output entries. The gold strip marks the edited block.':'The root sits above its callees. Cells sit below the call tree. Pick a node to isolate its incident actions.'}</p><button>Clear selection</button><pre></pre></aside></div>`
 const $=s=>host.querySelector(s),canvas=$('canvas'),ctx=canvas.getContext('2d'),edit=$('select'),seek=$('[type=range]')
 const [all,play,prev,next,signal,repair,end,top,side,orbit,minus,plus,clear]=host.querySelectorAll('button')
 const [reads,only]=host.querySelectorAll('[type=checkbox]')
 d.edits.forEach((e,i)=>edit.add(new Option((i+1)+' · '+e,i)))
 let pan=[0,0],yaw=-.38,pitch=matrix?.57:.35,zoom=1,drag,selected='',hits=[],timer,part=0,i=0,events,initial
 const reset=navigation(canvas,$('.camera'),(x,y)=>{pan=[x,y];draw()})
 const xyz=new Map(),children=new Map(),depth=new Map(),leaves=[]
 for(const [a,b,t]of Object.values(d.edges))if(t==='force'&&a!=='Here'){
  if(!children.has(a))children.set(a,new Set())
  children.get(a).add(b)
 }
 function visit(k,h){
  if(depth.has(k))return
  depth.set(k,h)
  for(const c of children.get(k)||[])visit(c,h+1)
 }
 visit(d.root,0)
 const max=Math.max(1,...depth.values())
 const levels=new Map()
 for(const [k,isThunk]of Object.entries(d.nodes)){
  if(k==='Here')continue
  if(matrix){
   if(k.endsWith('-left')||k.endsWith('-right')){
    const j=d.cuts.indexOf(parseInt(k)),v=(j+.5)/m-.5
    xyz.set(k,k.endsWith('-left')?[-.61,-.25,v]:[v,-.25,-.61])
   }else{
    const [a,b,c,e]=k===d.root?[0,m,0,m]:k.slice(5).split('-').map(Number)
    const val=j=>d.cuts[j]/d.cuts[m]-.5
    const leaf=b-a===1&&e-c===1
    if(leaf)leaves.push([k,a,c,val(c),val(e),val(a),val(b)])
    xyz.set(k,[(val(c)+val(e))/2,leaf?-.27:.61-.77*(depth.get(k)||0)/max,(val(a)+val(b))/2])
   }
  }else{
   const level=isThunk?(depth.get(k)??max):max+1
   if(!levels.has(level))levels.set(level,[])
   levels.get(level).push(k)
  }
 }
 for(const [lev,keys]of levels)keys.forEach((k,j)=>{
  const rows=Math.ceil(keys.length/16),cols=Math.ceil(keys.length/rows)
  xyz.set(k,[1.54*((j%cols+.5)/cols-.5),.54-1.05*lev/(max+1),.19*(Math.floor(j/cols)-(rows-1)/2)])
 })
 function draw(){
  const w=canvas.clientWidth,h=canvas.clientHeight
  if(!w||!h||!events)return
  const ratio=Math.min(2,devicePixelRatio)
  if(canvas.width!==Math.round(w*ratio)||canvas.height!==Math.round(h*ratio)){canvas.width=w*ratio;canvas.height=h*ratio}
  ctx.setTransform(ratio,0,0,ratio,0,0);ctx.clearRect(0,0,w,h)
  const scale=zoom*Math.min(w/1.86,h/1.65)
  function project([x,y,z]){
   const X=x*Math.cos(yaw)+z*Math.sin(yaw),Z=z*Math.cos(yaw)-x*Math.sin(yaw)
   return [w/2+pan[0]+scale*X,h/2+pan[1]+scale*(Z*Math.sin(pitch)-y*Math.cos(pitch))]
  }
  const active=new Set(d.checks[part]),dirty=new Set(),done=new Set(),seen=new Set()
  let signals=0,reruns=0
  for(let j=0;j<i;j++){
   const [t,id,,res]=events[j]
   const edge=d.edges[id]
   if(edge){seen.add(edge[0]);seen.add(edge[1])}else seen.add(id)
   if(t==='addEdge')active.add(id)
   if(t==='removeEdge')active.delete(id)
   if(t==='edgeSignaled'){dirty.add(id);signals++}
   if(t==='updateEdge'||t==='edgeAligned')dirty.delete(id)
   if(t==='repairEnd'){done.add(id);if(res==='reevaluated')reruns++}
  }
  const ids=i===events.length?d.checks[part+1]:active
  const [kind,id,time,outcome]=events[i-1]||[],edge=d.edges[id],focus=edge?edge.slice(0,2):[id]
  const coords=new Map(),rows=[],lit=new Set()
  const show=k=>{if(xyz.has(k)&&(!only.checked||seen.has(k)))coords.set(k,project(xyz.get(k)))}
  for(const n of ids){
   const [a,b,t]=d.edges[n];if(a==='Here')continue
   show(a);show(b)
   if(dirty.has(n))lit.add(a)
   if(selected&&(a===selected||b===selected))rows.push('#'+n+' '+a+' '+t+' → '+b)
  }
  if(matrix)for(const [k,a,c,l,r,u,v]of leaves){
   const hit=(d.side==='A'?a:c)===d.blocks[part>>1]
   ctx.beginPath()
   for(const [x,z]of [[l,u],[r,u],[r,v],[l,v]])ctx.lineTo(...project([x,-.34,z]))
   ctx.closePath();ctx.fillStyle=done.has(k)?'#329f86':hit?'#725731':'#193a4a';ctx.fill()
   ctx.strokeStyle='#658595';ctx.lineWidth=.65;ctx.stroke()
  }
  const radius=Math.max(2,Math.min(7,(matrix?Math.min(6,69/m):5)*Math.sqrt(zoom)))
  for(const n of ids){
   const [a,b,t]=d.edges[n],p=coords.get(a),q=coords.get(b)
   if(!p||!q||selected&&a!==selected&&b!==selected)continue
   const hot=n===id||dirty.has(n)||selected
   if(!hot&&(t==='get'&&!reads.checked||t==='put'&&d.nodes[b]))continue
   const color=n===id?'#ffd37d':dirty.has(n)?'#ff70ce':t==='put'?'#47d3a6':'#61d6fc'
   ctx.strokeStyle=color;ctx.globalAlpha=hot?1:t==='force'?.65:.19;ctx.lineWidth=hot?2:1
   ctx.beginPath();ctx.moveTo(...p);ctx.lineTo(...q);ctx.stroke()
   if(hot||coords.size<160){
    const angle=Math.atan2(q[1]-p[1],q[0]-p[0])
    ctx.save();ctx.translate(...q);ctx.rotate(angle);ctx.beginPath();ctx.moveTo(-radius,0);ctx.lineTo(-radius-6,-3);ctx.lineTo(-radius-6,3);ctx.closePath()
    ctx.fillStyle=t==='force'?'#102532':color;ctx.fill();ctx.stroke();ctx.restore()
   }
  }
  ctx.globalAlpha=1;hits=[]
  for(const [k,[x,y]]of coords){
   hits.push([k,x,y]);const r=radius
   ctx.fillStyle=lit.has(k)?'#ff70ce':done.has(k)?'#65efd0':d.nodes[k]?'#70bbeb':'#a4df77'
   if(d.nodes[k]){ctx.beginPath();ctx.arc(x,y,r,0,7);ctx.fill()}else ctx.fillRect(x-r,y-r,r*2,r*2)
   if(focus.includes(k)||selected===k){ctx.strokeStyle='#ffd37d';ctx.lineWidth=2;ctx.beginPath();ctx.arc(x,y,r+4,0,7);ctx.stroke()}
  }
  ctx.font='bold 13px system-ui';ctx.fillStyle='#fff4cf';ctx.textAlign='center'
  for(const k of new Set([d.root,selected]))if(coords.has(k)){const [x,y]=coords.get(k);ctx.fillText(k,x,y-14)}
  const status=i===events.length?'Settled':i?'t'+time+' · '+kind+' · '+(edge?'#'+id+' '+edge[0]+' '+edge[2]+' → '+edge[1]:id)+' '+outcome:'Before edit'
  $('.event').textContent=i+' / '+events.length+'　'+status
  $('strong').textContent=initial.size+' sites'
  $('aside p').textContent=signals+' signals · '+reruns+' reevaluations'
  $('pre').textContent=selected?[selected,...rows].join('\n'):'Hover to identify a site. Click to inspect its actions.'
 }
 function stop(){clearInterval(timer);timer=null;all.textContent='Play all';play.textContent='Play'}
 function go(j){i=Math.max(0,Math.min(events.length,j));seek.value=i;draw()}
 function choose(j){part=j;edit.value=j;events=d.movies[j];seek.max=events.length;initial=new Set(d.checks[j].flatMap(n=>d.edges[n].slice(0,2)));go(0)}
 function start(sequence){
  if(timer)return stop()
  if(sequence)choose(0);else if(i===events.length)go(0)
  ;(sequence?all:play).textContent='Pause'
  timer=setInterval(()=>{
   if(!host.isConnected)return stop()
   if(i===events.length){if(sequence&&part+1<d.movies.length)choose(part+1);else stop()}
   else go(i+Math.ceil(events.length/95))
  },70)
 }
 play.onclick=()=>start(false);all.onclick=()=>start(true)
 edit.onchange=()=>{stop();choose(+edit.value)}
 seek.oninput=()=>{stop();go(+seek.value)}
 for(const [b,fn]of [[prev,()=>i-1],[next,()=>i+1],[end,()=>events.length],[signal,()=>events.findIndex(e=>e[0]==='edgeSignaled')+1],[repair,()=>events.findIndex(e=>e[0]==='repairBegin')+1]])b.onclick=()=>{stop();go(fn())}
 top.onclick=()=>{pitch=Math.PI/2;yaw=0;draw()};side.onclick=()=>{pitch=0;draw()}
 orbit.onclick=()=>{yaw=-.38;pitch=matrix?.57:.35;zoom=1;pan=[0,0];reset();draw()}
 function magnify(f){zoom=Math.max(.25,Math.min(16,zoom*f));draw()}
 plus.onclick=()=>magnify(1.25);minus.onclick=()=>magnify(.8)
 clear.onclick=()=>{selected='';draw()};only.onchange=reads.onchange=draw
 canvas.onwheel=e=>{e.preventDefault();magnify(Math.exp(-e.deltaY*.001))}
 const pick=e=>hits.findLast(([,x,y])=>Math.hypot(e.offsetX-x,e.offsetY-y)<9)?.[0]||''
 canvas.onpointerdown=e=>{drag=[e.clientX,e.clientY,yaw,pitch];canvas.setPointerCapture(e.pointerId)}
 canvas.onpointermove=e=>{
  if(!drag){canvas.title=pick(e);return}
  yaw=drag[2]+(e.clientX-drag[0])*.007;pitch=Math.min(Math.PI/2,Math.max(-1.57,drag[3]+(e.clientY-drag[1])*.007));draw()
 }
 canvas.onpointerup=e=>{if(drag&&Math.hypot(e.clientX-drag[0],e.clientY-drag[1])<4){selected=pick(e);draw()}drag=null}
 canvas.onpointercancel=()=>drag=null
 choose(0)
 const observer=new ResizeObserver(()=>host.isConnected?draw():observer.disconnect())
 observer.observe(canvas)
}
