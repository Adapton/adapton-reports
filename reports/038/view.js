'use strict';
(() => {
const el=id=>document.getElementById(id), cols=16, x=i=>64+i*64, y=h=>263-h*.019;
const fmt=v=>(v/1000).toFixed(3);
let m,mode='dig',timer=null,selected='',initial=false,last='',preview=-1;
const path=(d,fill,extra='')=>'<path d="'+d+'" fill="'+fill+'" '+extra+'/>';
const circle=(x,y,r,c,attr='')=>'<circle cx="'+x+'" cy="'+y+'" r="'+r+'" fill="'+c+'" '+attr+'/>';
const rect=(x,y,w,h,c,r=0)=>'<rect x="'+x+'" y="'+y+'" width="'+w+'" height="'+h+'" rx="'+r+'" fill="'+c+'"/>';
const text=(x,y,t,c='#304e50',size=12,anchor='middle')=>'<text x="'+x+'" y="'+y+'" fill="'+c+'" font-family="system-ui" font-size="'+size+'" text-anchor="'+anchor+'">'+t+'</text>';
let seed=38;
const rand=()=> (seed=seed*16807%2147483647)/2147483647;
function scene(){
 let s='<defs><linearGradient id="sky" x2="0" y2="1"><stop stop-color="#aed5d5"/><stop offset=".65" stop-color="#ffebbd"/></linearGradient><linearGradient id="aqua" x2="0" y2="1"><stop stop-color="#69d8ce"/><stop offset=".45" stop-color="#2ca3b0"/><stop offset="1" stop-color="#156181"/></linearGradient><pattern id="stone" width="64" height="19" patternUnits="userSpaceOnUse" x="32" y="16"><rect width="64" height="19" fill="#9c694d"/><path d="M0 19V0H64" fill="none" stroke="#583c36" stroke-width="2"/><path d="M4 4H40m8 8h11" stroke="#c7986f" stroke-width="2"/><path d="M12 14h11" stroke="#704739" stroke-width="2"/></pattern></defs>';
 s+=rect(0,0,1088,322,'url(#sky)')+circle(770,71,56,'#ffefbe', 'opacity=".32"')+circle(770,71,37,'#fff1c1');
 for(const [a,b,w] of [[130,39,137],[543,57,88],[865,30,94],[414,22,66]]){
  s+=path('M'+a+' '+b+'q14 -8 28 -5q22 -24 48 -3q20 -2 31 8Z','#f8f3d9','opacity=".76" transform="translate('+a+' 0) scale('+(w/107)+' 1) translate(-'+a+' 0)"')
 }
 s+=path('M0 118L120 64 220 107 340 43 451 110 496 93 596 132 682 87 763 123 924 54 1088 118V267H0Z','#91b8ad');
 s+=path('M262 84L340 43 386 70 350 60 340 69 328 58Z M863 80L924 54 982 77 941 70 919 64 907 72Z','#e8e7cd');
 s+=path('M0 97Q151 36 330 120T642 128Q745 83 888 103T1088 68V266H0Z','#678f83');
 function fir(a,b,h,c){
  let p=rect(a-h*.023,b-h*.65,h*.046,h*.65,c);
  for(let d=0;d<3;d++){let v=b-h+d*h*.18,w=h*(.135+d*.048);p+=path('M'+a+' '+v+'l'+w+' '+h*.48+'q-'+w+' '+h*.05+' -'+2*w+' 0Z',c)}
  return p
 }
 for(let i=0;i<175;i++){
  const a=rand()*1088,b=132+22*Math.sin((a-274)/159)+rand()*10;
  s+=fir(a,b,18+rand()*41,'#416f64')
 }
 s+=path('M0 103Q178 62 378 144T758 158Q906 109 1088 113V265H0Z','#284f4b');
 for(let i=0;i<90;i++){
  const a=rand()*1088,b=163+32*Math.cos((a-562)/172);
  s+=fir(a,b,18+rand()*56,'#1c4642')
 }
 for(const [a,b,h] of [[44,124,88],[89,109,55],[1017,148,98],[1061,139,71],[363,141,65],[632,191,69]])s+=fir(a,b,h,'#173e3b');
 s+=path('M782 147q85 -8 145 -47l50 12 90 37v65H782Z','#234b46');
 s+=rect(881,83,10,24,'#6d4740')+rect(853,103,48,25,'#e5bb7a')+path('M845 105l29 -26 35 26Z','#9b4e38')+path('M845 105l29 -26 10 8 -31 18Z','#cd7548')+rect(861,110,9,9,'#ffe89e')+rect(881,109,10,19,'#514639');
 s+=path('M821 130H954v6H821Z','#77513d');
 for(let i=0;i<5;i++)s+=rect(827+i*28,134,4,45,'#493f33');
 for(const [a,b] of [[614,52],[652,38],[670,59]])s+=path('M'+a+' '+b+'q6 -2 10 5q2 -7 10 -7','none','stroke="#375453" stroke-width="1.8"');
 s+=rect(0,263,1088,60,'#17393b')+rect(0,80,32,184,'#284a43')+rect(1056,104,32,160,'#284a43');
 for(let j=0;j<=10;j++){
   const Y=y(j*1000);s+=path('M24 '+Y+'H32','none','stroke="#e8eccf"');
   if(j%2===0)s+=text(15,Y+4,j,j===10?'#254b4a':'#d5ece0',11)
 }
 return s+'<g id="river"></g>';
}
function renderWorld(){
 let out='';
 for(let i=0;i<cols;i++){
  const X=x(i),L=X-32,bed=y(m.bed[i]),top=y(m.bed[i]+m.depth[i]),h=bed-top;
  if(h>0){
   out+=rect(L,top,64.3,h,'url(#aqua)');
   if(h>2)out+=rect(L,top,64,2,'#a2f4db');
   for(let d=0;d<6;d++){
    let v=top+7+((i*13+d*17)%65);
    if(v<bed-4)out+=rect(L+5+(d*23+i*11)%35,v,9+(d*7)%13,1.6,'#ffffff50',1);
   }
  }
  out+=rect(L,bed,64,263-bed,'url(#stone)')+rect(L,bed-2,64,3,'#e4b678');
  out+=path('M'+L+' '+Math.min(top,bed)+'V263','none','stroke="#143f4c" stroke-opacity=".36"');
  if(i===preview||selected==='w'+i||selected==='b'+i||selected==='n'+i)
    out+=rect(L+1,74,62,189,'#ffffe92d');
  out+=text(X,280,i+1,'#cce4d5',12);
 }
 for(let i=0;i<15;i++){
   const X=x(i)+32,open=m.gates[i],q=m.flux[i];
   if(!open)out+=rect(X-4,76,8,188,'#473f34',2)+rect(X-2,78,4,185,'#d09143',1)+rect(X-8,73,16,7,'#ffcf76',2);
   if(q){
     const Y=Math.min(y(m.bed[i]+m.depth[i]),y(m.bed[i+1]+m.depth[i+1]))+12;
     const w=8+Math.min(14,Math.abs(q)/75),dir=Math.sign(q);
     out+=path('M'+(-w)+' 0H'+w+'m-6 -5 6 5 -6 5','none','transform="translate('+X+' '+Y+') scale('+dir+' 1)" stroke="#113f51" stroke-linejoin="round" stroke-linecap="round" stroke-width="2.4"')
   }
   out+=circle(X,301,13,open?'#305958':'#ffc174','stroke="'+(open?'#82b6a8':'#f9e5ae')+'" stroke-width="1.5"');
   out+=rect(X-(open?7:1.5),301-(open?1.5:7),open?14:3,open?3:14,open?'#bef0df':'#533c2b',1.5)
   const valve=el('valves').children[i];
   valve.setAttribute('aria-pressed',String(!open));
   valve.title=valve.ariaLabel=(open?'Close':'Open')+' valve '+(i+1)+' between columns '+(i+1)+' and '+(i+2)
 }
 el('river').innerHTML=out;
 el('tick').textContent=m.tick;
 el('volume').textContent=fmt(m.total);
}
el('world').innerHTML=scene();
const tools={dig:'Dig one bed tile',build:'Build one bed tile',add:'Add one tile of water',drain:'Drain one tile of water'};
function labels(){
 [...el('tiles').children].forEach((b,i)=>{
  b.title=b.ariaLabel=tools[mode]+' · column '+(i+1)+' · depth '+fmt(m.depth[i]);
 });
}
for(let i=0;i<16;i++){
 const b=document.createElement('button');
 b.style.left=(x(i)-32)/10.88+'%';
 b.onclick=()=>{
   pause();
   const before=m;
   const target=m.depth[i]+(mode==='add'?1000:-1000);
   const what=mode==='add'||mode==='drain'?'level':mode;
   apply(what,i,target,tools[mode]+' · '+(i+1));
   if(before.depth[i]===m.depth[i]&&before.bed[i]===m.bed[i])el('tip').textContent=mode==='build'
     ? (m.bed[i]===10000?'This wall is at the 10-tile ceiling.':'Too little space for displaced water. Open a valve or drain this basin.')
     : mode==='dig'?'This column is at the bottom.':mode==='add'?'Water is at the ceiling.':'This column is dry.';
   else if(mode==='build'&&before.depth[i]>m.depth[i])el('tip').textContent='Column '+(i+1)+' · bed '+m.bed[i]/1000+' · moved '+fmt(before.depth[i]-m.depth[i])+' tiles of water into connected columns.';
   else el('tip').textContent='Column '+(i+1)+' · bed '+m.bed[i]/1000+' · water '+fmt(m.depth[i])+'. Step or play to move the water.';
 };
 b.onfocus=()=>{preview=i;if(m)renderWorld()}; b.onblur=()=>{preview=-1;if(m)renderWorld()};
 el('tiles').append(b);
 if(i<15){
  const g=document.createElement('button');g.style.left=(x(i)+32)/10.88-2.2+'%';
  g.onclick=()=>{pause();const t=(m.gates[i]?'Close':'Open')+' valve '+(i+1);apply('gate',i,0,t);selectNode('f'+i);el('tip').textContent=t+' · '+(m.gates[i]?'The flow node can read both sides again.':'Four dependencies removed. Inspect the flow node below.')};
  el('valves').append(g)
 }
}
const pos={}, types={w:'Water',b:'Bed',g:'Valve',f:'Transfer',n:'Next depth',j:'Result'};
for(let i=0;i<16;i++){
 pos['w'+i]=[x(i)-10,34];pos['b'+i]=[x(i)+10,34];pos['n'+i]=[x(i),145];
 if(i<15){pos['g'+i]=[x(i)+32,63];pos['f'+i]=[x(i)+32,99]}
}
for(let i=1;i<16;i++){
 const d=Math.floor(Math.log2(i)),size=1024/(2**d);
 pos['j'+i]=[32+(i-2**d+.5)*size,300-39*d]
}
const colors={idle:'#9ab1ac',write:'#d95524',run:'#00786e',aligned:'#9761bc'};
const nodeName=id=>id==='j1'?'Root':types[id[0]]+' '+(+id.slice(1)+(id[0]==='j'?0:1));
function selectNode(id){selected=selected===id?'':id;renderGraph();renderWorld()}
function nodeValue(id){
 const i=+id.slice(1);
 switch(id[0]){
  case 'w':return fmt(m.depth[i])+' tiles';
  case 'b':return m.bed[i]/1000+' tiles';
  case 'g':return m.gates[i]?'Open':'Closed';
  case 'n':return fmt(m.next[i])+' tiles predicted';
  case 'f':return m.flux[i]===0?'No transfer':fmt(Math.abs(m.flux[i]))+' tiles '+(m.flux[i]>0?'right':'left');
  case 'j':{const d=Math.floor(Math.log2(i)),k=16/2**d,start=k*(i-2**d);return 'Columns '+(start+1)+'–'+(start+k)}
 }
}
function renderGraph(){
 const state=Object.fromEntries(m.events);
 const active=new Set();
 function visit(key){
   if(active.has(key))return;
   active.add(key);for(const [a,b] of m.links)if(a===key)visit(b)
 }
 if(selected)visit(selected);
 let nodes='',lines='';
 for(const [a,b] of m.links){
   const [u,v]=pos[a],[l,r]=pos[b],mid=(v+r)/2;
   const lit=selected?active.has(a):!!state[a]&&!!state[b];
   const d='M'+u+' '+v+'C'+u+' '+mid+' '+l+' '+mid+' '+l+' '+r;
   lines+=path(d,'none','stroke="'+(lit?(selected?'#d6792f':'#38a594'):'#c6d6ce')+'" stroke-width="'+(lit?2:1.35)+'" opacity="'+(selected&&!lit?.42:1)+'"')
 }
 for(const [id,[u,v]] of Object.entries(pos)){
   const inp='wbg'.includes(id[0]);
   const status=initial&&!inp?'run':state[id]||'idle';
   const color=colors[status],root=id==='j1';
   const label=nodeName(id)+' · '+nodeValue(id);
   const body=inp?rect(u-7,v-7,14,14,color,2):circle(u,v,root?12:8,color);
   nodes+='<g data-id="'+id+'" role="button" tabindex="0" aria-label="'+label+'" opacity="'+(selected&&!active.has(id)?.38:1)+'" style="cursor:pointer"><title>'+label+'</title>'+circle(u,v,12,'transparent')+(id===selected?circle(u,v,root?16:11,'none','stroke="#d4782b" stroke-width="2"'):'')+body+(inp?text(u,v+3.5,id[0].toUpperCase(),'#fff',9):'')+'</g>'
 }
 const axes=text(32,16,'W  Water       B  Bed       G  Valve','#416662',12,'start')+text(1050,16,'INPUTS','#416662',11,'end')+text(32,103,'Flow','#365558',12,'start')+text(32,175,'Next','#365558',12,'start')+text(544,327,'Next frame','#163b3c',12);
 const focus=document.activeElement?.dataset?.id;
 el('network').innerHTML=lines+axes+nodes;
 if(focus)el('network').querySelector('[data-id="'+focus+'"]')?.focus({preventScroll:true});
 el('runs').textContent=m.runs+m.misses;
 el('runlabel').textContent=initial?'First evaluations':'Recomputed';
 el('align').textContent=m.aligned;el('signals').textContent=m.signals;
 el('hits').textContent=m.hits;el('edges').textContent=m.links.length;
 const deps=selected?m.links.filter(([a])=>a===selected).map(([,b])=>nodeName(b)):[];
 el('inspect').innerHTML=selected?'<b>'+nodeName(selected)+'</b> · '+nodeValue(selected)+' · '+(deps.length?'Reads '+deps.join(', '):'Input cell'):'<b>'+last+'</b> · '+(initial?'The first demand built the graph.':m.runs+' of 46 thunk bodies ran. '+m.checks+' repair checks.');
}
el('network').onclick=e=>{const k=e.target.closest('[data-id]');if(k)selectNode(k.dataset.id)};
el('network').onkeydown=e=>{if(['Enter',' '].includes(e.key)){e.preventDefault();selectNode(e.target.dataset.id)}};
el('clear').onclick=()=>{selected='';renderGraph();renderWorld()};
function status(){
 el('play').textContent=timer?'Ⅱ Pause':'▶ Play';
 el('status').textContent=timer?'Running':m.flux.some(Boolean)?'Paused':'At rest'
}
function pause(){clearInterval(timer);timer=null;if(m)status()}
function apply(op,i,v,caption){
 try{m=JSON.parse(waterCommand(op,i,v))}
 catch(e){pause();el('match').textContent='Check failed';el('tip').textContent=String(e);throw e}
 initial=op==='reset';last=caption;
 el('match').textContent='✓ Fresh agrees';
 renderWorld();renderGraph();labels();
 if(!m.flux.some(Boolean))pause();
 status();
 const item=document.createElement('li');
 item.textContent='Step '+m.tick+' · '+last+' · '+(m.runs+m.misses)+' evaluations · '+m.signals+' signals · '+m.hits+' cache hits';
 const log=el('log');log.prepend(item);if(log.children.length>10)log.lastChild.remove();
}
function reset(){
 pause();selected='';el('log').replaceChildren();
 el('tip').textContent='Click a column to edit it. Round valves below the bed open and close the channels.';
 apply('reset',el('preset').selectedIndex,0,'Initial demand')
}
function advance(){apply('step',0,0,'Advance one step')}
function play(){
 if(timer){pause();return}
 if(!m.flux.some(Boolean)){el('tip').textContent='At rest. Change a water level, edit the bed or open a valve.';return}
 el('tip').textContent='Arrows show the next transfer. Editing pauses the simulation.';
 timer=setInterval(advance,1000/Number(el('speed').value));status();
}
el('step').onclick=()=>{pause();advance()};el('play').onclick=play;
el('reset').onclick=reset;el('preset').onchange=reset;
el('speed').onchange=()=>{if(timer){pause();play()}};
el('probe').onclick=()=>{pause();selected='';apply('probe',0,0,'Repeat demand');el('tip').textContent='No edits. One root force returned the cached next frame.'};
for(const b of document.querySelectorAll('[data-tool]')){
 b.onclick=()=>{pause();mode=b.dataset.tool;labels();for(const btn of document.querySelectorAll('[data-tool]'))btn.setAttribute('aria-pressed',String(b===btn));el('tip').textContent=tools[mode]+' by selecting a column in the landscape.'}
}
document.addEventListener('visibilitychange',()=>{if(document.hidden)pause()});
for(const h of document.querySelectorAll('h2')){
 const links=document.createElement('span'),a=document.createElement('a'),b=document.createElement('button');
 links.className='links';a.href='#'+h.id;a.textContent='#';a.ariaLabel='Permalink to '+h.textContent;
 b.textContent='copy link';b.ariaLabel='Copy link to '+h.textContent;
 b.onclick=async()=>{try{await navigator.clipboard.writeText(a.href);b.textContent='copied!';setTimeout(()=>b.textContent='copy link',1500)}catch{prompt('Copy this section link',a.href)}};
 links.append(a,b);h.append(links)
}
reset()
})();

;(()=>{
 const el=id=>document.getElementById(id);
 let mode='dig',timer=null,m,focus=117;
 const space=makeOrbit(i=>{focus=i;draw()});
 const buttons=Array.from({length:128},(_,i)=>{
   const b=document.createElement('button');
   b.onclick=()=>{focus=i;if(mode==='inspect'){draw();return}stop();run(mode,i)};
   el('board').append(b);return b
 });
 function stop(){clearInterval(timer);timer=null;el('gplay').textContent='▶ Play'}
 function draw(){
   buttons.forEach((b,i)=>{
     const v=m.board[i];
     b.style.setProperty('--fill',Math.max(0,Math.min(100,v/10))+'%');
     b.className=(i===focus?'focus ':'')+(v<0?'rock':v>1000?'compressed':'')+(m.hits[i]&&el('heat').checked?' changed':'');
     b.title=b.ariaLabel='Row '+(1+(i>>4))+', column '+(1+i%16)+' · '+(v<0?'rock':v+' units')+' · '+m.hits[i]+' passes ran';
   });
   space(m,focus);
   el('focus').textContent='Row '+(1+(focus>>4))+' · column '+(1+focus%16)+' · '+(m.board[focus]<0?'rock':m.board[focus]+' → '+m.next[focus]+' units next tick')+' · '+m.hits[focus]+' of 4 passes ran';
   el('gtick').textContent='Step '+m.tick+' · '+m.volume/1000+' tiles of water';
   el('ginfo').textContent=m.hits.reduce((a,b)=>a+b,0)+' / 512 calculations ran · ✓ Fresh agrees'
 }
 function run(op,i=0){
   try{m=JSON.parse(gridCommand(op,i))}catch(e){stop();el('ginfo').textContent='Check failed';throw e}
   draw();
   const rest=m.board.every((v,k)=>v===m.next[k]);
   if(rest)stop();
   el('gnote').textContent=m.note||(rest?'At rest. Dig a hole in the dam or add water.':'Ready to flow. Step or play to advance.')
 }
 for(const b of document.querySelectorAll('[data-grid]'))b.onclick=()=>{
   stop();mode=b.dataset.grid;
   for(const t of document.querySelectorAll('[data-grid]'))t.setAttribute('aria-pressed',String(b===t));
   el('gnote').textContent=b.textContent+' · choose a square.'
 };
 for(const op of ['reset','step','probe'])el('g'+op).onclick=()=>{stop();run(op)};
 el('heat').onchange=draw;
 el('gplay').onclick=()=>{if(timer)return stop();el('gplay').textContent='Pause';timer=setInterval(()=>run('step'),200)};
 document.addEventListener('visibilitychange',()=>{if(document.hidden)stop()});
 run('reset');
})();

function makeOrbit(select){
 const $=id=>document.getElementById(id),canvas=$('orbit'),c=canvas.getContext('2d');
 let angle=-.38,tilt=.46,data,focus,drag,spin,tiles=[];
 canvas.width=1200;canvas.height=1112;c.scale(2,2);
 const gold='#ffd165',red='#ff8763',mint='#79d8bf';
 function paint(){
  if(!data)return;
  const {order,ran,peer,joins,board}=data,all=$('all').checked;
  const ca=Math.cos(angle),sa=Math.sin(angle);
  const project=([x,y,z])=>[300+29*(x*ca-y*sa),288+29*((x*sa+y*ca)*Math.sin(tilt)-z*Math.cos(tilt))];
  const point=(i,z)=>[i%16-7.5,Math.floor(i/16)-3.5,z];
  function line(a,b,color,width){
   c.strokeStyle=color;c.lineWidth=width;c.beginPath();c.moveTo(...project(a));c.lineTo(...project(b));c.stroke()
  }
  function dot(p,color,r){
   c.fillStyle=color;c.beginPath();c.arc(...project(p),r,0,7);c.fill()
  }
  c.clearRect(0,0,600,556);
  const cone=[new Set([focus])];
  for(let layer=3;layer>=0;layer--){
   const prev=cone[0],s=new Set(prev);
   for(const i of prev){const j=peer[128*layer+i];if(j>=0)s.add(j)}
   cone.unshift(s)
  }
  const z=k=>-6.6+k*1.55;
  for(let k=0;k<=4;k++)for(let i=0;i<128;i++){
   const p=point(i,z(k)),hot=cone[k].has(i),a=(k-1)*128+i;
   if(k&&(hot||all)){
    for(const j of [i,peer[a]])if(j>=0)line(p,point(j,z(k-1)),hot?gold:'#6696aa42',hot?1.8:.7)
   }
   dot(p,hot?gold:ran[a]?red:'#68b1d082',hot?3.4:ran[a]?2.1:1.3)
  }
  tiles=[];
  for(let i=0;i<128;i++){
   const [x,y]=point(i,0),v=board[i],t=new Path2D();
   for(const [u,w] of [[-1,-1],[1,-1],[1,1],[-1,1]])t.lineTo(...project([x+.47*u,y+.47*w,0]));
   t.closePath();tiles.push(t);
   c.fillStyle=i===focus?gold:v<0?'#c18861':v===0?'#345565bb':'rgba(53,205,216,'+(.32+.65*Math.min(1,v/1000))+')';
   c.fill(t)
  }
  const nodes=[],path=new Set();
  for(let k=128+order.indexOf(focus);k;k>>=1)path.add(k);
  for(let i=0;i<128;i++)nodes[i+128]=point(order[i],.16);
  for(let k=127;k;k--){
   const a=nodes[k*2],b=nodes[k*2+1];
   nodes[k]=[(a[0]+b[0])/2,(a[1]+b[1])/2,a[2]+1.09]
  }
  for(const hot of [false,true])for(let k=255;k;k--)if(path.has(k)===hot){
   if(k>1)line(nodes[k],nodes[k>>1],hot?gold:joins[k]?red:'#68bca875',hot?2.7:1);
   dot(nodes[k],hot?gold:joins[k]?red:mint,k===1?6:hot?4:k<128?2.6:1.4)
  }
  c.font='600 15px system-ui';c.fillStyle=gold;c.textAlign='center';
  c.fillText('Forecast root',300,project(nodes[1])[1]-14);
  c.textAlign='left';c.fillStyle='#b6d9df';c.fillText('Inputs · '+cone[0].size+' in focus',18,536);
  c.textAlign='right';c.fillStyle=red;c.fillText(joins.slice(1,128).reduce((a,b)=>a+b,0)+' / 127 joins ran',582,536)
 }
 const coords=e=>{const r=canvas.getBoundingClientRect();return [(e.clientX-r.left)*600/r.width,(e.clientY-r.top)*556/r.height]};
 function stop(){clearInterval(spin);spin=null;$('turn').textContent='Orbit'}
 canvas.onpointerdown=e=>{stop();drag=[...coords(e),angle,tilt];canvas.setPointerCapture(e.pointerId)};
 canvas.onpointermove=e=>{
   if(!drag)return;
   const [x,y]=coords(e);angle=drag[2]+(x-drag[0])*.009;tilt=Math.max(.18,Math.min(1.2,drag[3]+(y-drag[1])*.005));paint()
 };
 canvas.onpointerup=e=>{
   if(!drag)return;
   const [x,y]=coords(e);
   if(Math.hypot(x-drag[0],y-drag[1])<6){
    const i=tiles.findIndex(t=>c.isPointInPath(t,x*2,y*2));
    if(i>=0)select(i)
   }
   drag=null
 };
 canvas.onpointercancel=()=>drag=null;
 $('home').onclick=()=>{stop();angle=-.38;tilt=.46;paint()};
 $('all').onchange=paint;
 $('turn').onclick=()=>{if(spin)return stop();$('turn').textContent='Stop orbit';spin=setInterval(()=>{angle+=.012;paint()},40)};
 document.addEventListener('visibilitychange',()=>{if(document.hidden)stop()});
 return (m,i)=>{data=m;focus=i;paint()}
}
