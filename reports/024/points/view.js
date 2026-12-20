import {Vector3} from '../../023/vendor/three.module.min.js';
import {settled} from '../../023/settled.js';
const el=document.querySelector('#points'), $=q=>el.querySelector(q.replace(/^#/,'#pt-'));
const groups=['Output cells','Publication thunks','Quadrant joins','Input reduction','Point plane','Input level tree','Membership','Other actions','Labels'];
el.innerHTML=`<div class="toolbar"><select id="pt-pick" aria-label="Edit"><option value="13">13 · collapse a region</option><option value="23">23 · shorten a bucket</option><option value="1">1 · empty one side of Q20</option></select>
<select id="pt-guard" aria-label="Child allocation"><option value="fusion" selected>Guard + fuse</option><option value="no">All child calls</option><option value="yes">Skip empty inputs</option></select><button id="pt-j22">Original · inspect J22</button>
<button id="pt-initial">Initial</button><button id="pt-out">Remove</button><button id="pt-back">Restore</button>
<button id="pt-orbit">Oblique</button><button id="pt-face">Top</button><button id="pt-partition">Partition</button><select id="pt-gap" aria-label="Partition joins"><option value="">All joins</option></select><button id="pt-output">Output</button><button id="pt-treeOnly">Trees</button><button id="pt-resetView">Reset</button></div>
<div class="toolbar"><button id="pt-run">Play</button><button id="pt-replayPrev" aria-label="Previous action">‹</button><input type="range" min="0" value="0" aria-label="Event"><button id="pt-replayNext" aria-label="Next action">›</button><span id="pt-position"></span>
<button id="pt-sig">First signal</button><button id="pt-repair">Repair</button><button id="pt-change">Bucket write</button><button id="pt-end">Settled</button><select id="pt-speed" aria-label="Speed"><option>1×</option><option>3×</option><option>0.5×</option></select></div>
<div id="pt-caption">Loading history…</div><div class="stage"><div class="pt-canvas"><svg viewBox="0 0 1000 890" aria-label="Drag to orbit the dependency graph"></svg><button type="button" id="pt-toggle" aria-controls="pt-visual" aria-expanded="false">Show visual legend</button><div hidden tabindex="0" role="region" aria-label="Visual legend" id="pt-visual"></div></div><aside><strong id="pt-answer"></strong><p id="pt-legend"></p><div id="pt-layers"></div><p id="pt-path"></p><p>Drag to orbit · scroll to zoom · select a site to inspect actions</p><div id="pt-inspect"></div></aside></div>`;
const svg=$('.pt-canvas > svg'),slider=$('input');
// The overlay lives outside the orbitable SVG, so scrubbing never replaces it.
const icon=shape=>'<svg aria-hidden="true" viewBox="0 0 44 26">'+shape+'</svg>';
const square=c=>'<rect x="15" y="6" width="14" height="14" fill="'+c+'"/>';
const dot=(r,c)=>'<circle cx="22" cy="13" r="'+r+'" fill="'+c+'"/>';
const ring=c=>dot(6,'#5aafd8')+'<circle cx="22" cy="13" r="10" fill="none" stroke="'+c+'" stroke-width="2"/>';
const stroke=(c,dash='',width=2)=>'<path d="M3 13H40" fill="none" stroke="'+c+'" stroke-width="'+width+'" stroke-dasharray="'+dash+'"/>';
function arrowIcon(c,open=false,pair=false){
 const tip=(x,hollow)=>'<path d="M'+x+' 13l-8 -4v8Z" stroke="'+c+'" fill="'+(hollow?'#142938':c)+'"/>';
 return stroke(c,'',pair?4:2)+(pair?stroke('#84cf77','',1.5)+tip(30,false):'')+tip(40,open)
}
const panel=$('#visual');
const chip=$('#toggle');
const group=(name,rows)=>'<div class="vl-group"><strong>'+name+'</strong>'+rows.map(([shape,label])=>'<div>'+icon(shape)+'<span>'+label+'</span></div>').join('')+'</div>';
panel.innerHTML=group('Nodes and points',[
 [square('#83c85a'),'Cell · stored value'],[dot(7,'#5aafd8'),'Thunk · cached computation'],
 [dot(5.6,'#ffc46c'),'Point'],[dot(5.6,'#ffc46c')+'<path d="M22 1L34 13 22 25 10 13Z" fill="none" stroke="white" stroke-width="1.8"/>','Spatially marked point'],
 ['<circle cx="22" cy="13" r="6" fill="none" stroke="#ff9f4a" stroke-width="2"/>','Removed point']
])+group('DCG actions',[
 [arrowIcon('#c9d4eb'),'get · read a cell'],[arrowIcon('#78c776',true),'put · name a cell or thunk'],
 [arrowIcon('#54bed1'),'force · demand a thunk'],[arrowIcon('#4bd3dd',true,true),'putForce · put then force']
])+'<p>Arrows point from the caller to the target. Select a site or enable Other actions to see more edges.</p>'+group('Structure and space',[
 [stroke('#90db85','','2.6'),'Tree child'],[stroke('#b4d9ec'),'Input chunk membership'],[stroke('#93f6ce','4 4'),'Output bucket membership'],
 [stroke('#ffd181','4 4'),'Highlighted membership'],
 [stroke('#e6fbff','2 5'),'Cell to region center'],
 ['<rect x="6" y="4" width="32" height="18" fill="#356e77" stroke="#afdddd"/>','Occupied bucket'],
 ['<rect x="6" y="4" width="32" height="18" fill="none" stroke="#91b8c6" stroke-dasharray="4 3"/>','Empty region']
])+group('Selection and replay',[
 [ring('white'),'Selected site'],[ring('#ffba68'),'Thunk under repair'],[ring('#83ffed'),'Current site'],[arrowIcon('#95ffec'),'Current action'],[arrowIcon('#ff65c4'),'Signaled edge']
])+group('Settled frame',[
 [square('#678293'),'Untouched site'],[dot(7,'#64f1da'),'Visited · same value'],[dot(7,'#ffb768'),'Visited · changed value'],
 [arrowIcon('#62f6de'),'Cleaned edge'],[arrowIcon('#ffba67'),'New edge']
])+'<p>Settled colors apply to both cells and thunks. Edge colors preserve the action’s arrowhead.</p>';
function showLegend(on){
 panel.hidden=!on;
 chip.setAttribute('aria-expanded',String(on));
 chip.textContent=on?'Hide visual legend':'Show visual legend';
}
chip.onclick=()=>showLegend(panel.hidden);
el.addEventListener('keydown',e=>{if(e.key==='Escape'&&!panel.hidden){showLegend(false);chip.focus()}});

$('#layers').innerHTML=groups.map((g,i)=>'<label><input '+(i<7?"checked":"")+' type="checkbox" value="'+i+'"> '+g+'</label>').join('');
const pos=new Map(),put=(k,g,x,y,z,label)=>pos.set(k,{g,p:new Vector3(x,y,z),label});
let frames=[],idx=0,timer,selection,az,tilt,zoom,which,trace,edges,sites,limits,values,root;

const regions=new Map(),box=new Map(),plane=new Map();
let points,states,pick,treeRoot,aim,topView=false,outputOnly=false,selectedPoint;
function reset(){outputOnly=false;az=-.32;tilt=.24;zoom=.81;topView=false;$("#gap").value=""}
reset();
function layout(){
 regions.clear();pos.clear();box.clear();plane.clear();
 const state=states[0];
 const xByName=new Map();
 function leaves(k){
  if(k==='-')return [];
  const row=state.get(k);
  if(row.ids)return [k];
  return row.kids.flatMap(leaves)
 }
 const input=leaves(treeRoot);
 function inputTree(k,depth){
  const v=state.get(k),j=input.indexOf(k);
  const x=v.ids?(j-2.5)*118:v.kids.map(c=>inputTree(c,depth+1)).reduce((a,b)=>a+b)/2;
  xByName.set(k,x);
  put(k,5,x,v.ids?-146:-394+depth*55,0,v.ids?k.split('-')[0]:k===treeRoot?'input':'');
  return x
 }
 inputTree(treeRoot,0);
 // Freeze the centroid of each reduction's initial input, even during removal.
 const forks=[];
 function calls(k,call,depth){
  const v=state.get(k);
  if(v.kids)forks.push(k.split('-')[0]);
  const ids=v.ids||v.kids.flatMap((c,i)=>calls(c,'rec'+(i?'Right':'Left')+'('+k.split('-')[0]+')',depth+1));
  const center=new Vector3();
  for(const id of ids)center.add(world(points[id][1],points[id][2]));
  center.divideScalar(ids.length);
  put(call,3,center.x,v.ids?69:194-depth*27,center.z,depth?'':'partition');
  return ids
 }
 calls(treeRoot,'partition',0);
 const gaps=forks.filter(g=>[...sites.keys()].some(k=>k.startsWith(g+'-join(')));
 const old=$('#gap').value;
 $('#gap').innerHTML='<option value="">All joins</option>'+gaps.map(g=>'<option value="'+g+'">Fork '+g+'</option>').join('');
 if(gaps.includes(old))$('#gap').value=old;
 for(const k of sites.keys()){
  const match=k.match(/^(\d+)-join\(J(\d+)\)$/);
  if(!match)continue;
  const [,gap,path]=match;
  let x=0,y=0,size=65536;
  for(const d of path){size/=2;x+=d%2*size;y+=Math.floor(d/2)*size}
  const center=world(x+size/2,y+size/2);
  regions.set(k,{gap,path,x,y,size});
  put(k,2,center.x,362-32*path.length-24*gaps.indexOf(gap),center.z,'')
 }
 function output(k,depth,x,y,size){
  if(k==='-')return;
  box.set(k,{x,y,size});
  const center=world(x+size/2,y+size/2),h=563-depth*54;
  put(k,0,center.x,h,center.z,k);
  put(k==='Q'?'index':'emit-'+k,1,center.x-22,h-16,center.z-11,k==='Q'?'index':'');
  (state.get(k).kids||[]).forEach((c,i)=>output(c,depth+1,x+i%2*size/2,y+Math.floor(i/2)*size/2,size/2));
 }
 output('Q',0,0,0,65536);
 for(const [id,x,y] of points)plane.set(id,world(x,y));
}
function world(x,y){return new Vector3((x/65536-.5)*530,0,(y/65536-.5)*530)}
function snapshot(end){
 const time=trace.events[end]?.metaTime??Infinity,ns=new Map(),nodes=new Map(),actions=[];
 for(const v of trace.nodes)if(v.metaTime<time)ns.set(v.nodeId[0],v);
 function visit(k){
  if(nodes.has(k))return;
  const n=ns.get(k);nodes.set(k,n.nodeId[2]);
  for(const id of n.node.trace||[]){actions.push(id)}
  for(const id of n.node.trace||[]){visit(edges.get(id).target[0])}
 }
 visit(root);return {nodes,actions}
}
function playPart(part){
 stop();which=part;selection=aim;selectedPoint=pick;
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
 commit=frames.findIndex(f=>f.e.type==='addNode'&&f.e.nodeId[0]===aim);
 if(commit<0)throw Error('Missing output write');
 const final={...frames.at(-1),actions:after.actions,dirty:new Set()};
 const done=settled(trace,start,end,{...final,actions:after.actions.map(id=>({ids:[id]}))},before.nodes,after.nodes,values[part]);
 frames.push({...done,actions:after.actions});
 slider.max=frames.length-1;seek(0)
}
function project(v){
 const p=v.clone();if(outputOnly)p.y-=474;
 p.applyAxisAngle(new Vector3(0,1,0),az).applyAxisAngle(new Vector3(1,0,0),tilt);
 return [500+p.x*zoom,(topView?445:outputOnly?460:492)-p.y*zoom,p.z]
}

function draw(){
 const f=frames[idx];if(!f)return;
 const end=!!f.diff,ev=f.e,edge=edges.get(ev.edgeId),visible=new Set([...el.querySelectorAll('input:checked')].map(c=>+c.value));
 const input=states[which+Number(idx>0)],output=states[which+Number(idx>=commit)];
 const coords=new Map(),lines=[],shapes=[],labels=[],live=new Set([root]),adj=new Map();
 for(const id of f.actions){const e=edges.get(id),a=e.source[0];if(!adj.has(a))adj.set(a,[]);adj.get(a).push(e.target[0])}
 for(const a of live)for(const b of adj.get(a)||[])live.add(b);
 for(const [k,v]of pos)if((v.g!==2||!$("#gap").value||regions.get(k).gap===$("#gap").value)&&visible.has(v.g)&&(live.has(k)||f.focus.includes(k)||f.repair.has(k)||v.g===0&&output.has(k)||v.g===5))coords.set(k,project(v.p));
 const line=(p,q,c,w,o,dash='')=>'<line x1="'+p[0]+'" y1="'+p[1]+'" x2="'+q[0]+'" y2="'+q[1]+'" stroke="'+c+'" stroke-width="'+w+'" opacity="'+o+'" stroke-dasharray="'+dash+'"/>';
 const text=(x,y,s,c='#d6f7fa')=>'<text text-anchor="middle" x="'+x+'" y="'+y+'" fill="'+c+'">'+s+'</text>';

 const keys=[...box.keys()],owner=keys.find(k=>output.get(k)?.ids?.includes(selectedPoint));
 const source=[...input.keys()].find(k=>k.endsWith('-items')&&input.get(k).ids.includes(selectedPoint));
 const chosen=regions.has(selection)?'Q'+regions.get(selection).path:selection==='index'?'Q':selection.startsWith('emit-')?selection.slice(5):selection;
 const shade=['#4a9587','#437ca4','#7864a0','#9b7945'];
 if(visible.has(4)){
  for(const [k,{x,y,size}]of box){
   const region=output.get(k);
   if(!region)continue;
   if(region.kids){
    region.kids.forEach((child,i)=>{
     if(child!=='-')return;
     const u=x+i%2*size/2,v=y+Math.floor(i/2)*size/2;
     const vs=[[0,0],[1,0],[1,1],[0,1]].map(([a,b])=>project(world(u+size*a/2,v+size*b/2)).slice(0,2).join(',')).join(' ');
     lines.push('<polygon class="vacant" points="'+vs+'" stroke="#91b8c6" fill="#132733" stroke-dasharray="4 3"/>')
    });
    continue
   }
   const vs=[[0,0],[1,0],[1,1],[0,1]].map(([i,j])=>project(world(x+size*i,y+size*j)).slice(0,2).join(',')).join(' ');
   const hot=k===chosen||k===owner;
   lines.push('<polygon data-node="'+k+'" points="'+vs+'" fill="'+shade[+k[1]]+'" fill-opacity="'+(hot?.76:.37)+'" stroke="'+(hot?'#ffce80':'#afdddd')+'" stroke-width="'+(hot?2.5:1.2)+'"/>');
  }
 }
 const active=regions.get(selection);
 if(active&&coords.has(selection)&&visible.has(4)){
  const {x,y,size}=active;
  const corners=[[0,0],[1,0],[1,1],[0,1]].map(([i,j])=>project(world(x+size*i,y+size*j)).slice(0,2).join(',')).join(' ');
  lines.push('<polygon points="'+corners+'" fill="#ffbf50" fill-opacity=".14" stroke="#ffcf72" stroke-width="3" pointer-events="none"/>');
  lines.push(line(coords.get(selection),project(world(x+size/2,y+size/2)),'#ffcf72',2,.95,'4 5'));
 }
 for(const [k,v] of pos){
  if(v.g!==0&&v.g!==5)continue;
  const node=(v.g===0?output:input).get(k),a=coords.get(k);
  if(!node||!a)continue;
  if(v.g===0&&visible.has(4)&&!topView&&(chosen===k||(!visible.has(2)&&!visible.has(3)))){
   const {x,y,size}=box.get(k),foot=project(world(x+size/2,y+size/2));
   lines.push(line(a,foot,'#e6fbff',1.4,k===chosen?.68:.23,'2 5'))
  }
  for(const child of node.kids||[])if(coords.has(child))lines.push(line(a,coords.get(child),'#90db85',2.6,.88));
  if(visible.has(4)&&visible.has(6))for(const id of node.ids||[]){
   const hot=selectedPoint===id||k===chosen;
   lines.push(line(a,project(plane.get(id)),hot?'#ffd181':v.g===5?'#b4d9ec':'#93f6ce',hot?2.2:1,hot?.9:v.g===5?.38:.18,v.g===5?'':'4 4'))
  }
 }
 if(visible.has(4))for(const [id,p] of plane){
  const [x,y]=project(p),gone=id===pick&&(idx?which===0:which===1);
  const hot=selectedPoint===id||output.get(chosen)?.ids?.includes(id)||input.get(chosen)?.ids?.includes(id);
  const marked=points[id][3]&&!gone;
  if(marked)shapes.push([topView?-999:999,'<path data-mark="'+id+'" transform="translate('+x+' '+y+')" d="M0 -14L14 0 0 14 -14 0Z" stroke="#f8faff" stroke-width="2" fill="none" pointer-events="none"/>']);
  shapes.push([topView?-999:999,'<circle data-point="'+id+'" cx="'+x+'" cy="'+y+'" r="'+(hot?8:5.6)+'" fill="'+(gone?'none':hot?'#fff4c5':'#ffc46c')+'" stroke="'+(hot?'#ff9f4a':'#473527')+'" stroke-width="2"><title>Point '+id+'</title></circle>']);
  if(hot||visible.has(8)||marked)labels.push(text(x,y-(marked?19:12),id))
 }
 const skip=new Set();
 for(const [j,id] of f.actions.entries()){
  if(skip.has(id))continue;
  const r=edges.get(id),a=r.source[0],b=r.target[0],p=coords.get(a),q=coords.get(b);if(!p||!q)continue;
  const nid=f.actions[j+1],n=edges.get(nid),pair=r.action.type==='put'&&n?.source[0]===a&&n.target[0]===b&&n.action.type==='force'&&f.dirty.has(id)===f.dirty.has(nid)&&f.edgeDiff?.get(id)===f.edgeDiff?.get(nid);
  if(pair)skip.add(nid);
  const hot=id===ev.edgeId||pair&&ev.edgeId===nid,status=f.edgeDiff?.get(id),bold=hot||status||f.dirty.has(id)||selection===a||selection===b;
  const publication=r.action.type==='put'&&pos.get(a)?.g===1&&pos.get(b)?.g===0;
  if(!pair&&!bold&&!visible.has(7)&&!publication)continue;
  const joinLink=b.includes('-join')&&!a.includes('-join');
  if(joinLink&&!bold&&!visible.has(7)){lines.push(line(p,q,'#65d7ee',1,.18));continue}
  const c=hot?'#95ffec':f.dirty.has(id)?'#ff65c4':status==='new'?'#ffba67':status==='cleaned'?'#62f6de':pair?'#4bd3dd':({put:'#78c776',force:'#54bed1',get:'#c9d4eb'}[r.action.type]||'#a7bbcf');
  const dx=q[0]-p[0],dy=q[1]-p[1],len=Math.hypot(dx,dy)||1;
  const arrow=(offset,open)=>'<path transform="translate('+q[0]+' '+q[1]+') rotate('+Math.atan2(dy,dx)*180/Math.PI+')" d="M-'+offset+' 0 l-7 -3.5 v7 Z" fill="'+(open?'#142938':c)+'" stroke="'+c+'"/>';
  const opacity=bold?1:pair?.82:publication?.68:.2;
  lines.push(line(p,q,c,pair?4:bold?2.3:1.35,opacity));
  if(pair&&!status&&!hot&&!f.dirty.has(id))lines.push(line(p,q,'#84cf77',1.5,opacity));
  if(len>25&&(bold||pair||publication))lines.push(arrow(9,pair||r.action.type==='put')+(pair?arrow(18,false):''))
 }
 for(const [k,[x,y,z]]of coords){
  const t=sites.get(k),v=pos.get(k),focus=f.focus.includes(k),color=f.diff?.get(k)==='changed'?'#ffb768':f.diff?.get(k)==='same'?'#64f1da':end?'#678293':t?'#5aafd8':'#83c85a';
  const ring=(r,c)=>'<circle r="'+r+'" stroke="'+c+'" stroke-width="2.5" fill="none"/>';
  shapes.push([z,'<g transform="translate('+x+' '+y+')" data-node="'+k+'"><title>'+k+'</title>'+ring(12,'transparent')+(selection===k?ring(11,'white'):'')+(focus?ring(15,'#83ffed'):'')+(f.repair.has(k)?ring(13,'#ffba68'):'')+(t?'<circle r="7" fill="'+color+'"/>':'<rect x="-7" y="-7" width="14" height="14" fill="'+color+'"/>')+'</g>']);
  if(v.g===2&&active&&regions.get(k).path===active.path&&!$('#gap').value&&!visible.has(8))labels.push(text(x+43,y+5,'Fork '+regions.get(k).gap,'#ffde97'));
  else if(v.g===2&&$('#gap').value&&!visible.has(8))labels.push(text(x,y-12,'J'+regions.get(k).path));
  else if(visible.has(8)&&!v.label)labels.push(text(x,y-12,k));else if(v.label&&(visible.has(8)||v.label==='input'||v.label==='index'||v.g===0||v.label==='partition'))labels.push(text(x,v.label==='index'&&!topView?y+24:y-13,v.label))
 }
 svg.innerHTML=lines.join('')+shapes.sort((a,b)=>a[0]-b[0]).map(x=>x[1]).join('')+labels.join('');
 $('#position').textContent=idx+' / '+slider.max;
 $('#caption').textContent=(end?'Settled · '+f.summary:idx?'Stack '+f.depth+' · '+ev.type+' · '+(edge?'#'+ev.edgeId+' '+edge.source[0]+' → '+edge.target[0]+' '+edge.action.type+(edge.action.projection||''):ev.nodeId?.[0]||''):'Before edit')+' · '+f.signals+(f.signals===1?' signal':' signals')+(end?' · stack empty':'');
 $('#legend').innerHTML=end?'<b style="color:#64f1da">Same value · cleaned edge</b><br><b style="color:#ffb768">Changed value · new edge</b><br>Slate · untouched':'Green square · cell<br>Blue sphere · thunk<br>Pink · signaled edge<br>Amber ring · repairing<br>Mint · current action';
 if(visible.has(4))$('#legend').innerHTML+='<br>◇ Spatial mark · two marks trigger a split';
 $('#answer').textContent=idx&&!end?'Repair pending':keys.filter(k=>output.get(k)?.ids).length+' buckets · '+keys.reduce((n,k)=>n+(output.get(k)?.ids?.length||0),0)+' points';
 const column=active?[...regions].filter(([name,r])=>r.path===active.path&&live.has(name)).sort(([a],[b])=>pos.get(b).p.y-pos.get(a).p.y):[];
 $('#path').textContent=active?'J'+active.path+' · '+column.length+' live joins · input forks '+column.map(([,r])=>r.gap).join(', ')+(output.has(chosen)?' · output '+chosen:' · no output cell'):'Point '+selectedPoint+' · '+(source||'absent')+' → '+(owner||'absent')+' · '+(output.get(chosen)?.ids?'bucket ['+output.get(chosen).ids.join(', ')+']':chosen);
 ;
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
$('#change').onclick=()=>{stop();seek(commit)};$('#initial').onclick=()=>playPart(0);$('#out').onclick=()=>{playPart(0);run()};$('#back').onclick=()=>{playPart(1);run()};$('#run').onclick=run;
$('#speed').onchange=()=>{if(timer){stop();run()}};

function layers(test){el.querySelectorAll('input[type=checkbox]').forEach((c,i)=>c.checked=test(i))}
function partitionView(gap){
 reset();$('#gap').value=gap;az=gap?0:.24;tilt=gap?Math.PI/2:.47;zoom=gap?1.35:1.08;topView=!!gap;
 layers(i=>i===2||(!gap&&i===3)||i===4);
 selection=[...regions].find(([k,r])=>(!gap||r.gap===gap)&&r.path==='2')?.[0]||'partition';
 draw()
}
$('#partition').onclick=()=>partitionView('');
$('#gap').onchange=()=>partitionView($('#gap').value);
$('#output').onclick=()=>{reset();outputOnly=true;az=-.12;tilt=1.44;zoom=1.66;layers(i=>i<2);draw()};
$('#face').onclick=()=>{reset();topView=true;az=0;tilt=Math.PI/2;zoom=1.46;layers(i=>i===4||i<2);draw()};
$('#orbit').onclick=$('#resetView').onclick=()=>{reset();layers(i=>i<7);draw()};
$('#treeOnly').onclick=()=>{reset();layers(i=>[0,4,5,6].includes(i));draw()};
$('#layers').onchange=draw;
let drag;
svg.onpointerdown=e=>{drag=[e.clientX,e.clientY,az,tilt,e.target.closest('[data-node]')?.dataset.node,e.target.closest('[data-point]')?.dataset.point];svg.setPointerCapture(e.pointerId)};
svg.onpointermove=e=>{if(drag){az=drag[2]+(e.clientX-drag[0])*.007;tilt=drag[3]+(e.clientY-drag[1])*.007;draw()}};
svg.onpointerup=e=>{if(drag?.[4]&&Math.hypot(e.clientX-drag[0],e.clientY-drag[1])<5)selection=drag[4];if(drag?.[5]&&Math.hypot(e.clientX-drag[0],e.clientY-drag[1])<5){selectedPoint=+drag[5];selection=[...box.keys()].find(k=>states[which+Number(idx>=commit)].get(k)?.ids?.includes(selectedPoint))||aim}drag=null;draw()};
svg.onpointercancel=()=>drag=null;
svg.onwheel=e=>{e.preventDefault();zoom=Math.min(3,Math.max(.5,zoom*Math.exp(-e.deltaY*.001)));draw()};

let commit,loadToken=0;
async function load(){
 stop();
 const token=++loadToken,id=+$('#pick').value,variant=$('#guard').value;
 const layoutPrefix=id===1?'guard-1-':id===13?'split-':'';
 const prefix=variant==='no'?layoutPrefix:(variant==='yes'?'guard-':'fusion-')+id+'-';
 const get=async name=>{const r=await fetch('points/'+(name==='layout.txt'?layoutPrefix:prefix)+name);if(!r.ok)throw Error(name);return r.text()};
 const [h,v,l]=await Promise.all(['history.json','values.txt','layout.txt'].map(get));
 if(token!==loadToken)return;
 pick=id;trace=JSON.parse(h);root='index';
 values=v.trim().split('\n').map(s=>new Set(s.split(' ')));
 points=l.trim().split('\n').slice(-24).map(s=>{const [id,x,y,mark]=s.split(' ');return [+id,+x,+y,mark==='true']});
 states=l.trim().split('\n').slice(0,-24).join('\n').split('@\n').slice(1).map(chunk=>{
  const state=new Map();
  for(const row of chunk.trim().split('\n')){
   const [k,...rest]=row.trim().split(' ');
   state.set(k,rest.length>1?{kids:rest}:{ids:rest.length?rest[0].split(',').map(Number):[]});
  }
  return state
 });
 treeRoot=states[0].keys().next().value;
 aim=id===23?'Q3':'Q20';
 limits=trace.events.flatMap((e,i)=>e.type==='addNode'&&e.nodeId[0].endsWith('-items')?[i]:[]).slice(-2).concat(trace.events.length);
 sites=new Map(trace.nodes.map(v=>[v.nodeId[0],v.node.type==='thunk']));
 edges=new Map(trace.edges.map(v=>[v.edgeId,v.edge]));
 const inspect=regions.get(selection);
 layout();playPart(0);
 el.dataset.capture=variant+'-'+id;
 if(inspect&&variant==='no'&&sites.has('3-join(J'+inspect.path+')')){selection='3-join(J'+inspect.path+')';draw()}
}
$('#pick').onchange=()=>{if($('#pick').value==='1'&&$('#guard').value==='no')$('#guard').value='yes';load()};
$('#guard').onchange=()=>{if($('#pick').value==='1'&&$('#guard').value==='no')$('#pick').value='13';load()};
$('#j22').onclick=async()=>{
 $('#guard').value='no';$('#pick').value='13';const t=loadToken+1;
 await load();if(t!==loadToken)return;
 partitionView('');selection='3-join(J22)';az=-.38;tilt=.32;zoom=1.22;draw()
};
await load();
