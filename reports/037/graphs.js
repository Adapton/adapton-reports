'use strict';
const $=id=>document.getElementById(id);
const canvas=$('view'),ctx=canvas.getContext('2d'),studies=$('study'),methods=$('method'),edits=$('edit');
const colors={join:'#aa98df',input:'#7eaebb',step:'#6cdbc0',output:'#8c9cae',context:'#7eaebb',seed:'#8c9cae'};
const active=['#ffb56c','#fc8094','#f5ed88'],verbs=['Write','Mark dirty','Reevaluate'];
let drift=0;
let run,edit,graph,nodes,events,groups,angles,scale,dx,dy,W,H,hover=-1,pan=false,playing=false,last=0,frame;
function choices(menu,values,preferred){
 menu.replaceChildren(...values.map(v=>new Option(v,v)));
 if(values.includes(preferred))menu.value=preferred;
}
function study(){
 const list=captures.runs.filter(r=>r.study===studies.value);
 choices(methods,list.map(r=>r.method),methods.value);
 method();
}
function method(){
 run=captures.runs.find(r=>r.study===studies.value&&r.method===methods.value);
 choices(edits,run.edits.map(e=>e.title),edits.value);
 load();
}
function describe(i){
 const n=nodes[i];
 return 'Band '+n.band+' · '+(n.kind==='join'?'demand':n.kind)+(n.index<0?'':' '+(n.index+1));
}
function layout(){
 const bands=[...new Set(graph.nodes.map(n=>n[0]))].sort((a,b)=>a-b);
 groups=bands.length;
 nodes=graph.nodes.map(([group,kind,index])=>({band:bands.indexOf(group)+1,kind,index,adj:[],children:[]}));
 for(const [a,b] of graph.edges){
  nodes[a].adj.push(b);nodes[b].adj.push(a);
  if(nodes[b].kind==='join')nodes[a].children.push(nodes[b]);
 }
 function height(n){return n.h??=1+Math.max(0,...n.children.map(height))}
 const joins=nodes.filter(n=>n.kind==='join'),max=Math.max(1,...joins.map(height));
 for(const n of nodes){
  const level=n.kind==='join'?height(n)/max:0;
  n.x=n.index>=0?(n.index-199.5)*2.32:n.kind==='seed'?-487:-476;
  n.y=(n.band-(groups+1)/2)*249+(n.kind==='join'?5-116*level:
       ({input:35,step:63,output:92,seed:92,context:35})[n.kind])-(joins.length?0:63);
  n.z=({input:-31,step:0,output:31,context:-31,seed:31,join:-18-55*level})[n.kind];
 }
}
function load(){
 stop();
 edit=run.edits[edits.selectedIndex];graph=captures.graphs[edit.graph];events=edit.events;
 layout();
 $('summary').textContent=nodes.length.toLocaleString()+' nodes  ·  '+graph.edges.length.toLocaleString()+' edges  ·  '+groups+' band'+(groups===1?'':'s');
 const steps=events.filter(([k,i])=>k===2&&nodes[i].kind==='step').length;
 const call=run.policy.endsWith('Direct')&&edit.visited.length>steps;
 const msg=call?' The checker also called definition '+(edit.visited[1]+1)+' directly during repair. The jump adds no DCG edge.':'';
 const explanation={
  precision:'The step compares the entire incoming environment. A change can propagate well past the last use.',
  experiment:'The last-use check can stop repair once later expressions cannot observe a changed type.',
  later_case:'An extra use of a0 at definition 12 extends the affected prefix.',
  sparse:'The distant expression reads a changed prefix binding across an independent gap.',
  twoinputs:'The distant expression also needs an unchanged binding from the gap.',
  shadow:'A nearer a0 shadows the original binding. Only b0 needs refreshing at the reader.',
  resolution:'The edit changes which a supplies the addition at definition 399. Its position is known in advance.',
  index199:'The name index found the changed use at definition 199 outside the graph.',
  index399:'The name index found the changed use at definition 399 outside the graph.',
  scan199:'A scan of both parsed programs located the affected addition at definition 199 outside the graph.',
  discovery:'A scan of both parsed programs located the affected addition at definition 399 outside the graph.',
  paired:'The visible cell uses DefStatics. The hidden cell uses the selected schedule.',
  browser17:'The parser and cell assignment vary here. Only cells using Adapton contribute nodes.'
 };
 $('note').textContent=explanation[run.code]+' '+steps+' step evaluations across '+groups+' band'+(groups===1?'':'s')+'.'+msg+
  (events.length?'':' The terminal expression lies outside the loop. This edit produced no recorded graph activity.');
 $('seek').max=events.length;$('seek').value=0;
 for(const id of ['play','back','next','seek','focus'])$(id).disabled=!events.length;
 reset();seek(events.length);
 location.hash!==('#'+run.code+'-'+methods.selectedIndex+'-'+edits.selectedIndex)&&history.replaceState(null,'','#'+run.code+'-'+methods.selectedIndex+'-'+edits.selectedIndex);
}
function reset(){drift=0;angles=[-.09,.24];dx=dy=0;scale=1;hover=-1;draw()}
function project(){
 const yaw=angles[0]+drift,tilt=angles[1],cy=Math.cos(yaw),sy=Math.sin(yaw),ct=Math.cos(tilt),st=Math.sin(tilt);
 const unit=scale*Math.min(W/1090,H/(groups*250+75));
 for(const n of nodes){
  const x=n.x*cy+n.z*sy,z=n.z*cy-n.x*sy,y=n.y*ct-z*st;
  n.depth=n.y*st+z*ct;
  const s=unit*2300/(2300-n.depth);
  n.px=W/2+dx+x*s;n.py=H/2+dy+y*s;
 }
}
function draw(){
 if(!nodes||!W)return;
 project();ctx.clearRect(0,0,W,H);
 const p=+$('seek').value,i=p?events[p-1][1]:-1,hot=hover>=0?hover:i;
 ctx.lineWidth=.75;
 function line(a,b){
  const u=nodes[a],v=nodes[b];
  ctx.moveTo(u.px,u.py);ctx.lineTo(v.px,v.py);
 }
 for(const tree of [false,true]){
  ctx.strokeStyle=tree?'#9f93d365':'#82c4c562';ctx.beginPath();
  for(const [a,b] of graph.edges)if((nodes[a].kind==='join')===tree)line(a,b);
  ctx.stroke();
 }
 if(hot>=0){
  ctx.strokeStyle='#ffffcf';ctx.lineWidth=1.7;ctx.beginPath();
  for(const j of nodes[hot].adj)line(hot,j);
  ctx.stroke();
 }
 const radius=Math.max(.82,Math.min(5,scale*W/1160));
 for(const lit of [false,true])for(const n of nodes){
  if((n.state!==undefined)!==lit||n.px< -8||n.py< -8||n.px>W+8||n.py>H+8)continue;
  const r=lit?Math.max(1.6,radius*1.2):radius;
  ctx.fillStyle=lit?active[n.state]:colors[n.kind];
  ctx.beginPath();ctx.arc(n.px,n.py,r,0,2*Math.PI);ctx.fill();
 }
 if(hot>=0){
  const n=nodes[hot];
  ctx.beginPath();ctx.arc(n.px,n.py,Math.max(7,radius+4),0,2*Math.PI);
  ctx.strokeStyle='#fff';ctx.lineWidth=1.6;ctx.stroke();
 }
 if(scale<=1.05&&Math.abs(angles[0])<.2&&Math.abs(angles[1])<.38){
  ctx.fillStyle='#b2ced2';ctx.font='11px system-ui';
  for(let b=1;b<=groups;b++){
   const row=nodes.filter(n=>n.band===b);
   const y=Math.min(...row.map(n=>n.py))-9;
   ctx.fillText('BAND '+b,14,Math.max(13,y));
  }
 }
 $('inspect').textContent=hover<0?'Hover or tap a node to inspect it':describe(hover)+' · '+nodes[hover].adj.length+' incident edges';
}
function seek(p){
 p=Math.min(events.length,Math.max(0,p));
 $('seek').value=p;
 for(const n of nodes)n.state=undefined;
 for(let j=0;j<p;j++){const [k,id]=events[j];nodes[id].state=k}
 $('event').textContent=p?verbs[events[p-1][0]]+' · '+describe(events[p-1][1]):events.length?'Before the edit':'No graph writes, dirty marks or evaluations';
 $('count').textContent=p+' / '+events.length;
 draw();
}
function stop(){playing=false;cancelAnimationFrame(frame);$('play').textContent='▶ Play'}
function tick(t){
 if(!playing)return;
 const portion=Math.min(1,(t-last)/Math.min(14000,Math.max(2300,events.length*200)));
 if(!drag&&scale===1&&!matchMedia('(prefers-reduced-motion: reduce)').matches)drift=.17*Math.sin(Math.PI*portion);
 seek(Math.floor(events.length*portion));
 if(portion>=1)stop();else frame=requestAnimationFrame(tick);
}
function play(){
 if(playing)return stop();
 if(!events.length)return;
 const pos=+$('seek').value;
 if(pos===events.length)seek(0);
 hover=-1;playing=true;$('play').textContent='Pause';
 last=performance.now()- +$('seek').value/events.length*Math.min(14000,Math.max(2300,events.length*200));
 frame=requestAnimationFrame(tick);
}
function step(d){stop();seek(+$('seek').value+d)}
$('play').onclick=play;$('back').onclick=()=>step(-1);$('next').onclick=()=>step(1);
$('seek').oninput=()=>step(0);
$('reset').onclick=reset;
function zoom(f,x=0,y=0){
 const next=Math.min(40,Math.max(.4,scale*f));
 dx=x+(dx-x)*next/scale;dy=y+(dy-y)*next/scale;scale=next;draw();
}
$('focus').onclick=()=>{
 stop();if(!+$('seek').value)seek(1);
 const id=events[+$('seek').value-1][1];scale=7;project();
 dx+=W/2-nodes[id].px;dy+=H/2-nodes[id].py;hover=-1;draw();
};
$('minus').onclick=()=>zoom(1/1.6);$('plus').onclick=()=>zoom(1.6);
for(const id of ['pan','orbit'])$(id).onclick=()=>{
 pan=id==='pan';$('pan').setAttribute('aria-pressed',pan);$('orbit').setAttribute('aria-pressed',!pan)
};
canvas.onwheel=e=>{e.preventDefault();zoom(Math.exp(-.0015*e.deltaY),e.offsetX-W/2,e.offsetY-H/2)};
let drag;
function inspect(e){
 let d=144;hover=-1;
 nodes.forEach((n,i)=>{const v=(n.px-e.offsetX)**2+(n.py-e.offsetY)**2;if(v<d){d=v;hover=i}});
 draw();
}
canvas.onpointerdown=e=>{stop();canvas.setPointerCapture(e.pointerId);drag=[e.clientX,e.clientY,pan||e.shiftKey||e.button===1];inspect(e)};
canvas.onpointerup=canvas.onpointercancel=()=>drag=null;
canvas.onpointerleave=()=>{hover=-1;draw()};
canvas.onpointermove=e=>{
 if(!drag)return inspect(e);
 const x=e.clientX-drag[0],y=e.clientY-drag[1];drag[0]+=x;drag[1]+=y;
 if(drag[2]){dx+=x;dy+=y}else{angles[0]+=x*.008;angles[1]+=y*.008}
 hover=-1;draw();
};
canvas.onkeydown=e=>{
 if(['ArrowLeft','ArrowRight',' '].includes(e.key)){e.preventDefault();e.key===' '?play():step(e.key==='ArrowLeft'?-1:1)}
};
function resize(){
 W=canvas.clientWidth;H=canvas.clientHeight;const ratio=window.devicePixelRatio||1;
 canvas.width=W*ratio;canvas.height=H*ratio;ctx.setTransform(ratio,0,0,ratio,0,0);draw()
}
studies.onchange=study;methods.onchange=method;edits.onchange=load;
const [code,m,e]=location.hash.slice(1).split('-');
choices(studies,[...new Set(captures.runs.map(r=>r.study))],captures.runs.find(r=>r.code===code)?.study);
resize();study();
if(+m&&methods.options[m]){methods.selectedIndex=+m;method()}
if(+e&&edits.options[e]){edits.selectedIndex=+e;load()}
new ResizeObserver(resize).observe(canvas);
if(!matchMedia('(prefers-reduced-motion: reduce)').matches)play();
