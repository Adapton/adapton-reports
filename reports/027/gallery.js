import {hullSpace} from './hull-space.js'
import {liftControl} from '../hull-lift.js'
import {scopeControls,navigation} from '../dcg-controls.js';
import {Vector3} from '../023/vendor/three.module.min.js';
import {layout,num,region} from './layout.js?lift=1';
const $=id=>document.getElementById(id),svg=$('world'),args=new URLSearchParams(location.search),small=args.has('embed'),factor=Number(args.get('scale')),inline=small||!!factor;
const tabs={quad:'Quadtree',hull:'QuickHull',reverse:'Reversal',sort:'mergeSort',general:'General',bespoke:'Bespoke'};
const instructions={
 quad:'Green output cells sit above their own regions. Blue publication thunks sit beside them. Diamonds mark the points that determine subdivision. Compare 24 and 128 at the same point ID.',
 hull:'All 128 points lie on a circle. The call tree allocates a cons cell and tail for each pivot. Follow the list up into the output tree. The direct pivot list is the fine-grained teaching variant from Report 23.',
 reverse:'Follow the source list through conversion and recursive reversal, then through the append thunks to the output tree. The edit omits occurrence 6.',
 sort:'The handle for slot 2 replaces 17,271 with 20,000. Balanced forks and a sticky separator preserve the original cut. The output tree drops the marker. Restore writes the original key back.',
 general:'The level tree sits below the program. Each step reads a source chunk and publishes a trie version above it. Lavender edges are projected reads.',
 bespoke:'The same input tree and checks use direct exports above the text. There are no intermediate trie cells.'
};
let lines=Number(args.get('lines'))||9,pair=Number(args.get('pair'))||0,cycling=false,advance,scopeMenu
let mode=args.get('scene')||'quad',size=128,point=factor?13:1,d,model,part=0,index=0,timer,selected='',frames,az,tilt,zoom,pan,drag,token=0;
const cache=new Map();
let lift=1,spaces,hover='',motion,progress=1
const controls=liftControl($('reset').parentNode,v=>{lift=v;draw()})
function moveAnchors(){
 cancelAnimationFrame(motion)
 const start=performance.now()
 function tick(t){
  progress=Math.max(0,Math.min(1,(t-start)/410))
  draw()
  if(progress<1)motion=requestAnimationFrame(tick)
 }
 tick(start)
}
async function packed(key){
 const parts=(await fetchRun('larger/index'))[key]
 if(!parts)throw Error('Unknown recording '+key)
 const b64=(await Promise.all(Array.from({length:parts},(_,i)=>fetch('larger/'+key+'.'+i+'.txt').then(r=>r.text())))).join('')
 const stream=new Blob([Uint8Array.from(atob(b64),c=>c.charCodeAt(0))]).stream().pipeThrough(new DecompressionStream('gzip'))
 return new Response(stream).json()
}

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
 let signals=0,reruns=0,actions;
 function save(type='',key='',time='',outcome=''){
  const e=d.edges[key];
  if(!actions||type==="addEdge"||type==="removeEdge"||!type)actions=[...active];
  rows.push({type,key,time,outcome,focus:e?e.slice(0,2):[key],signals,reruns,depth:stack.length,
   actions,repair:new Set(repair),dirty:new Set(dirty),visited:new Set(visited)})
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
function stop(){clearTimeout(advance);cycling=false;if($('cycle'))$('cycle').textContent='Play all pairs';clearInterval(timer);timer=null;$('play').textContent='Play'}
function seek(i){const prev=index;index=Math.max(0,Math.min(i,frames.rows.length-1));$('seek').value=index;
 if(spaces&&prev<frames.split&&index>=frames.split)moveAnchors()
 else draw();if(index===frames.rows.length-1){
 clearInterval(timer);timer=null
 if(cycling&&part+1<d.movies.length)advance=setTimeout(()=>{choose(part+1);startPlay(true)},650)
 else stop()
}}
function choose(p,last=false){
 stop();part=p;frames=analyze(d,p);
 if(spaces){
  index=0;cancelAnimationFrame(motion);progress=1
  const target=spaces[p+1].pivots
  frames.split=frames.rows.findIndex(f=>{
   const [a,b]=d.edges[f.key]||[]
   return f.type==='addEdge'&&target.has(a)&&b==='cons-'+target.get(a)&&target.get(a)!==spaces[p].pivots.get(a)
  })
  if(frames.split<0)frames.split=frames.rows.length-1
 }$('seek').max=frames.rows.length-1;
 if(small){
  pair=Math.floor(p/2);d.point=d.edits[pair]-1
  $('pair').value=pair
  $('remove').textContent='Remove L'+(d.point+1)
  $('restore').textContent='Restore L'+(d.point+1)
  $('note').textContent=instructions[mode]+' Pair '+(pair+1)+' of '+d.edits.length+' · L'+(d.point+1)+'. Use Top to read the text alone.'
  selected=''
 }
 pressed('remove',p%2===0);pressed('restore',p%2===1);$('start').textContent=p%2?'After removal':'Initial';
 if(mode==='sort'&&p)$('start').textContent='After replacement';
 seek(last?Infinity:0)
}
function reset(){resetPan();az=small&&lines===9?-1.12:d.program?-.52:-.31;tilt=small?.43:d.program?.64:.31;zoom=1;pan=[0,0]}
async function load(last=false){
 stop();const turn=++token;
 const big=factor||(!small&&size>128)
 const key=small?'../026/replays/3d-'+mode+'-'+lines:big?(mode==='quad'?'quad-'+point:mode)+'-'+(factor?24*factor:size):mode==='quad'?'quad'+size+'-'+point:mode;
 const next=await (big?packed(key):fetchRun(key));
 if(small){next.point=next.edits[pair]-1}

 if(turn!==token)return;
 d=next;selected='';hover='';model=layout(d,mode);
 cancelAnimationFrame(motion)
 spaces=mode==='hull'?d.checkpoints.map((_,i)=>hullSpace(d,model.plane,i)):null
 controls.hidden=!spaces
 controls.style.display=spaces?'flex':'none'
 $('reset').textContent=spaces?'Orbit view':'Oblique'
 $('stage').dataset.dcgLegend='gallery-'+mode;
 $('data').href=big?'larger/index.json':key+'.json';
 if(small)scopeMenu(lines,d.edits,pair)
 $('options').hidden=inline;
 $('point').hidden=mode!=='quad';
 $('size').options[0].hidden=mode!=='quad';
 $('size').value=size;$('point').value=point;
 $('remove').textContent=mode==='sort'?'Replace':d.program?'Remove L'+(d.point+1):'Remove';
 $('title').textContent=tabs[mode]+' · '+(d.length||d.size||d.program?.length||128);
 $('note').textContent=instructions[mode]+(d.program?' The edit removes L'+(d.point+1)+'. Use Top to read the text alone.':'');
 $('layers').innerHTML=[...model.layers].map(g=>'<label><input checked type="checkbox" value="'+g+'"> '+g+'</label>').join('');
 $('layers').onchange=draw;
 for(const btn of $('tabs').querySelectorAll('[data-mode]'))btn.setAttribute('aria-pressed',btn.dataset.mode===mode);
 if(!small){
  $('note').textContent=(mode==='quad'?'Guarded, fused construction · point '+point+'.':mode==='hull'?'Point 6 leaves and returns. Hover over a point or call to see its split. Gold dashes connect each pivot to its column. Lift raises the calls by depth.':mode==='sort'?'Balanced, sticky mergeSort · replace a separator key, then restore it.':instructions[mode])+' K2 teaching replay. '+(factor?'The original 1× controls and text refer to the smaller fixture.':'')
 }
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
 const origin=spaces?160*lift:spatial?120:25;
 const changed=spaces&&index>=frames.split
 const first=spaces?.[part],second=spaces?.[part+1],current=changed?second:first
 const pivots=current?.pivots
 const track=hover||selected
 const anchor=k=>pivots?.get(k)??(/^(point |cons-|tail-)(\d+|close)$/.test(k)?num(k):undefined)
 const pick=spaces?(anchor(track)??6):undefined
 const factorScope=scope&&!small?Math.max(1,Math.sqrt(d.program.length/128)):1;
 const scale=Math.min((W-42)/(small&&lines<=18?720:mode==='quad'?930:1210),(H-60)/(small&&lines<=18?875:scope?1100:spatial?1190:850))*zoom/factorScope;
 const project=([x,y,z])=>{
  const p=new Vector3(x,y-origin,z).applyAxisAngle(new Vector3(0,1,0),az).applyAxisAngle(new Vector3(1,0,0),tilt);
  return [W/2+pan[0]+p.x*scale,H/2+pan[1]-p.y*scale,p.z]
 };
 const hidden=new Set([...$('layers').querySelectorAll('input:not(:checked)')].map(x=>x.value));
 const coords=new Map(),visible=new Set([...before,...after,...f.focus,...incident(d,f.actions)]);
 for(const k of visible){
  const v=model.pos.get(k);if(!v||hidden.has(v.g)||($('only').checked&&!f.visited.has(k))||(flat&&scope))continue;
  if(!last&&!before.has(k)&&!f.visited.has(k))continue;
  if(!spaces){coords.set(k,project(v.p));continue}
  const a=first.pos.get(k)||second.pos.get(k),b=second.pos.get(k)||a
  if(!a)continue
  const [x,y,z]=changed?a.map((u,i)=>u+(b[i]-u)*progress):a
  coords.set(k,project([x,y*lift,z]))
 }
 let base='',structure='',actions='',front='',nodes='',labels='';
 const guides=$('guides').checked;
 const xy=p=>p[0].toFixed(1)+','+p[1].toFixed(1);
 const line=(a,b,c,w=1,dash='')=>'<path d="M'+xy(a)+'L'+xy(b)+'" stroke="'+c+'" stroke-width="'+w+'" stroke-dasharray="'+dash+'"/>';
 const poly=(corners,c,stroke)=>'<polygon points="'+corners.map(p=>xy(project(p))).join(' ')+'" fill="'+c+'" stroke="'+stroke+'"/>';
 const text=(p,s,c='#efffff')=>'<text x="'+p[0]+'" y="'+(p[1]-9)+'" text-anchor="middle" font-size="12" style="fill:'+c+'">'+s+'</text>';
 const domain=model.plane.map(project);
 const gone=part%2===0?index>0:index===0;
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
  const order=d.orders[part+Number(changed)];
  for(const [k,i]of pivots){
   const hot=i===pick
   if(hot){
    const [,a,b]=k.split('-')
    base+=poly([a,i,b].map(j=>model.plane[j]),'#ffbe413d','#ffca75')
   }
   if(guides||hot){
    const end=coords.get('tail-'+i)||coords.get(k)
    if(end)structure+=line(domain[i],end,hot?'#ffca75':'#ffca7545',hot?2:1,'4 5')
   }
  }
  for(let j=1;j<order.length;j++){
   base+=line(domain[order[j-1]],domain[order[j]],'#ffca75',1.7);
   const a='tail-'+order[j-1],b='cons-'+(j===order.length-1?'close':order[j]);
   if(coords.has(a)&&coords.has(b))structure+=line(coords.get(a),coords.get(b),'#a3c7db')
  }
  if(guides)for(const [k,v]of Object.entries(links))if(k.startsWith('input-')&&coords.has(k))
   for(const i of v[0].split(','))structure+=line(coords.get(k),domain[i],'#81adcb39')
 }
 if(spatial)domain.forEach(([x,y],id)=>{
   const picked=id===(mode==='quad'?point:6),mark=d.points[id][2],r=picked?6:mode==='quad'?3:2.4;
   if(spaces&&id===pick)labels+='<circle pointer-events="none" cx="'+x+'" cy="'+y+'" r="9" stroke="#ffca75" fill="none" stroke-width="2"/>'
   base+='<circle '+(spaces?'data-k="point '+id+'" ':'')+'cx="'+x+'" cy="'+y+'" r="'+r+'" fill="'+(gone&&picked?'none':'#ffc26a')+'" stroke="'+(picked?'#ff9e57':'#172e36')+'"/>';
   if(mark)base+='<path d="M'+x+' '+(y-6)+'l6 6 -6 6 -6 -6Z" fill="none" stroke="white"/>';
   if(picked)labels+=text([x,y],id,'#ffc965')
 });
 if(scope){
  const width=Math.max(...model.plane.map(p=>p[0]))*2+(small&&lines===9?380:235),h=Math.max(...model.plane.map(p=>p[2]))*2+48;
  base+=poly([[-width/2,0,-h/2],[width/2,0,-h/2],[width/2,0,h/2],[-width/2,0,h/2]],'#0c202bf0','#6491a4');
  const env=[],sourceKeys=Object.keys(d.nodes).filter(k=>k.startsWith('src')).sort((a,b)=>num(a)-num(b));
  let j=0;
  d.program.forEach(([key,op],i)=>{
   const [x,,z]=model.plane[i],p=project([x-(small&&lines===9?160:107),0,z]);
   const name=small?'x':'x'+key,omit=gone&&i===d.point;
   const target=env[key],bad=!op&&target<0;
   const body=omit?'· removed':op?'let '+name+' = '+(op===2?'true':small&&i%9===2?'1':small&&i%9===7?'2':'0'):name+' + 1  → L'+Math.abs(target)+(bad?' error':' Int');
   const px=small&&lines===9?21:small?15:12;
   const a=project([x-(small&&lines===9?160:107)+px,0,z]),b=project([x-(small&&lines===9?160:107),0,z+px]);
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
 const radius=Math.max(2.5,Math.min(10,(small&&lines===9?8:before.size>1200?2.6:before.size>400?3.7:5)*Math.sqrt(zoom)));
 const ids=f.actions;
 for(let i=0;i<ids.length;i++){
  const id=ids[i],[a,b,t,proj]=d.edges[id],n=ids[i+1],next=d.edges[n],p=coords.get(a),q=coords.get(b);
  if(!p||!q)continue;
  const status=id=>last?(fresh.has(id)?'new':clean.has(id)?'clean':''):f.dirty.has(id)?'signal':id===f.key?'hot':'';
  const st=status(id),pair=t==='put'&&next?.[0]===a&&next[1]===b&&next[2]==='force'&&status(n)===st;
  if(pair)i++;
  const sel=selected&&(a===selected||b===selected);
  if(!sel&&!st&&!pair&&t!=='force'&&!$('all').checked&&!(scope&&small&&lines<=18))continue;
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
  if(spaces&&anchor(k)===pick)labels+='<circle pointer-events="none" cx="'+x+'" cy="'+y+'" r="'+(r+4)+'" stroke="#ffca75" fill="none" stroke-width="2"/>'
  if(sel||hot||model.labels.has(k))labels+=text([x,y],sel||hot?k:model.labels.get(k));
  if(last&&after.has(k)!==before.has(k))labels+=text([x+7,y+3],after.has(k)?'+':'−','#ffcc76')
 }
 if(spaces&&track&&anchor(track)!==undefined)labels+=text(domain[pick],'P'+pick,'#ffcd78')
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
if(inline)document.body.classList.add('embedded')
if(!Object.hasOwn(tabs,mode)||small&&!['general','bespoke'].includes(mode))mode=small?'general':'quad'
for(const [key,name]of Object.entries(tabs)){
 if(factor&&key!==mode)continue
 if(small&&!['general','bespoke'].includes(key))continue
 const b=document.createElement('button');b.dataset.mode=key;b.textContent=name
 b.onclick=()=>{mode=key;if(size===24&&key!=='quad')size=128;part=2*pair;load()};$('tabs').append(b)
}
$('options').innerHTML='<select id="size" aria-label="Input size"><option value="24">24 points</option><option value="128">128 · 1×</option><option value="256">256 · 2×</option><option value="512">512 · 4×</option><option value="1024">1,024 · 8×</option></select> <select id="point" aria-label="Point">'+[1,13,23].map(x=>'<option value="'+x+'">Point '+x+'</option>').join('')+'</select>'
$('point').onchange=$('size').onchange=()=>{point=+$('point').value;size=+$('size').value;load()}
if(small)scopeMenu=scopeControls($('tabs'),n=>{lines=n;pair=0;part=0;load()},i=>choose(2*i))
if(small)$('cycle').onclick=()=>{if(cycling)return stop();choose(0);startPlay(true)}
$('play').onclick=()=>{if(timer||cycling)return stop();startPlay(false)}
function startPlay(all){
 cycling=all
 if(all)$('cycle').textContent='Stop sequence'
 if(index===frames.rows.length-1)seek(0)
 $('play').textContent='Pause';timer=setInterval(()=>seek(index+Number($('speed').value)),70)
}
for(const [id,get]of Object.entries({prev:()=>index-1,next:()=>index+1,start:()=>0,end:()=>Infinity,signal:()=>frames.rows.findIndex(f=>f.type==='edgeSignaled'),repair:()=>frames.rows.findIndex(f=>f.type==='repairBegin')})){
 $(id).onclick=()=>{stop();seek(get())}
}
$('remove').onclick=()=>choose(2*pair);$('restore').onclick=()=>choose(2*pair+1)
$('seek').oninput=()=>{stop();seek(+$('seek').value)}
for(const id of ['guides','all','only'])$(id).onchange=draw
$('clear').onclick=()=>{selected='';draw()}
$('reset').onclick=()=>{if(spaces){az=-.31;tilt=.31}else reset();draw()}
$('top').onclick=()=>{if(!spaces)reset();tilt=Math.PI/2;az=0;zoom=spaces?zoom:small&&lines===9?1.44:small?1.12:d.program?1.15:1.45;draw()}
$('side').onclick=()=>{if(!spaces)reset();tilt=0;az=1.52;draw()}
function magnify(z){zoom=Math.min(20,Math.max(.25,zoom*z));draw()}
$('zoomOut').onclick=()=>magnify(.8);$('zoomIn').onclick=()=>magnify(1.25)
$('fit').onclick=()=>{
 reset();draw()
 const points=[...svg.querySelectorAll('[data-k]')].filter(n=>frames.visited.has(n.dataset.k)).map(n=>n.transform.baseVal[0].matrix)
 if(!points.length)return
 const W=svg.clientWidth,H=svg.clientHeight
 const bounds=k=>[Math.min(...points.map(p=>p[k])),Math.max(...points.map(p=>p[k]))]
 const [l,r]=bounds('e'),[t,b]=bounds('f')
 zoom=Math.min(4,(W-60)/(r-l||1),(H-60)/(b-t||1));pan=[(W-l-r)*zoom/2,(H-t-b)*zoom/2];resetPan(...pan);draw()
}
svg.onwheel=e=>{e.preventDefault();magnify(Math.exp(-e.deltaY*.001))}
svg.onpointerdown=e=>{drag={x:e.clientX,y:e.clientY,a:az,t:tilt,p:pan,k:e.target.closest('[data-k]')?.dataset.k};svg.setPointerCapture(e.pointerId)}
svg.onpointermove=e=>{
 if(!drag){
  const k=e.target.closest('[data-k]')?.dataset.k||''
  if(spaces&&hover!==k){hover=k;draw()}
  return
 }
 const x=e.clientX-drag.x,y=e.clientY-drag.y
 if(Math.hypot(x,y)<4)return
 drag.moved=true
 if(e.shiftKey)pan=[drag.p[0]+x,drag.p[1]+y]
 else{az=drag.a+x*.006;tilt=Math.min(1.56,Math.max(-1.56,drag.t+y*.006))}
 draw()
}
svg.onpointerup=()=>{if(drag&&!drag.moved){selected=drag.k||'';draw()}drag=null}
svg.onpointerleave=()=>{if(hover){hover='';draw()}}
svg.onpointercancel=()=>drag=null
const resetPan=navigation(svg,$('reset').parentElement,(x,y)=>{if(drag)drag.moved=true;pan=[x,y];draw()})
window.addEventListener('resize',draw)
await load()
if(!inline)for(const id of [1,13,23])for(const n of [24,128]){
 const r=await fetchRun('quad'+n+'-'+id),f=analyze(r,0),last=f.rows.at(-1)
 const buckets=i=>Object.entries(r.links[i]).filter(([k,v])=>k.startsWith('Q')&&v.length===1).length
 const tr=$('compare').insertRow()
 tr.innerHTML='<td><a href="#gallery">'+id+'</a></td>'+[n,buckets(0)+' → '+buckets(1),[...f.before].filter(k=>!f.visited.has(k)).length+' / '+f.before.size,last.signals,last.reruns].map(t=>'<td>'+t+'</td>').join('')
 tr.querySelector('a').onclick=()=>{mode='quad';size=n;point=id;part=0;load(true)}
}
