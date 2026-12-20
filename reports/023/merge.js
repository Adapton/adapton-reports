// Camera-space SVG keeps action heads and hit targets legible at any zoom.
import {Vector3,OrthographicCamera} from './vendor/three.module.min.js';
const $=id=>document.getElementById('ms'+id), svg=$('Scene');
const [history,snapshots]=await Promise.all([fetch('merge.json').then(r=>r.json()),fetch('merge.txt').then(r=>r.text())]);
const edits=history.events.filter(e=>e.type==='addNode'&&e.nodeId[0]==='head');
const frames=snapshots.trim().split('@\n').slice(1).map((s,i)=>{
 const until=edits[i+1]?.metaTime??Infinity;
 const latest=(xs,key)=>Object.fromEntries(xs.filter(x=>x.metaTime<until).map(x=>[key(x),x]));
 const nodes=latest(history.nodes,n=>n.nodeId[0]), edges=latest(history.edges,e=>e.edgeId);
 const sites=new Map(),actions=[];
 function visit(k){
  if(sites.has(k))return;
  const node=nodes[k].node;
  sites.set(k,{thunk:node.type==='thunk',version:nodes[k].nodeId[2],time:node.result?.[0],kids:[],items:''});
  const trace=(node.trace||[]).map(id=>edges[id].edge);
  for(let j=0;j<trace.length;j++){
   const e=trace[j],b=e.target[0],t=e.action.type,n=trace[j+1];
   const pair=t==='put'&&n?.action.type==='force'&&n.target[0]===b;
   const ids=node.trace.slice(j,j+(pair?2:1));
   actions.push({a:k,b,t:pair?'putForce':t,ids});
   if(pair)j++;
  }
  trace.forEach(e=>visit(e.target[0]));
 }
 visit('demand');
 const rows=s.trim().split('\n').map(x=>x.split(' '));
 for(const [group,k,letters,...kids] of rows){
  Object.assign(sites.get(k),{group,items:letters==='-'?'':letters,kids});
 }
 const put=(k,x,y,z,layer)=>Object.assign(sites.get(k),{x,y,z,layer});
 rows.filter(r=>r[0]==='list').forEach(([,k],j)=>put(k,(j-4)*3.6,-4,14,0));
 put('(nilList)',16,-1,7,1);put('convert',-15,1,7,1);
 put('end',15,-3,-12,3);put('demand',-15,6,-20,4);
 for(const output of [false,true]){
  let leaf=0;
  function branch(k,producer){
   const v=sites.get(k),[l,r]=v.kids,z=output?-24:0;
   let x,y;
   if(l){
    const gap=k.split('-')[0],a=branch(l,gap+'-CL'),b=branch(r,gap+'-CR');
    x=(a.x+b.x)/2;y=Math.max(a.y,b.y)+3.25;
    for(let j=1;j<=2;j++)put(gap+(output?'-orec':'-rec')+j,x+(j===1?-1:1),y,output?-19:7,output?4:1);
   }else{x=(leaf++-3.5)*4;y=-4}
   put(k,x,y,z,output?4:2);
   if(!output){
    let next=producer,d=-6;
    while(next!=='end'){
     put(next,x,y,d,3);d-=1.62;
     next=sites.get(next).kids[0];
    }
   }
   return v;
  }
  branch(rows.find(r=>r[0]===(output?'output':'input'))[1],'sort');
 }
 for(const [k,v]of sites)if(v.layer===undefined)throw Error('Unplaced '+k);
 const answer=rows.filter(r=>r[0]==='output'&&r[2]!=='-').map(r=>r[2]);
 return {sites,actions,answer};
});
const groups=['Input list','Conversion','Input tree','Sort and streams','Output demand'];
const letters='ABCDEFGHIJKLMNOPQRSTUVW';
let frame=0,selected='sort',letter='B',yaw=.87,pitch=.48,zoom=1,drag;
const cam=new OrthographicCamera(-1,1,1,-1,.1,300);
const spans=['#8daebf','#70ccde','#89dc96','#66dcf0','#95dfaa'];
const enabled=groups.map((label,i)=>{
 const l=document.createElement('label'),box=document.createElement('input');
 box.type='checkbox';box.checked=true;box.oninput=draw;
 l.append(box,' '+label);$('Layers').append(l);return box
});
function pick(k){
 selected=k;enabled[frames[frame].sites.get(k).layer].checked=true;update()
}
for(const ch of letters){
 const el=document.createElement('button');el.textContent=ch;
 el.onclick=()=>{letter=ch;pick([...frames[frame].sites].find(([,v])=>v.group==='output'&&v.items.includes(ch))[0])};
 $('Letters').append(el)
}
function update(){
 const {sites,actions,answer}=frames[frame],v=sites.get(selected),old=frames[0].sites.get(selected);
 for(const b of $('Letters').children)b.setAttribute('aria-pressed',b.textContent===letter);
 for(const i of [0,1])$(i).setAttribute('aria-pressed',frame===i);
 $('Name').textContent=selected;
 $('Result').textContent=groups[v.layer]+' · '+(v.items?v.items.split('').join(' '):v.thunk?'thunk':'cell');
 $('State').textContent='Version '+v.version+(v.time?' · result t'+v.time:'')+(frame?(v.thunk?(v.time===old.time?' · cached result retained':' · new result'):(old.version===v.version?' · same version':' · new version')):'');
 $('Edges').replaceChildren();
 for(const {a,b,t,ids}of actions)if(a===selected||b===selected){
  const item=document.createElement('button'),to=a===selected?b:a;
  item.textContent=(a===selected?'→ ':'← ')+to+' · '+t+' #'+ids.join(' + #');
  item.onclick=()=>pick(to);$('Edges').append(item)
 }
 $('Answer').textContent='Output   '+answer.map(t=>'['+t.split('').join(' ')+']').join('  ');
 draw()
}
function draw(){
 const {sites,actions}=frames[frame],w=svg.clientWidth,h=svg.clientHeight;
 if(!w||!h)return;
 const gap=+$('Depth').value/100;
 cam.position.set(Math.sin(yaw)*Math.cos(pitch)*100,Math.sin(pitch)*100,Math.cos(yaw)*Math.cos(pitch)*100);
 cam.lookAt(0,0,0);cam.updateMatrixWorld();
 const active=[...sites].filter(([,v])=>enabled[v.layer].checked);
 const coords=active.map(([,v])=>new Vector3(v.x,v.y,v.z*gap).applyMatrix4(cam.matrixWorldInverse));
 const extent=key=>{const vs=coords.map(v=>v[key]);return [Math.min(...vs),Math.max(...vs)]};
 const [x,X]=extent('x'),[y,Y]=extent('y');
 const scale=zoom*Math.min((w-88)/Math.max(12,X-x),(h-118)/Math.max(10,Y-y));
 const positions=new Map(active.map(([k],j)=>{const v=coords[j];return [k,[w/2+(v.x-(X+x)/2)*scale,h/2-9-(v.y-(Y+y)/2)*scale,v.z]]}));
 const rad=Math.max(3.6,Math.min(8,scale*.39));
 let out='<defs><radialGradient id="msOrb" cx="30%" cy="25%" r="75%"><stop stop-color="#8ed5ef"/><stop offset="1" stop-color="#286583"/></radialGradient></defs>';
 function line(a,b,c,width,opacity,dash='',kind=''){
  if(!positions.has(a)||!positions.has(b))return;
  const [u,v]=positions.get(a),[m,n]=positions.get(b),d=Math.hypot(m-u,n-v);
  if(d<1)return;
  const len=Math.max(0,d-rad-1),pf=kind==='putForce';
  out+='<g transform="translate('+u+' '+v+') rotate('+Math.atan2(n-v,m-u)*180/Math.PI+')" opacity="'+opacity+'">';
  const shaft=(color,size)=>'<path d="M0 0H'+len+'" stroke="'+color+'" stroke-width="'+size+'" stroke-dasharray="'+dash+'"/>';
  out+=shaft(c,width);if(pf)out+=shaft('#16b995',width*.51);
  if(kind&&len>9){
   const head=(at,col,hollow)=>'<path d="M'+at+' 0l-5 -2.8v5.6z" stroke="'+col+'" fill="'+(hollow?'#10232e':col)+'"/>';
   out+=head(len,c,pf||kind==='force');
   if((pf||kind==='put')&&len>15)out+=head(len-6,'#16b995',false);
  }
  out+='</g>'
 }
 for(const [k,v]of active)for(const b of v.kids){
  const lazy=v.group==='stream';
  line(k,b,lazy?'#8ac7ff':'#91de9e',lazy?1.5:2,b==='end'?.18:.82,lazy?'4 3':'')
 }
 const primary=e=>e.t==='putForce'&&sites.get(e.b).group==='stream';
 for(const e of actions){
  const hot=e.a===selected||e.b===selected;
  if(!hot&&!primary(e)&&!$('Links').checked)continue;
  line(e.a,e.b,e.t==='put'?'#16b995':'#32c8ef',e.t==='putForce'?3.6:e.t==='force'?2:1.2,hot?1:primary(e)?.88:.16,'',e.t)
 }
 const labels=[];
 active.sort(([a],[b])=>positions.get(a)[2]-positions.get(b)[2]);
 for(const [k,v]of active){
  const [u,vv]=positions.get(k),hot=k===selected,hit=v.items.includes(letter),r=rad;
  const circle=(size,fill,stroke='none')=>'<circle r="'+size+'" fill="'+fill+'" stroke="'+stroke+'" stroke-width="2"/>';
  out+='<g data-site="'+k+'" transform="translate('+u+' '+vv+')"><title>'+k+' '+v.items+'</title>'+circle(r+3,'transparent');
  if(hit)out+=circle(r+3,'none','#ffbf55');if(hot)out+=circle(r+6,'none','white');
  out+=v.thunk?circle(r,'url(#msOrb)'):'<rect x="-'+r+'" y="-'+r+'" width="'+2*r+'" height="'+2*r+'" fill="#63b653" stroke="#a8de8f"/>';
  out+='</g>';
  const label=hot?k:v.items||(['convert','demand','sort'].includes(k)?k:'');
  if(label&&(hot||hit||$('Text').checked))labels.push([u,vv,label,hot?2:hit?1:0,spans[v.layer]]);
 }
 const boxes=[];
 for(const [u,v,label,p,c]of labels.sort((a,b)=>b[3]-a[3])){
  const half=label.length*3.6+3;
  for(const shift of [-rad-12,rad+13,-rad-26,rad+27]){
   const t=v+shift;
   if(boxes.some(([a,b,size])=>Math.abs(u-a)<size+half&&Math.abs(t-b)<14))continue;
   boxes.push([u,t,half]);
   out+='<text x="'+u+'" y="'+(t+4)+'" text-anchor="middle" pointer-events="none" font-family="monospace" font-size="12" fill="'+(p===2?'white':p?'#ffd179':c)+'" stroke="#0c1d26" stroke-width="3" paint-order="stroke">'+label+'</text>';break
  }
 }
 svg.innerHTML=out;
 $('Status').textContent=active.length+' / '+sites.size+' sites · '+actions.reduce((n,e)=>n+e.ids.length,0)+' recorded actions · '+(enabled.some(el=>!el.checked)?'filtered':'full graph')
}
for(const i of [0,1])$(i).onclick=()=>{frame=i;update()};
for(const el of document.querySelectorAll('[data-ms]'))el.onclick=()=>pick(el.dataset.ms);
for(const el of document.querySelectorAll('[data-plane]'))el.onclick=()=>{
 const plane=el.dataset.plane;
 enabled.forEach((box,i)=>box.checked=plane==='all'||i===+plane);
 if(plane==='all')$('Orbit').click();
 else{
  selected=['','','L1-binary','sort','L1-obinary'][+plane];
  if(plane==='3')angle(.65,.52);else if(plane==='4')angle(.16,.38);else angle(0,0);
  update()
 }
};
for(const k of ['Depth','Links','Text'])$(k).oninput=draw;
function angle(a,b){yaw=a;pitch=b;zoom=1;draw()}
$('Orbit').onclick=()=>angle(.87,.48);$('Front').onclick=()=>angle(0,0);$('Side').onclick=()=>angle(1.46,.09);
$('Reset').onclick=()=>{enabled.forEach(el=>el.checked=true);$('Depth').value=135;$('Text').checked=$('Links').checked=true;letter='B';selected='sort';frame=0;angle(.87,.48);update()};
svg.onpointerdown=e=>{drag=[e.clientX,e.clientY,yaw,pitch,e.target.closest('[data-site]')?.dataset.site];svg.setPointerCapture(e.pointerId)};
svg.onpointermove=e=>{if(!drag)return;yaw=drag[2]-(e.clientX-drag[0])*.008;pitch=Math.max(-1.5,Math.min(1.5,drag[3]+(e.clientY-drag[1])*.008));draw()};
svg.onpointerup=e=>{if(drag?.[4]&&Math.hypot(e.clientX-drag[0],e.clientY-drag[1])<5)pick(drag[4]);drag=null};
svg.onpointercancel=()=>drag=null;
svg.onwheel=e=>{e.preventDefault();zoom=Math.max(.55,Math.min(3,zoom*Math.exp(-e.deltaY*.001)));draw()};
new ResizeObserver(draw).observe(svg);update()
