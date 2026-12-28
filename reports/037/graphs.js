'use strict';
const $=id=>document.getElementById(id);
const canvas=$('view'),ctx=canvas.getContext('2d'),studies=$('study'),methods=$('method'),edits=$('edit');
const colors={binding:'#ff98cf',join:'#aa98df',input:'#7eaebb',step:'#6cdbc0',output:'#8c9cae',context:'#7eaebb',seed:'#8c9cae'};
const active=['#ffb56c','#fc8094','#f5ed88'],verbs=['Write','Mark dirty','Reevaluate'];
let drift=0,ready=false,canPlay=false,pending=false,stepEvents=[],directTarget=0;
const reduced=matchMedia('(prefers-reduced-motion: reduce)');
function leavePaused(){pending=false;stop()}
function schedule(){
 if(!ready||!events.length||reduced.matches)return;
 seek(0);
 if(canPlay)play();else pending=true;
}
function tour(code,m,e){
 ready=false;
 studies.value=captures.runs.find(r=>r.code===code).study;
 study();methods.selectedIndex=+m;method();edits.selectedIndex=+e;ready=true;load();
}
for(const btn of document.querySelectorAll('[data-case]'))btn.onclick=()=>tour(...btn.dataset.case.split(','));
function progress(p){
 const completed=stepEvents.filter(x=>x.pos<=p);
 const band=p?nodes[events[p-1][1]].band:1;
 const executed=new Set(completed.filter(x=>x.band===band).map(x=>x.num));
 const current=completed.filter(x=>x.band===band).at(-1)?.num||stepEvents.find(x=>x.band===band)?.num||1;
 const finished=!stepEvents.some(x=>x.band===band&&x.pos>p);
 const called=directTarget&&finished&&executed.size;
 const total=new Set(completed.map(x=>x.id)).size;
 const key=[band,current,executed.size,total,finished,p===events.length].join('/');
 if($('strip').dataset.frame===key)return;
 $('strip').dataset.frame=key;
 $('breakdown').innerHTML='<strong>Band '+band+' of '+groups+'</strong><span>'+executed.size+' / 400 steps ran here</span><span>'+total+' ran across all bands</span><span>'+(groups*400-total)+' '+(p===events.length?'never ran':'not yet run')+'</span>';
 const size=W<600?6:10,start=Math.min(401-size,Math.max(1,current-Math.floor(size*.55)));
 let strip='';
 for(let n=start;n<start+size;n++){
   const cls=executed.has(n)?n===current?'here':'ran':'';
   strip+='<span class="'+cls+'">'+n+'</span>';
 }
 if(directTarget)strip+='<span class="gap">⋯</span><span class="'+(called?'call':'')+'">'+directTarget+'</span>';
 $('strip').innerHTML=strip;
 let text='Before repair. Follow the input write, dirty marks and step evaluations.';
 if(!events.length)text='This edit is outside the binding loop. No DCG steps ran.';
 else if(called)text='Step '+current+' called the checker for '+directTarget+' directly. The DCG step at '+directTarget+' did not run.';
 else if(run.code.endsWith('trie')&&finished&&executed.size===3)text='Steps '+[...executed].join(' → ')+' ran. The lookup of b0 skipped '+(current-3)+' intervening steps.';
 else if(finished&&executed.size===400)text='All 400 steps ran. Each step compared the entire incoming environment.';
 else if(finished&&executed.size)text='Stopped after step '+current+'. '+(400-executed.size)+(executed.size===399?' step':' steps')+' in this band never ran.';
 else if(p)text=executed.size?'Step '+current+' ran. Watch whether its output changes and triggers the next step.':'A dirty mark requests a check. It does not mean that the step has run.';
 $('detail').textContent=text;
}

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
       ({binding:116,input:35,step:63,output:92,seed:92,context:35})[n.kind])-(joins.length?0:63);
  n.z=({binding:-26,input:-31,step:0,output:31,context:-31,seed:31,join:-18-55*level})[n.kind];
 }
}
function load(){
 leavePaused();
 edit=run.edits[edits.selectedIndex];graph=captures.graphs[edit.graph];events=edit.events;
 layout();
 $('summary').textContent=nodes.length.toLocaleString()+' nodes  ·  '+graph.edges.length.toLocaleString()+' edges  ·  '+groups+' band'+(groups===1?'':'s');
 const steps=events.filter(([k,i])=>k===2&&nodes[i].kind==='step').length;
 const call=run.policy.endsWith('Direct')&&edit.visited.length>steps;
 const msg=call?' The checker also called definition '+(edit.visited.at(-1)+1)+' directly during repair. The jump adds no DCG edge.':'';
 const explanation={
  nametrie:'The lookup of b0 creates a dependency from step 399 to binding 2. The graph can now run step 399 itself.',
  neartrie:'The same expression moved to step 199. Its read of b0 now connects step 199 to binding 2.',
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
 stepEvents=events.flatMap(([k,id],i)=>k===2&&nodes[id].kind==='step'?[{pos:i+1,id,band:nodes[id].band,num:nodes[id].index+1}]:[]);
 directTarget=call?edit.visited.at(-1)+1:0;
 $('strip').dataset.frame='';
 $('evaluation').disabled=!stepEvents.length;
 reset();seek(events.length);schedule();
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
 const p=+$('seek').value,i=p?events[p-1][1]:-1;
 const step=stepEvents.findLast(x=>x.pos<=p);
 const hot=hover>=0?hover:playing&&step?step.id:i;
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
 if(run.code.endsWith('trie')){
  ctx.strokeStyle='#ff98cf';ctx.lineWidth=2;ctx.beginPath();
  for(const [a,b] of graph.edges)if(nodes[b].kind==='binding'&&nodes[b].index===1&&nodes[a].index>2)line(a,b);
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
 progress(p);
 $('count').textContent=p+' / '+events.length;
 draw();
}
function stop(){playing=false;cancelAnimationFrame(frame);$('play').textContent=events?.length&&+$('seek').value===events.length?'↻ Replay':'▶ Play'}
function tick(t){
 if(!playing)return;
 const portion=Math.min(1,(t-last)/Math.min(16000,Math.max(4800,events.length*170)));
 if(!drag&&scale===1&&!matchMedia('(prefers-reduced-motion: reduce)').matches)drift=.17*Math.sin(Math.PI*portion);
 seek(Math.floor(events.length*portion));
 if(portion>=1)stop();else frame=requestAnimationFrame(tick);
}
function play(){
 pending=false;
 if(playing)return stop();
 if(!events.length)return;
 const pos=+$('seek').value;
 if(pos===events.length)seek(0);
 hover=-1;playing=true;$('play').textContent='Pause';
 last=performance.now()- +$('seek').value/events.length*Math.min(16000,Math.max(4800,events.length*170));
 frame=requestAnimationFrame(tick);
}
$('evaluation').onclick=()=>{
 leavePaused();hover=-1;
 const n=stepEvents.find(x=>x.pos>+$('seek').value)||stepEvents[0];
 if(n)seek(n.pos);
};
function step(d){leavePaused();seek(+$('seek').value+d)}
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
choices(studies,[...new Set(captures.runs.map(r=>r.study))],captures.runs.find(r=>r.code===(code||'nametrie'))?.study);
resize();study();
if(+m&&methods.options[m]){methods.selectedIndex=+m;method()}
if(+e&&edits.options[e]){edits.selectedIndex=+e;load()}
new ResizeObserver(resize).observe(canvas);
ready=true;
new IntersectionObserver(([entry])=>{
 canPlay=entry.isIntersecting;
 if(!canPlay&&playing){stop();pending=true}
 if(canPlay&&pending)play();
},{threshold:.25}).observe(canvas);
schedule();
