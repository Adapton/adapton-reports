import {Vector3} from '../023/vendor/three.module.min.js';
import {layout,num,region} from './layout.js';
const $=id=>document.getElementById(id),svg=$('world'),args=new URLSearchParams(location.search),small=args.has('embed');
const tabs={quad:'Quadtree',hull:'QuickHull',reverse:'Reversal',sort:'mergeSort',general:'General',bespoke:'Bespoke'};
const instructions={
 quad:'Green output cells sit above their own regions. Blue publication thunks sit beside them. Diamonds mark the points that determine subdivision. Compare 24 and 128 at the same point ID.',
 hull:'All 128 points lie on a circle. The call tree allocates a cons cell and tail for each pivot. Follow the list up into the output tree. The direct pivot list is the fine-grained teaching variant from Report 23.',
 reverse:'Follow the source list through conversion and recursive reversal, then through the append thunks to the output tree. The edit omits occurrence 6.',
 sort:'The handle for slot 2 replaces 17,271 with 20,000. Balanced forks and a sticky separator preserve the original cut. The output tree drops the marker. Restore writes the original key back.',
 general:'The level tree sits below the program. Each step reads a source chunk and publishes a trie version above it. Lavender edges are projected reads.',
 bespoke:'The same input tree and checks use direct exports above the text. There are no intermediate trie cells.'
};
let mode=args.get('scene')||'quad',size=128,point=1,d,model,part=0,index=0,timer,selected='',frames,az,tilt,zoom,pan,drag,token=0;
const cache=new Map();
function fetchRun(name){
 if(!cache.has(name))cache.set(name,fetch(name+'.json').then(r=>r.json()));
 return cache.get(name)
}
const pressed=(id,b)=>$(id).setAttribute('aria-pressed',b);
const incident=(d,ids)=>new Set(ids.flatMap(i=>d.edges[i].slice(0,2)));
function analyze(d,part){
 const before=incident(d,d.checkpoints[part]),after=incident(d,d.checkpoints[part+1]);
 const visited=new Set(),clean=new Set(),dirty=new Set(),repair=new Set(),stack=[],rows=[];
 const active=new Set(d.checkpoints[part]),changes=new Set(d.changes[part]);
 let signals=0,reruns=0;
 function save(type='',key='',time='',outcome=''){
  const e=d.edges[key];
  rows.push({type,key,time,outcome,focus:e?e.slice(0,2):[key],signals,reruns,depth:stack.length,
   actions:[...active],repair:new Set(repair),dirty:new Set(dirty),visited:new Set(visited)})
 }
 save();
 for(const [t,id,tm,outcome]of d.movies[part]){
  const e=d.edges[id];
  if(e){visited.add(e[0]);visited.add(e[1])}else visited.add(id);
  if(t==='addEdge'&&e[0]!=='Here')active.add(id);
  if(t==='removeEdge')active.delete(id);
  if(t==='edgeSignaled'){signals++;dirty.add(id)}
  if((t==='edgeAligned'||t==='updateEdge')&&dirty.delete(id))clean.add(id);
  if(t==='forceBegin')stack.push(id);
  if(t==='forceEnd'&&stack.pop()!==id)throw Error('force order');
  if(t==='repairBegin')repair.add(id);
  if(t==='repairEnd'){repair.delete(id);if(outcome==='reevaluated')reruns++}
  save(t,id,tm,outcome)
 }
 if(stack.length||repair.size)throw Error('unfinished repair');
 const fresh=new Set(d.movies[part].filter(e=>e[0]==='addEdge').map(e=>e[1]));
 active.clear();d.checkpoints[part+1].forEach(i=>active.add(i));dirty.clear();save();
 return {rows,before,after,visited,clean,fresh,changes}
}
function stop(){clearInterval(timer);timer=null;$('play').textContent='Play'}
function seek(i){index=Math.max(0,Math.min(i,frames.rows.length-1));$('seek').value=index;draw();if(index===frames.rows.length-1)stop()}
function choose(p,last=false){
 stop();part=p;frames=analyze(d,p);$('seek').max=frames.rows.length-1;
 pressed('remove',p===0);pressed('restore',p===1);$('start').textContent=p?'After removal':'Initial';
 if(mode==='sort'&&p)$('start').textContent='After replacement';
 seek(last?Infinity:0)
}
function reset(){az=small?-1.12:d.program?-.52:-.31;tilt=small?.43:d.program?.64:.31;zoom=1;pan=[0,0]}
async function load(last=false){
 stop();const turn=++token;
 const key=mode==='quad'?'quad'+size+'-'+point:mode+(small?'9':'');
 const next=await fetchRun(key);
 if(turn!==token)return;
 d=next;selected='';model=layout(d,mode);
 $('stage').dataset.dcgLegend='gallery-'+mode;
 $('data').href=key+'.json';
 $('options').hidden=mode!=='quad';
 $('size').value=size;$('point').value=point;
 $('remove').textContent=mode==='sort'?'Replace':d.program?'Remove L'+(d.point+1):'Remove';
 $('title').textContent=tabs[mode]+' · '+(d.size||d.program?.length||128);
 $('note').textContent=instructions[mode]+(d.program?' The edit removes L'+(d.point+1)+'. Use Top to read the text alone.':'');
 $('layers').innerHTML=[...model.layers].map(g=>'<label><input checked type="checkbox" value="'+g+'"> '+g+'</label>').join('');
 $('layers').onchange=draw;
 for(const btn of $('tabs').children)btn.setAttribute('aria-pressed',btn.dataset.mode===mode);
 reset();choose(part,last);
}
function draw(){
 if(!frames)return;
 const f=frames.rows[index],last=index===frames.rows.length-1;
 const {before,after,clean,fresh,changes}=frames;
 const touched=[...before].filter(k=>f.visited.has(k)).length,quiet=before.size-touched;
 const state=part+(last?1:0),links=d.links?.[state]||{};
 const W=svg.clientWidth,H=svg.clientHeight;
 if(!W||!H)return;
 svg.setAttribute('viewBox','0 0 '+W+' '+H);
 const scope=!!d.program,spatial=mode==='quad'||mode==='hull',flat=tilt===Math.PI/2;
 const origin=spatial?120:25;
 const scale=Math.min((W-42)/(scope&&small?630:mode==='quad'?930:1180),(H-60)/(small?810:scope?970:spatial?1190:850))*zoom;
 const project=([x,y,z])=>{
  const p=new Vector3(x,y-origin,z).applyAxisAngle(new Vector3(0,1,0),az).applyAxisAngle(new Vector3(1,0,0),tilt);
  return [W/2+pan[0]+p.x*scale,H/2+pan[1]-p.y*scale,p.z]
 };
 const hidden=new Set([...$('layers').querySelectorAll('input:not(:checked)')].map(x=>x.value));
 const coords=new Map(),visible=new Set([...before,...after,...f.focus,...incident(d,f.actions)]);
 for(const k of visible){
  const v=model.pos.get(k);if(!v||hidden.has(v.g)||($('only').checked&&!f.visited.has(k))||(flat&&scope))continue;
  if(!last&&!before.has(k)&&!f.visited.has(k))continue;
  coords.set(k,project(v.p))
 }
 let base='',structure='',actions='',front='',nodes='',labels='';
 const guides=$('guides').checked;
 const xy=p=>p[0].toFixed(1)+','+p[1].toFixed(1);
 const line=(a,b,c,w=1,dash='')=>'<path d="M'+xy(a)+'L'+xy(b)+'" stroke="'+c+'" stroke-width="'+w+'" stroke-dasharray="'+dash+'"/>';
 const poly=(corners,c,stroke)=>'<polygon points="'+corners.map(p=>xy(project(p))).join(' ')+'" fill="'+c+'" stroke="'+stroke+'"/>';
 const text=(p,s,c='#efffff')=>'<text x="'+p[0]+'" y="'+(p[1]-9)+'" text-anchor="middle" font-size="12" style="fill:'+c+'">'+s+'</text>';
 const domain=model.plane.map(project);
 const gone=part===0?index>0:index===0;
 if(mode==='quad'){
  base+=poly([[-300,0,-300],[300,0,-300],[300,0,300],[-300,0,300]],'#0b1c2b','#66889a');
  for(const [k,cs]of Object.entries(links)){
   if(k.startsWith('Q')&&cs.length===1){
    const [x,z,w]=region(k.slice(1)),r=w/2;
    const ids=cs[0].split(',').map(Number);
    base+=poly([[x-r,0,z-r],[x+r,0,z-r],[x+r,0,z+r],[x-r,0,z+r]],['#1d4154','#234555','#353a58','#244946'][+k[1]],ids.includes(point)?'#ffce75':'#93bdca')
   }
   if(guides&&cs.length===1&&coords.has(k))for(const id of cs[0].split(',').map(Number))
    structure+=line(coords.get(k),domain[id],id===point?'#ffcc76':'#86bbd338',id===point?1.8:.7,k[0]==='Q'?'3 4':'');
  }
 }
 if(mode==='hull'){
  const order=d.orders[state];
  for(let j=1;j<order.length;j++){
   base+=line(domain[order[j-1]],domain[order[j]],'#ffca75',1.7);
   const a='tail-'+order[j-1],b='cons-'+(j===128-state%2?'close':order[j]);
   if(coords.has(a)&&coords.has(b))structure+=line(coords.get(a),coords.get(b),'#a3c7db')
  }
  if(guides)for(const [k,v]of Object.entries(links))if(k.startsWith('input-')&&coords.has(k))
   for(const i of v[0].split(','))structure+=line(coords.get(k),domain[i],'#81adcb39')
 }
 if(spatial)domain.forEach(([x,y],id)=>{
   const picked=id===(mode==='quad'?point:6),mark=d.points[id][2],r=picked?6:mode==='quad'?3:2.4;
   base+='<circle cx="'+x+'" cy="'+y+'" r="'+r+'" fill="'+(gone&&picked?'none':'#ffc26a')+'" stroke="'+(picked?'#ff9e57':'#172e36')+'"/>';
   if(mark)base+='<path d="M'+x+' '+(y-6)+'l6 6 -6 6 -6 -6Z" fill="none" stroke="white"/>';
   if(picked)labels+=text([x,y],id,'#ffc965')
 });
 if(scope){
  const width=small?380:946,h=small?520:592;
  base+=poly([[-width/2,0,-h/2],[width/2,0,-h/2],[width/2,0,h/2],[-width/2,0,h/2]],'#0c202bf0','#6491a4');
  const env=[],sourceKeys=Object.keys(d.nodes).filter(k=>k.startsWith('src')).sort((a,b)=>num(a)-num(b));
  let j=0;
  d.program.forEach(([key,op],i)=>{
   const [x,,z]=model.plane[i],p=project([x-(small?160:107),0,z]);
   const name=small?'x':'x'+key,omit=gone&&i===d.point;
   const target=env[key],bad=!op&&target<0;
   const body=omit?'· removed':op?'let '+name+' = '+(op===2?'true':small&&i===2?'1':small&&i===7?'2':'0'):name+' + 1  → L'+Math.abs(target)+(bad?' error':' Int');
   const px=small?21:12;
   const a=project([x-(small?160:107)+px,0,z]),b=project([x-(small?160:107),0,z+px]);
   base+='<text transform="matrix('+[(a[0]-p[0])/px,(a[1]-p[1])/px,(b[0]-p[0])/px,(b[1]-p[1])/px,p[0],p[1]].join(' ')+')" font-size="'+px+'" style="stroke:none;fill:'+(i===d.point?'#ffcc76':bad?'#ff9a82':'#dceff6')+'">'+(i+1)+'  '+body+'</text>';
   if(!omit&&op)env[key]=(i+1)*(op===1?1:-1);
   while(j+1<sourceKeys.length&&num(sourceKeys[j+1])<=i+1)j++;
   const c=coords.get(sourceKeys[j]);if(c&&guides)structure+=line(c,p,'#9cc7e055');
  })
 }
 for(const [k,cs]of [...Object.entries(links),...model.guides.map(([a,b])=>[a,[b]])]){
  if(!coords.has(k))continue;
  for(const c of cs)if(coords.has(c))structure+=line(coords.get(k),coords.get(c),'#90d889b5',1.45)
 }
 const radius=Math.max(2.5,Math.min(10,(small?8:before.size>400?3.7:5)*Math.sqrt(zoom)));
 const ids=f.actions;
 for(let i=0;i<ids.length;i++){
  const id=ids[i],[a,b,t,proj]=d.edges[id],n=ids[i+1],next=d.edges[n],p=coords.get(a),q=coords.get(b);
  if(!p||!q)continue;
  const status=id=>last?(fresh.has(id)?'new':clean.has(id)?'clean':''):f.dirty.has(id)?'signal':id===f.key?'hot':'';
  const st=status(id),pair=t==='put'&&next?.[0]===a&&next[1]===b&&next[2]==='force'&&status(n)===st;
  if(pair)i++;
  const sel=selected&&(a===selected||b===selected);
  if(!sel&&!st&&!pair&&t!=='force'&&!$('all').checked&&!(scope&&small))continue;
  const c=({new:'#8be78e',clean:'#5edaff',signal:'#f06ecb',hot:'#8affec'})[st]||(t==='put'&&!pair?'#22bc99':proj?'#dcadff':'#35c5e8');
  const dx=q[0]-p[0],dy=q[1]-p[1],len=Math.hypot(dx,dy)-radius;
  if(len<2)continue;
  const tip=(l,open)=>'<path d="M'+l+' 0l-5 -2.8v5.6Z" stroke="'+c+'" fill="'+(open?'#142938':c)+'"/>';
  let s='<g transform="translate('+xy(p)+') rotate('+(Math.atan2(dy,dx)*180/Math.PI)+')" opacity="'+(st||sel?1:last?.12:pair?.68:t==='force'?.4:.25)+'">';
  s+=line([0,0],[len,0],c,st||sel?2.6:pair?2:1,st==='clean'?'4 3':'');
  if(pair&&!st)s+=line([0,0],[len,0],'#27b494',1);
  if(len>11)s+=tip(len,pair||t==='force')+(pair||t==='put'?tip(len-6,false):'');
  s+='</g>';if(st||sel)front+=s;else actions+=s
 }
 for(const [k,[x,y]]of [...coords].sort((a,b)=>a[1][2]-b[1][2])){
  const v=model.pos.get(k),thunk=d.nodes[k],hot=f.focus.includes(k),sel=selected===k;
  const c=last&&!f.visited.has(k)?'#587688':thunk?'#5aafd8':'#83c85a',r=radius;
  const ring=(extra,color)=>'<circle r="'+(r+extra)+'" fill="none" stroke="'+color+'" stroke-width="2"/>';
  nodes+='<g data-k="'+k+'" transform="translate('+x+' '+y+')" opacity="'+(last&&!after.has(k)?.5:1)+'"><title>'+k+'</title><circle r="'+(r+3)+'" fill="transparent"/>'+
  (thunk?'<circle r="'+r+'" fill="'+c+'"/>':'<rect x="'+(-r)+'" y="'+(-r)+'" width="'+(2*r)+'" height="'+(2*r)+'" fill="'+c+'"/>')+
  (last&&f.visited.has(k)&&after.has(k)&&before.has(k)?ring(2,changes.has(k)?'#ff9865':'#cf9aff'):'')+
  (f.repair.has(k)?ring(3,'#ffbd67'):'')+(hot?ring(6,'#8affec'):'')+(sel?ring(9,'white'):'')+'</g>';
  if(sel||hot||model.labels.has(k))labels+=text([x,y],sel||hot?k:model.labels.get(k));
  if(last&&after.has(k)!==before.has(k))labels+=text([x+7,y+3],after.has(k)?'+':'−','#ffcc76')
 }
 svg.innerHTML=base+structure+actions+front+nodes+labels;
 $('frame').textContent=index+' / '+(frames.rows.length-1);
 $('fill').style.width=100*quiet/before.size+'%';
 $('ratio').textContent=Math.round(100*quiet/before.size)+'% untouched';
 $('read').textContent=quiet+' of '+before.size+' initial sites';
 $('stats').textContent=f.signals+' signals · '+f.reruns+' reruns';
 const describe=id=>{const [a,b,t,p]=d.edges[id];return '#'+id+' '+a+' → '+b+' '+t+(p?' '+p:'')};
 $('event').textContent=last?'Settled · stack empty · '+f.actions.filter(i=>clean.has(i)).length+' cleaned edges · '+f.actions.filter(i=>fresh.has(i)).length+' new edges':index?'t'+f.time+' '+f.type+' · '+(d.edges[f.key]?describe(f.key):f.key)+' '+f.outcome+' · stack '+f.depth:'Before edit · '+before.size+' sites';
 $('info').textContent=selected?selected+'\n'+f.actions.filter(i=>d.edges[i].slice(0,2).includes(selected)).map(describe).join('\n'):'Select a cell or thunk to inspect its actions.'
}
if(small)document.body.classList.add('embedded')
if(!Object.hasOwn(tabs,mode)||small&&!['general','bespoke'].includes(mode))mode=small?'general':'quad'
for(const [key,name]of Object.entries(tabs)){
 if(small&&!['general','bespoke'].includes(key))continue
 const b=document.createElement('button');b.dataset.mode=key;b.textContent=name
 b.onclick=()=>{mode=key;part=0;load()};$('tabs').append(b)
}
$('options').innerHTML='<select id="size" aria-label="Input size"><option value="24">24 points</option><option value="128">128 points</option></select> <select id="point" aria-label="Point">'+[1,13,23].map(x=>'<option value="'+x+'">Point '+x+'</option>').join('')+'</select>'
$('point').onchange=$('size').onchange=()=>{point=+$('point').value;size=+$('size').value;load()}
$('play').onclick=()=>{
 if(timer)return stop()
 if(index===frames.rows.length-1)seek(0)
 $('play').textContent='Pause';timer=setInterval(()=>seek(index+Number($('speed').value)),70)
}
for(const [id,get]of Object.entries({prev:()=>index-1,next:()=>index+1,start:()=>0,end:()=>Infinity,signal:()=>frames.rows.findIndex(f=>f.type==='edgeSignaled'),repair:()=>frames.rows.findIndex(f=>f.type==='repairBegin')})){
 $(id).onclick=()=>{stop();seek(get())}
}
$('remove').onclick=()=>choose(0);$('restore').onclick=()=>choose(1)
$('seek').oninput=()=>{stop();seek(+$('seek').value)}
for(const id of ['guides','all','only'])$(id).onchange=draw
$('clear').onclick=()=>{selected='';draw()}
$('reset').onclick=()=>{reset();draw()}
$('top').onclick=()=>{reset();tilt=Math.PI/2;az=0;zoom=small?1.44:d.program?1.15:1.45;draw()}
$('side').onclick=()=>{reset();tilt=0;az=1.52;draw()}
function magnify(z){zoom=Math.min(7,Math.max(.25,zoom*z));draw()}
$('zoomOut').onclick=()=>magnify(.8);$('zoomIn').onclick=()=>magnify(1.25)
$('fit').onclick=()=>{
 reset();draw()
 const points=[...svg.querySelectorAll('[data-k]')].filter(n=>frames.visited.has(n.dataset.k)).map(n=>n.transform.baseVal[0].matrix)
 if(!points.length)return
 const W=svg.clientWidth,H=svg.clientHeight
 const bounds=k=>[Math.min(...points.map(p=>p[k])),Math.max(...points.map(p=>p[k]))]
 const [l,r]=bounds('e'),[t,b]=bounds('f')
 zoom=Math.min(4,(W-60)/(r-l||1),(H-60)/(b-t||1));pan=[(W-l-r)*zoom/2,(H-t-b)*zoom/2];draw()
}
svg.onwheel=e=>{e.preventDefault();magnify(Math.exp(-e.deltaY*.001))}
svg.onpointerdown=e=>{drag={x:e.clientX,y:e.clientY,a:az,t:tilt,p:pan,k:e.target.closest('[data-k]')?.dataset.k};svg.setPointerCapture(e.pointerId)}
svg.onpointermove=e=>{
 if(!drag)return
 const x=e.clientX-drag.x,y=e.clientY-drag.y
 if(Math.hypot(x,y)<4)return
 drag.moved=true
 if(e.shiftKey)pan=[drag.p[0]+x,drag.p[1]+y]
 else{az=drag.a+x*.006;tilt=Math.min(1.56,Math.max(-1.56,drag.t+y*.006))}
 draw()
}
svg.onpointerup=()=>{if(drag&&!drag.moved){selected=drag.k||'';draw()}drag=null}
svg.onpointercancel=()=>drag=null
window.addEventListener('resize',draw)
await load()
if(!small)for(const id of [1,13,23])for(const n of [24,128]){
 const r=await fetchRun('quad'+n+'-'+id),f=analyze(r,0),last=f.rows.at(-1)
 const buckets=i=>Object.entries(r.links[i]).filter(([k,v])=>k.startsWith('Q')&&v.length===1).length
 const tr=$('compare').insertRow()
 tr.innerHTML='<td><a href="#gallery">'+id+'</a></td>'+[n,buckets(0)+' → '+buckets(1),[...f.before].filter(k=>!f.visited.has(k)).length+' / '+f.before.size,last.signals,last.reruns].map(t=>'<td>'+t+'</td>').join('')
 tr.querySelector('a').onclick=()=>{mode='quad';size=n;point=id;part=0;load(true)}
}
