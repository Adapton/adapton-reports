import {Vector3} from '../vendor/three.module.min.js';
import {settled} from '../settled.js';
const el=document.getElementById('replay'), spatial=el.dataset.mode==='astar';
const $=q=>el.querySelector(q);
el.innerHTML=`<div class="toolbar">${spatial?'':'<select aria-label="Occurrence"><option value="6">6 · inside a chunk</option><option value="16">16 · singleton</option></select><select id="shape" aria-label="Reversal implementation"><option value="eager">Eager · reduceUp</option><option value="stream">Original · stream</option></select>'}
<button id="initial">Initial</button><button id="out">${spatial?'Move boulder':'Remove'}</button><button id="back">Restore</button>
<button id="orbit">Oblique</button><button id="face">${spatial?'Top':'Front'}</button><button id="resetView">Reset</button></div>
<div class="toolbar"><button id="run">Play</button><button id="replayPrev" aria-label="Previous action">‹</button><input type="range" min="0" value="0" aria-label="Event"><button id="replayNext" aria-label="Next action">›</button><span id="position"></span>
<button id="sig">First signal</button><button id="repair">Repair</button><button id="end">Settled</button><select id="speed" aria-label="Speed"><option>1×</option><option>3×</option><option>0.5×</option></select></div>
<div id="caption">Loading history…</div><div class="stage"><svg viewBox="0 0 920 630" aria-label="Drag to orbit the dependency graph"></svg><aside><strong id="answer"></strong><p id="legend"></p><div id="layers"></div><p>Drag to orbit · scroll to zoom · select a site to inspect actions</p><div id="inspect"></div></aside></div>`;
const svg=$('svg'),slider=$('input'),originalGroups=spatial?['Map cells','Search spans','Distance trie','Demand']:['Source list','Conversion','Input tree','Recursive calls','Append tails','Output demand'];
let groups=originalGroups,eager=false,request=0;
function layers(){
$('#layers').innerHTML=groups.map((g,i)=>'<label><input checked type="checkbox" value="'+i+'"> '+g+'</label>').join('');
}
const pos=new Map(),put=(k,g,x,y,z,label)=>pos.set(k,{g,p:new Vector3(x,y,z),label});
let links,frames=[],idx=0,timer,selection,az,tilt,zoom,which,trace,boards,edges,sites,limits,values,root;
function reset(){az=spatial?-.38:.32;tilt=spatial?.56:.54;zoom=spatial?.94:.83}
reset();
function layout(){
 pos.clear();
 if(spatial){
  put('root',3,0,323,0,'demand');
  const spans=['initial','begin','24-after','64-after','77-after','92-after'];
  for(const k of sites.keys()){
   if(k.endsWith('-map')){put(k,0,(+k[0]-1)*170,-110,128,k);continue}
   if(k==='root')continue;
   const [s,path]=k.split('(/'),i=spans.indexOf(s),x=(i-2.5)*121;
   if(!path){put(k,1,x,222,0,s);continue}
   const bits=path.slice(0,-1),j=bits.length;
   put(k,2,x+((parseInt(bits||'0',2)+.5)/2**j-.5)*112,-119-j*36,-62+j*20,'');
  }
 }else{
  const heads=[0,3,12,16,17,22],X=[-305,-183,-61,61,183,305];
  const mid={3:-107,12:-122,16:-30,17:107,22:244},ht={3:4,12:1,16:2,17:3,22:1};
  const forks={3:[-305,107],12:[-183,-61],16:[-122,61],17:[-30,244],22:[183,305]};
  const out={0:[244,1],3:[15,4],17:[-217,3],16:[-130,2],12:[0,1]};
  if(eager){
   for(const k of sites.keys()){
    const a=parseInt(k,10),i=heads.indexOf(a),leaf=k.endsWith('leaf');
    if(sites.get(k)){put(k,1,mid[a],-66+ht[a]*30,0,'gap '+a);continue}
    const out=k.includes('output'),dir=out?-1:1;
    put(k,out?2:0,dir*(leaf?X[i]:mid[a]),(out?76:-260)+(leaf?0:ht[a]*39),dir*121,leaf?String(a):'');
   }
   return
  }
  put('tree',1,-373,57,112,'convert');put('reverse',3,-107,169,-5,'reverse');put('output',5,0,244,-225,'demand');
  for(const k of sites.keys()){
   if(pos.has(k))continue;
   const nums=k.match(/\d+/g)?.map(Number)||[],a=nums[0],j=heads.indexOf(a),x=X[j];
   if(k==='head'||/^\d+$/.test(k)){const b=k==='head'?0:j+1;put(k,0,(b-3)*106,-134,221,b===6?'nil':heads[b]+'–'+((heads[b+1]??24)-1))}
   else if(k.includes('element')){const o=k.includes('oelement');put(k,o?5:2,o?-x:x,o?18:-98,o?-223:85,''+a)}
   else if(k.includes('binary')){const o=k.includes('obinary');put(k,o?5:2,o?out[a][0]:mid[a],o?22+out[a][1]*41:-98+ht[a]*42,o?-223:85,'')}
   else if(k.startsWith('rec'))put(k,3,forks[a][+k.includes('Right')],-46+ht[a]*42,-4,'');
   else if(k.startsWith('append'))put(k,4,-X[heads.indexOf(nums[1])],-98+ht[a]*31,-106,'');
   else if(k.includes('rec')){const o=k.includes('orec');put(k,o?5:1,(o?-x:x)+(k.includes('rec1')?-22:22),o?-30:-87,o?-195:160,'')}
   else put(k,4,368,-76,-100,'nil');
  }
 }
}
function snapshot(end){
 const time=trace.events[end]?.metaTime??Infinity,ns=new Map(),nodes=new Map(),actions=[];
 for(const v of trace.nodes)if(v.metaTime<time)ns.set(v.nodeId[0],v);
 function visit(k){
  if(nodes.has(k))return;
  const n=ns.get(k);nodes.set(k,n.nodeId[2]);
  for(const id of n.node.trace||[]){actions.push(id)}
  for(const id of n.node.trace||[]){visit(edges.get(id).target[0])}
 }
 visit(root);
 if(eager)visit('3-input-gap');
 return {nodes,actions}
}
function playPart(part){
 stop();which=part;selection=spatial?'root':eager?($('select').value==='16'?'16':'3')+'-input-leaf':$('select').value==='16'?'input(16-element)':'input(3-element)';
 const start=limits[part],end=limits[part+1],before=snapshot(start),after=snapshot(end);
 const active=new Set(before.actions),repair=new Set(),dirty=new Set(),stack=[];
 let signals=0;
 frames=[];
 function save(e={},focus=[]){frames.push({e,focus,actions:[...active],repair:new Set(repair),dirty:new Set(dirty),depth:stack.length,signals})}
 save();
 for(const e of trace.events.slice(start,end)){
  const t=e.type,id=e.edgeId,r=edges.get(id),k=e.nodeId?.[0];
  if(t==='addNode')for(const a of active)if(edges.get(a).source[0]===k)active.delete(a);
  if((t==='addEdge'||t==='forceBegin')&&r.source[0]!=='Here')active.add(id);
  if(t==='removeEdge')active.delete(id);
  if(t==='forceBegin')stack.push(id);
  if(t==='forceEnd'&&stack.pop()!==id)throw Error('Unbalanced force');
  if(t==='edgeSignaled'){dirty.add(id);signals++}
  if(['edgeAligned','updateEdge'].includes(t))dirty.delete(id);
  if(t==='repairBegin')repair.add(k);
  if(t==='repairEnd')repair.delete(k);
  save(e,[k,r?.source[0],r?.target[0]].filter(Boolean));
 }
 const final={...frames.at(-1),actions:after.actions,dirty:new Set()};
 const done=settled(trace,start,end,{...final,actions:after.actions.map(id=>({ids:[id]}))},before.nodes,after.nodes,values[part]);
 frames.push({...done,actions:after.actions});
 slider.max=frames.length-1;seek(0)
}
function project(v){
 const p=v.clone().applyAxisAngle(new Vector3(0,1,0),az).applyAxisAngle(new Vector3(1,0,0),tilt);
 return [460+p.x*zoom,315-p.y*zoom,p.z]
}
function draw(){
 const f=frames[idx];if(!f)return;
 const end=!!f.diff,ev=f.e,edge=edges.get(ev.edgeId),phase=which+Number(idx>0),visible=new Set([...el.querySelectorAll('input:checked')].map(c=>+c.value));
 const coords=new Map(),lines=[],shapes=[],labels=[],live=new Set(eager?[root,'3-input-gap']:[root]),adj=new Map();
 for(const id of f.actions){const e=edges.get(id),a=e.source[0];if(!adj.has(a))adj.set(a,[]);adj.get(a).push(e.target[0])}
 for(const a of live)for(const b of adj.get(a)||[])live.add(b);
 for(const [k,v]of pos)if(visible.has(v.g)&&(live.has(k)||f.focus.includes(k)||f.repair.has(k)))coords.set(k,project(v.p));
 const line=(p,q,c,w,o,dash='')=>'<line x1="'+p[0]+'" y1="'+p[1]+'" x2="'+q[0]+'" y2="'+q[1]+'" stroke="'+c+'" stroke-width="'+w+'" opacity="'+o+'" stroke-dasharray="'+dash+'"/>';
 const text=(x,y,s,c='#d6f7fa')=>'<text text-anchor="middle" x="'+x+'" y="'+y+'" fill="'+c+'">'+s+'</text>';
 if(spatial){
  const board=boards[phase][2],tile=(u,x=0,z=0)=>project(new Vector3((u%14-8.5+x)*54,0,(Math.floor(u/14)-3+z)*54));
  for(let y=0;y<7;y++)for(let x=7;x<=10;x++){
   const u=y*14+x,p=tile(u),rock=(u===(phase===1?80:93));
   lines.push('<polygon points="'+[[-1,-1],[1,-1],[1,1],[-1,1]].map(([a,b])=>tile(u,a*.48,b*.48).slice(0,2).join(',')).join(' ')+'" fill="'+(rock?'#dc8641':board[u]==='#'?'#344552':'#36776f')+'" stroke="#62848a"/>');
   lines.push(text(p[0],p[1]+4,u===7?'G':u===94?'◆':rock?'●':u));
  }
  for(const id of f.actions){
   const r=edges.get(id),b=r.target[0],a=r.source[0];if(!b.endsWith('-map')||!coords.has(b)||!r.action.projection)continue;
   const u=+b[0]*32+parseInt(r.action.projection.slice(1));
   if(u%14<7||u%14>10||u>=98)continue;
   if(a===selection||id===ev.edgeId)lines.push(line(coords.get(b),tile(u),id===ev.edgeId?'#ff78c9':'#ffcf82',1.8,.85,'4 4'))
  }
 }
 if(!spatial&&(end||!idx)){
  for(const [a,l,r] of links[phase])for(const b of [l,r]){
   if(coords.has(a)&&coords.has(b))lines.push(line(coords.get(a),coords.get(b),'#a1ec89',2.5,.9,'5 3'))
  }
 }
 const skip=new Set();
 for(const [j,id] of f.actions.entries()){
  if(skip.has(id))continue;
  const r=edges.get(id),a=r.source[0],b=r.target[0],p=coords.get(a),q=coords.get(b);if(!p||!q)continue;
  const nid=f.actions[j+1],n=edges.get(nid),pair=r.action.type==='put'&&n?.source[0]===a&&n.target[0]===b&&n.action.type==='force'&&f.dirty.has(id)===f.dirty.has(nid)&&f.edgeDiff?.get(id)===f.edgeDiff?.get(nid);
  if(pair)skip.add(nid);
  const hot=id===ev.edgeId||pair&&ev.edgeId===nid,status=f.edgeDiff?.get(id),bold=hot||status||f.dirty.has(id)||selection===a||selection===b;
  const c=hot?'#95ffec':f.dirty.has(id)?'#ff65c4':status==='new'?'#ffba67':status==='cleaned'?'#62f6de':pair?'#4bd3dd':({put:'#78c776',force:'#54bed1',get:'#c9d4eb'}[r.action.type]||'#a7bbcf');
  const dx=q[0]-p[0],dy=q[1]-p[1],len=Math.hypot(dx,dy)||1;
  const arrow=(offset,open)=>'<path transform="translate('+q[0]+' '+q[1]+') rotate('+Math.atan2(dy,dx)*180/Math.PI+')" d="M-'+offset+' 0 l-7 -3.5 v7 Z" fill="'+(open?'#142938':c)+'" stroke="'+c+'"/>';
  const opacity=bold?1:pair?.86:.28;
  lines.push(line(p,q,c,pair?4:bold?2.3:1.35,opacity));
  if(pair&&!status&&!hot&&!f.dirty.has(id))lines.push(line(p,q,'#84cf77',1.5,opacity));
  if(len>25&&(bold||pair))lines.push(arrow(9,pair||r.action.type==='put')+(pair?arrow(18,false):''))
 }
 for(const [k,[x,y,z]]of coords){
  const t=sites.get(k),v=pos.get(k),focus=f.focus.includes(k),color=f.diff?.get(k)==='changed'?'#ffb768':f.diff?.get(k)==='same'?'#64f1da':end?'#678293':t?'#5aafd8':'#83c85a';
  const ring=(r,c)=>'<circle r="'+r+'" stroke="'+c+'" stroke-width="2.5" fill="none"/>';
  shapes.push([z,'<g transform="translate('+x+' '+y+')" data-node="'+k+'"><title>'+k+'</title>'+ring(12,'transparent')+(selection===k?ring(11,'white'):'')+(focus?ring(15,'#83ffed'):'')+(f.repair.has(k)?ring(13,'#ffba68'):'')+(t?'<circle r="7" fill="'+color+'"/>':'<rect x="-7" y="-7" width="14" height="14" fill="'+color+'"/>')+'</g>']);
  if(v.label)labels.push(text(x,y-13,v.label==='16–16'?'16':v.label))
 }
 svg.innerHTML=lines.join('')+shapes.sort((a,b)=>a[0]-b[0]).map(x=>x[1]).join('')+labels.join('');
 $('#position').textContent=idx+' / '+slider.max;
 $('#caption').textContent=(end?'Settled · '+f.summary:idx?'Stack '+f.depth+' · '+ev.type+' · '+(edge?'#'+ev.edgeId+' '+edge.source[0]+' → '+edge.target[0]+' '+edge.action.type+(edge.action.projection||''):ev.nodeId?.[0]||''):'Before edit')+' · '+f.signals+(f.signals===1?' signal':' signals')+(end?' · stack empty':'');
 $('#legend').innerHTML=end?'<b style="color:#64f1da">Same value · cleaned edge</b><br><b style="color:#ffb768">Changed value · new edge</b><br>Slate · untouched':'Green square · cell<br>Blue sphere · thunk<br>Pink · signaled edge<br>Amber ring · repairing<br>Mint · current action';
 $('#answer').textContent=idx&&!end?'Demand pending':spatial?'Distance '+boards[phase][0]+' · first step '+boards[phase][1]:'Output · '+Array.from({length:24},(_,i)=>23-i).filter(v=>phase!==1||v!==+$('select').value).join(' ');
 const list=f.actions.filter(id=>edges.get(id).source[0]===selection||edges.get(id).target[0]===selection);
 $('#inspect').textContent=selection+' · '+(live.has(selection)?groups[pos.get(selection).g]:'outside demand')+'\n'+list.map(id=>{const r=edges.get(id);return '#'+id+' '+r.source[0]+' → '+r.target[0]+' '+r.action.type+(r.action.projection||'')+' '+(f.edgeDiff?.get(id)||'')}).join('\n');
 $('#out').setAttribute('aria-pressed',!which&&idx>0);$('#back').setAttribute('aria-pressed',!!which);$('#initial').setAttribute('aria-pressed',!which&&!idx)
}
function stop(){clearInterval(timer);timer=null;$('#run').textContent='Play'}
function seek(i){idx=Math.max(0,Math.min(i,frames.length-1));slider.value=idx;draw();if(idx===frames.length-1)stop()}
function run(){if(timer)return stop();if(idx===frames.length-1)seek(0);$('#run').textContent='Pause';timer=setInterval(()=>seek(idx+1),80/parseFloat($('#speed').value))}
slider.oninput=()=>{stop();seek(+slider.value)};
for(const [id,d]of [['replayPrev',-1],['replayNext',1]])$('#'+id).onclick=()=>{stop();seek(idx+d)};
for(const [id,t]of [['sig','edgeSignaled'],['repair','repairBegin'],['end','settled']])$('#'+id).onclick=()=>{stop();seek(t==='settled'?frames.length-1:frames.findIndex(x=>x.e.type===t))};
$('#initial').onclick=()=>playPart(0);$('#out').onclick=()=>{playPart(0);run()};$('#back').onclick=()=>{playPart(1);run()};$('#run').onclick=run;
$('#speed').onchange=()=>{if(timer){stop();run()}};
$('#face').onclick=()=>{az=0;tilt=spatial?Math.PI/2:0;draw()};$('#orbit').onclick=()=>{reset();draw()};$('#resetView').onclick=()=>{reset();el.querySelectorAll('input[type=checkbox]').forEach(c=>c.checked=true);draw()};
$('#layers').onchange=draw;
let drag;
svg.onpointerdown=e=>{drag=[e.clientX,e.clientY,az,tilt,e.target.closest('[data-node]')?.dataset.node];svg.setPointerCapture(e.pointerId)};
svg.onpointermove=e=>{if(drag){az=drag[2]+(e.clientX-drag[0])*.007;tilt=drag[3]+(e.clientY-drag[1])*.007;draw()}};
svg.onpointerup=e=>{if(drag?.[4]&&Math.hypot(e.clientX-drag[0],e.clientY-drag[1])<5)selection=drag[4];drag=null;draw()};
svg.onpointercancel=()=>drag=null;
svg.onwheel=e=>{e.preventDefault();zoom=Math.min(3,Math.max(.5,zoom*Math.exp(-e.deltaY*.001)));draw()};
async function load(){
 stop();
 const token=++request,choice=spatial?'':$('select').value;
 const next=!spatial&&$('#shape').value==='eager';
 const id=spatial?'astar':(next?'eager-':'')+choice,path=spatial?'':'reversal/';
 const get=async name=>{const r=await fetch(path+name);if(!r.ok)throw Error(name);return r.text()};
 const [raw,changes,extra]=await Promise.all([get(id+'.json'),get(spatial?'values.txt':id+'-values.txt'),get(spatial?'boards.txt':id+'-links.txt')]);
 if(token!==request)return;
 stop();eager=next;groups=eager?['Input tree','Reduction thunks','Output tree']:originalGroups;layers();
 trace=JSON.parse(raw);root=spatial?'root':eager?'3':'output';
 values=changes.trim().split('\n').map(s=>new Set(s.split(' ')));
 if(!spatial)links=extra.trim().split('@\n').slice(1).map(x=>x.trim().split('\n').map(y=>y.split(' ')));
 if(spatial)boards=extra.trim().split('\n').map(s=>s.split(' '));
 const key=spatial?'2-map':eager?(choice==='6'?'3':'16')+'-input-leaf':choice==='6'?'0':'12';
 limits=trace.events.flatMap((e,i)=>e.type==='addNode'&&e.nodeId[0]===key?[i]:[]).slice(1).concat(trace.events.length);
 sites=new Map(trace.nodes.map(v=>[v.nodeId[0],v.node.type==='thunk']));
 edges=new Map(trace.edges.map(v=>[v.edgeId,v.edge]));
 layout();playPart(0)
}
if(!spatial){$('select').onchange=load;$('#shape').onchange=load}
await load();
