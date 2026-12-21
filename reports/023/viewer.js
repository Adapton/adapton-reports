import {liftControl} from '../hull-lift.js';
import {hullMovie} from './hull-movie.js';
import {layers} from './layers.js?lift=1';
import * as T from './vendor/three.module.min.js';
const $=id=>document.getElementById(id), view=$('view'), canvas=$('world'), status=$('state');
const scene=new T.Scene(), V=(...a)=>new T.Vector3(...a), camera=new T.OrthographicCamera(-20,20,20,-20,.1,250);
const render=new T.WebGLRenderer({canvas,antialias:true,alpha:true});
render.setPixelRatio(Math.min(devicePixelRatio,2));
scene.add(new T.HemisphereLight(0xffffff,0x9dbcd6,1.9));
const sun=new T.DirectionalLight(0xfff9e8,2.2);sun.position.set(-10,32,18);scene.add(sun);
const d=await fetch('objects.json').then(r=>r.json());
const [outputs,graphs]=await Promise.all(['output','layers'].map(n=>fetch(n+'.json').then(r=>r.json())));
let detailed=true,choice=4,frame=185,traceInfo,sequence=0;
const info=new Map(d.objects.map(o=>[o.label,o])), roles=['Outer caller','Demand root','Tree continuation','Tree recursion','Pivot stream','Membership','Output chunk','Tree branch'];
const ball=new T.SphereGeometry(1,24,16),cube=new T.BoxGeometry(1.62,1.62,1.62),shaft=new T.CylinderGeometry(1,1,1,7),cone=new T.ConeGeometry(1,1,10), ring=new T.TorusGeometry(1,.09,6,24);
const materials=new Map(), group=new T.Group();scene.add(group);
function mat(c,opacity=1,lit=false){
 const k=[c,opacity,lit].join();if(!materials.has(k)){
 const M=lit?T.MeshStandardMaterial:T.MeshBasicMaterial;
 materials.set(k,new M({color:c,transparent:opacity<1,opacity,depthWrite:opacity===1}))}return materials.get(k)
}
function mesh(g,m,at,s){const a=new T.Mesh(g,m);a.position.copy(at);a.scale.setScalar(s);group.add(a);return a}
const up=V(0,1,0);
function rod(a,b,width,c,o){
 const vec=b.clone().sub(a),len=vec.length();if(!len)return;
 const m=mesh(shaft,mat(c,o),a.clone().lerp(b,.5),1);m.scale.set(width,len,width);m.quaternion.setFromUnitVectors(up,vec.normalize())
}
function arrow(a,b,kind,signal,hot){
 const dir=b.clone().sub(a).normalize(),force=kind==='force',put=kind==='put',c=signal?0xf06ecb:put?0x00ae95:0x20b5da;
 const o=hot||signal?1:.48, tip=b.clone().addScaledVector(dir,-.55);
 rod(a,tip,force?.052:.026,c,o);
 for(let i=0;i<(put?2:1);i++){
  const p=tip.clone().addScaledVector(dir,-.38*i);
  if(force){
   const v=V(1,0,0);if(Math.abs(dir.x)>.92)v.set(0,1,0);v.cross(dir).normalize();
   const w=dir.clone().cross(v);let prev;
   for(let j=0;j<=8;j++){const angle=j*Math.PI/4,q=p.clone().addScaledVector(dir,-.43).addScaledVector(v,.21*Math.cos(angle)).addScaledVector(w,.21*Math.sin(angle));
    if(prev)rod(prev,q,.026,c,o);if(j%2===0)rod(p,q,.026,c,o);prev=q}
  }else{const h=mesh(cone,mat(c,o),p.addScaledVector(dir,-.16),1);h.scale.set(.16,.33,.16);h.quaternion.setFromUnitVectors(up,dir)}
 }
}
let yaw=-.10,pitch=.28,zoom=1,selected='',index=185,playing=0,targets=[],labels=[],active,shown,focus,signals,repair,absent,current;
let translation=[0,0];
canvas.addEventListener('translateCamera',e=>{translation=e.detail;project()});
function project(){
 const w=view.clientWidth,h=view.clientHeight,extent=(detailed?Math.max(31,22*h/w):Math.max(16.8,19*h/w))/zoom;
 render.setSize(w,h,false);camera.left=-extent*w/h;camera.right=-camera.left;camera.top=extent;camera.bottom=-extent;
 const dx=translation[0]*2*extent/h,dy=translation[1]*2*extent/h;
 camera.left-=dx;camera.right-=dx;camera.top+=dy;camera.bottom+=dy;
 const cy=detailed?11*(+$("spread").value/100):1;
 camera.position.set(Math.sin(yaw)*Math.cos(pitch)*73,Math.sin(pitch)*73+cy,Math.cos(yaw)*Math.cos(pitch)*73);
 camera.lookAt(0,cy,0);camera.updateProjectionMatrix();camera.updateMatrixWorld();for(const m of group.children)if(m.geometry===ring)m.quaternion.copy(camera.quaternion);render.render(scene,camera);
 for(const [label,p]of labels){const q=p.clone().project(camera);label.style.left=(q.x+1)*w/2+'px';label.style.top=(1-q.y)*h/2+'px'}
}
function label(txt,p,hot=false){
 const e=document.createElement('span');e.textContent=txt;e.className=hot?'tag hot':'tag';$('labels').append(e);labels.push([e,p]);return e
}
function replay(){
 active=new Map();signals=new Set();repair=new Set();shown=new Map();absent=-1;
 for(let j=0;j<=index;j++){
  const e=d.events[j],id=e.edgeId,n=e.nodeId?.[0];
  if(j in d.edits)absent=Number(d.edits[j]);
  switch(e.type){
   case 'addNode':shown.set(n,e.nodeId);break;
   case 'addEdge':active.set(id,d.actions[id]);break;
   case 'removeEdge':active.delete(id);signals.delete(id);break;
   case 'edgeSignaled':signals.add(id);break;
   case 'edgeAligned':signals.delete(id);break;
   case 'repairBegin':repair.add(n);break;
   case 'repairEnd':repair.delete(n);break;
  }
 }
 current=d.events[index];focus=current.edgeId?d.actions[current.edgeId]:[current.nodeId?.[0]];
 $('seek').value=index;$('counter').textContent=(index+1)+' / '+d.events.length;
 const line=[current.type,current.edgeId?'#'+current.edgeId:'',focus.length>1?focus[0]+' → '+focus[1]:focus[0],current.outcome||''];
 status.textContent='t '+current.metaTime+'   ·   '+line.filter(Boolean).join('  ');
 $('phase').textContent=index<185?'Build':index===185?'Initial answer':index<293?'Remove point 6':'Reinsert point 6';
 rebuild()
}
let hover='';
liftControl($('lift'),rebuild);
const showLayers=layers({hover:()=>hover,T,V,$,d,mesh,mat,rod,ball,cube,cone,ring,label,pickable:(obj,key)=>{obj.userData.key=key;targets.push(obj)},outputs,graphs});
const hullScenes=await hullMovie(await fetch('expanded.json').then(r=>r.json()),graphs);
const middle=graphs[292].event-graphs[185].event+1,last=hullScenes.length-1;
let step=0,hTimer=null,moving=false;
function stopHull(){
 clearTimeout(hTimer);hTimer=null;
 $('hPlay').textContent=step===last?'↻ Replay edits':step?'▶︎ Resume':'▶︎ Play edits'
}
function hullSeek(i,manual=true){
 step=Math.max(0,Math.min(last,i));
 if(manual)stopHull();
 const s=hullScenes[step];
 $('hSeek').value=step;$('hCount').textContent=s.diff?'Diff':(step>middle?step-1:step)+' / '+(last-2);
 $('hNext').disabled=step===last;$('hBack').disabled=!step;
 $('hStage').textContent=!step?'Before removal':step<middle?'Remove 6':step===middle?'Removed 6':step<last?'Reinsert 6':'Restored 6';
 $('hMovie').classList.toggle('settled',!!s.diff);
 $('hEvent').textContent=s.diff?s.caption+(s.point?' · 20 → 6 → 21':' · 20 → 21'):s.caption;
 $('hTotals').textContent=s.diff?s.summary:s.signals+' signals · '+s.checks+' checks · '+s.aligned+' aligned this edit';
 rebuild()
}
function advanceHull(){
 hullSeek(step+1,false);
 if(step===last||step===middle&&$('hStop').checked||[10,169].includes(step)&&$('hHold').checked)return stopHull();
 const t=hullScenes[step].e.type;
 const delay=step===middle?2400:[1,10,20,40,60,120,161,169,188,201,226,286].includes(step)?900:t==='edgeSignaled'?320:t.startsWith('repair')?230:48;
 hTimer=setTimeout(advanceHull,delay/+$('hSpeed').value)
}
$('hPlay').onclick=()=>{
 if(hTimer!==null)return stopHull();
 if(step===last)hullSeek(0);
 $('hPlay').textContent='Ⅱ Pause';advanceHull()
};
$('hSeek').oninput=e=>hullSeek(+e.target.value);
$('hBack').onclick=()=>hullSeek(step-1);$('hNext').onclick=()=>hullSeek(step+1);
for(const el of document.querySelectorAll('[data-h]'))el.onclick=()=>hullSeek(+el.dataset.h);
for(const [id,left,right]of [['hSignal',10,168],['hPath',20,187],['hTail',40,200],['hChunk',60,225]])
 $(id).onclick=()=>hullSeek(step>=middle?right+1:left);
$('movieMode').onclick=()=>{
 pause();stopSequence();stopHull();selected='';detailed=true;moving=true;
 $('prototype').classList.add('output','movie');
 for(const id of ['graphMode','outputMode','movieMode'])$(id).setAttribute('aria-pressed',id==='movieMode');
 hullSeek(frame===292?middle:frame===399?last:0)
};
function rebuild(){
 if(moving){group.clear();$('labels').replaceChildren();targets=[];labels=[];traceInfo=showLayers(185,6,selected,hullScenes[step]);project();return}
 group.clear();$('labels').replaceChildren();targets=[];labels=[];
 if(detailed){traceInfo=showLayers(frame,choice,selected);project();return}
 const pos=new Map(),scale=+$('spread').value/125,point=(x,y,z=0)=>V(x/1e12,z/1e12*scale,-y/1e12);
 const context=$('caller').checked,domain=$('domain').checked;
 const snapshot=d.snapshots[index];
 if(domain){
  if(absent===6)mesh(ring,mat(0xff9966),point(...d.points[6].slice(1)),.39);
  for(let t=-12;t<=12;t+=3){rod(V(t,0,-12),V(t,0,12),.012,0x88c9d7,.25);rod(V(-12,0,t),V(12,0,t),.012,0x88c9d7,.25)}
  const pts=d.points.filter(p=>p[0]!==absent).sort((a,b)=>Math.atan2(a[2],a[1])-Math.atan2(b[2],b[1]));
  for(let j=0;j<pts.length;j++){
   const [i,x,y]=pts[j],p=point(x,y),q=point(...pts[(j+1)%pts.length].slice(1));
   rod(p,q,.052,0xf3bf68,.9);const m=mesh(ball,mat(i===6?0xff9264:0xffce75),p,(hover==='point '+i||info.get(hover)?.anchor===i)?.49:i===6?.32:.21);m.userData.key='point '+i;targets.push(m);
   if(i===6||$('names').checked||selected==='point '+i)label(i,p,i===6)
  }
 }
 if(context)shown.set('Here',['Here','Now','0']);else shown.delete('Here');
 for(const [key]of shown){
  const o=info.get(key);if(!o||snapshot&&!context&&!snapshot.sites.includes(key))continue;
  if(o.role===5&&!$('input').checked||o.role===4&&!$('stream').checked||[2,3,6,7].includes(o.role)&&!$('tree').checked)continue;
  pos.set(key,point(...o.position))
 }
 const grouped=new Map(),near=new Set(),rows=[];
 for(const [id,[a,b,k]]of active){
  if(selected&&(a===selected||b===selected)){near.add(a);near.add(b);rows.push('#'+id+' '+a+' → '+b+' · '+k)}
  if(!pos.has(a)||!pos.has(b)||snapshot&&!context&&!snapshot.edges.includes(id))continue;
  if(selected&&a!==selected&&b!==selected)continue;
  const sig=signals.has(id),hot=id===current.edgeId;
  if(!sig&&!hot&&!$(k).checked)continue;
  const key=a+'|'+b+'|'+k;let bundle=grouped.get(key)||{a,b,k,sig:false,hot:false};bundle.sig||=sig;bundle.hot||=hot;grouped.set(key,bundle)
 }
 for(const {a,b,k,sig,hot} of grouped.values()){
  const p=pos.get(a).clone(),q=pos.get(b).clone();
  if(grouped.has(a+'|'+b+'|'+(k==='put'?'force':'put'))){p.x+=k==='put'?.16:-.16;q.x+=k==='put'?.16:-.16}
  arrow(p,q,k,sig,hot)
 }
 for(const [key,p]of pos){
  const o=info.get(key),anchor=hover.startsWith('point ')?+hover.slice(6):info.get(hover)?.anchor,hot=key===hover||(anchor!==undefined&&anchor===o.anchor)||key===selected||(!selected&&focus.includes(key)),color=o.type==='box'?0x55aa44:o.type==='orb'?0x4488aa:0xb8c7d9;
  const m=mesh(o.type==='orb'?ball:cube,mat(color,selected&&!near.has(key)&&!hot?.26:1,true),p,key==='demand'?.69:.49);
  m.userData.key=key;targets.push(m);
  if(domain&&o.anchor!==undefined&&($('guides').checked||hot)){
   const [,x,y]=d.points[o.anchor];const q=point(x,y);for(let j=0;j<12;j++)rod(p.clone().lerp(q,j/12),p.clone().lerp(q,(j+.56)/12),hot?.036:.015,0xf3bf68,hot?.9:.32)
  }
  if(repair.has(key)||hot){const halo=mesh(ring,mat(repair.has(key)?0xe6b775:0xffffff),p,.78);halo.quaternion.copy(camera.quaternion)}
  if(hot||$('names').checked||key==='demand'||(!selected&&['3-omit','17-more'].includes(key)))label(key,p,hot)
 }
 $('scope').textContent=pos.size+' nodes · '+grouped.size+' arrow groups';
 $('detail').replaceChildren();
 if(selected){
  const o=info.get(selected),v=shown.get(selected);
  $('selection').textContent=selected;
  $('explainer').textContent=o?roles[o.role]+' · '+(v?'version '+v[2]:'absent')+(o.anchor!==undefined?' · anchor '+o.anchor:''):'Input coordinates · '+d.points[Number(selected.slice(6))].slice(1).join(', ');
  for(const line of rows){let a=document.createElement('div');a.textContent=line;$('detail').append(a)}
 }else{
  $('selection').textContent='Follow point 6';
  $('explainer').textContent=absent===6?'Point 6 is absent. Its membership cell is 3-omit. Watch the edge from 17-more signal.':'Choose a node to isolate its edges. Point 6 belongs to the input chunk starting at 3 and appears in the output chunk starting at 17.'
 }
 project()
}
let drag=null;const ray=new T.Raycaster();
function pick(e){
 const r=canvas.getBoundingClientRect();ray.setFromCamera(new T.Vector2(2*(e.clientX-r.left)/r.width-1,1-2*(e.clientY-r.top)/r.height),camera);
 return ray.intersectObjects(targets,false)[0]?.object.userData.key||''
}
canvas.onpointerleave=()=>{if(hover){hover='';rebuild()}};
canvas.onpointerdown=e=>{hover='';canvas.setPointerCapture(e.pointerId);drag=[e.clientX,e.clientY,yaw,pitch]};
canvas.onpointermove=e=>{
 if(!drag){const k=pick(e);canvas.title=k;if(k!==hover){hover=k;rebuild()}return}
 yaw=drag[2]-(e.clientX-drag[0])*.009;pitch=Math.max(-1.55,Math.min(1.565,drag[3]+(e.clientY-drag[1])*.009));project()
};
canvas.onpointerup=e=>{if(drag&&Math.hypot(e.clientX-drag[0],e.clientY-drag[1])<5){const k=pick(e);selected=k===selected?'':k;
 if(moving){stopHull();rebuild();drag=null;return}
 if(detailed){stopSequence();const g=graphs[frame];if(k.startsWith('cons-')||k.startsWith('tail-'))choice=k.endsWith('close')?'close':+k.split('-')[1];else if(k.startsWith('point '))choice=+k.slice(6);else if(k in g.pivots)choice=g.pivots[k];else if(k.endsWith('-oelement')||k.endsWith('-more'))choice=k.startsWith('0-close')?'close':+k.split('-')[0]}
 rebuild()}drag=null};
canvas.onpointercancel=()=>drag=null;
function magnify(f){zoom=Math.min(4,Math.max(.55,zoom*f));project()}
canvas.onwheel=e=>{e.preventDefault();magnify(Math.exp(-e.deltaY*.001))};
$('closer').onclick=()=>magnify(1.2);$('farther').onclick=()=>magnify(1/1.2);
$('top').onclick=()=>{yaw=0;pitch=Math.PI/2;project()};
$('side').onclick=()=>{yaw=0;pitch=0;project()};
$('reset').onclick=()=>{yaw=detailed?-.10:-.42;pitch=detailed?.28:.49;rebuild()};
$('clear').onclick=()=>{selected='';rebuild()};
for(const el of document.querySelectorAll('#prototype input[type=checkbox]'))el.oninput=rebuild;
function pause(){clearInterval(playing);playing=0;$('play').textContent='Play'}
function go(i){pause();stopSequence();selected='';
 if(moving)return hullSeek(i===185?0:i===292?middle:last);
 if(detailed){frame=i;choice=graphs[frame].reservations[0][1];rebuild();return}index=Math.max(0,Math.min(399,i));replay()}
$('seek').oninput=e=>go(+e.target.value);
$('prev').onclick=()=>go(index-1);$('next').onclick=()=>go(index+1);
for(const b of document.querySelectorAll('[data-frame]'))b.onclick=()=>go(+b.dataset.frame);
$('play').onclick=()=>{if(playing)return pause();if(index===399)index=-1;selected='';$('play').textContent='Pause';playing=setInterval(()=>{index++;replay();if(index===399)pause()},180)};
function stopSequence(){clearInterval(sequence);sequence=0;$('reservePlay').textContent='Play pivots'}
function choose(j){
 const steps=graphs[frame].reservations;
 choice=steps[(j+steps.length)%steps.length][1];selected='';rebuild()
}
function switchView(v){
 if(moving){stopHull();moving=false;frame=step===last?399:step>=middle?292:185}
 $('prototype').classList.remove('movie');$('movieMode').setAttribute('aria-pressed','false');
 pause();stopSequence();selected="";detailed=v;
 $('prototype').classList.toggle('output',v);
 $('graphMode').setAttribute('aria-pressed',String(!v));$('outputMode').setAttribute('aria-pressed',String(v));
 if(!v){index=frame;replay()}else{frame=index<293&&index>=292?292:index===399?399:185;choice=graphs[frame].reservations[0][1]}
 $('reset').click()
}
$('outputMode').onclick=()=>switchView(true);$('graphMode').onclick=()=>switchView(false);
$('jump').onclick=()=>{stopSequence();selected=traceInfo.call||'solve';rebuild()};
$('unselect').onclick=()=>{selected='';rebuild()};
$('reserveSeek').oninput=e=>{stopSequence();choose(+e.target.value-1)};
$('nextPivot').onclick=()=>{stopSequence();choose(+$('reserveSeek').value)};
$('backPivot').onclick=()=>{stopSequence();choose(+$('reserveSeek').value-2)};
$('reservePlay').onclick=()=>{
 if(sequence)return stopSequence();
 choose(0);$('reservePlay').textContent='Pause';
 sequence=setInterval(()=>{const j=+$('reserveSeek').value;if(j===graphs[frame].reservations.length)return stopSequence();choose(j)},1100)
};
new ResizeObserver(project).observe(view);project();replay();
function openMovie(){if(location.hash==="#quickhull-play"){$("movieMode").click();$("prototype").scrollIntoView()}}
window.addEventListener('hashchange',openMovie);openMovie();
