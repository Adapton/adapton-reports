import {scopeControls} from '../dcg-controls.js';
import {settled} from '../023/settled.js';
const $=id=>document.getElementById(id);
const [original,paired]=await Promise.all(['results','multi'].map(s=>fetch(s+'.json').then(r=>r.json())));
let frames,events,edges,history,names,sites,depth,traceData,lines=9,pair=0,activeLine=3,serial=0,advance,cycling=false;
const menu=scopeControls($('traceControls'),n=>{lines=n;pair=0;edit=0;switchClient()},i=>choose(i*2))
const cache=new Map()

function load(trace){
 traceData=trace
 edges=trace.edges
 // Use the exact reachable actions at the preceding demand. Prepend them
 // for the existing event walker and settled-frame edge comparison.
 const ids=trace.checkpoints[edit]
 events=ids.map(edgeId=>({type:'addEdge',edgeId}))
 frames=trace.frames.map(f=>f.slice())
 frames[edit][0]=events.length
 for(const [type,id,metaTime,outcome] of trace.movies[edit]){
   const e={type,metaTime,outcome}
   if(edges[id])e.edgeId=id
   else e.nodeId=[id]
   events.push(e)
 }
 frames[edit+1][0]=events.length

history={events,edges:Object.entries(edges).map(([edgeId,[a,b]])=>({edgeId,edge:{source:[a],target:[b]}}))};
const reachable=i=>new Map(trace.checkpoints[i].flatMap(id=>edges[id].slice(0,2)).map(k=>[k,1]))
sites=[reachable(edit),reachable(edit+1)]
names=new Set([...sites[0].keys(),...sites[1].keys()]);
names.delete('Here');


depth=new Map([[trace.root,0]]);
for(const [a,b,t] of Object.values(edges))if(t==='force'&&depth.has(a))depth.set(b,depth.get(a)+1);
}
const row=k=>Number(k.match(/\d+/)?.[0]||0);
const src=['','let x = 0','x + 1','let x = 1','x + 1','x + 1','let x = true','x + 1','let x = 2','x + 1'];
let client='general',edit=0,index=0,timer,angle=.65,selected='scope(L4-step)',flat=false;
const text=(x,y,s,c='#deedf4',size=16)=>`<text x="${x}" y="${y}" fill="${c}" font-size="${size}">${s}</text>`;
const line=(a,b,c,dash='',w=1.5)=>`<path d="M${a}L${b}" fill="none" stroke="${c}" stroke-width="${w}" stroke-dasharray="${dash}"/>`;
function replay(){
 const start=frames[edit][0],stop=frames[edit+1][0],last=index>stop-start;
 const active=new Set(),dirty=new Set(),repair=new Set(),changed=new Set(),stack=[];
 const answer=frames[edit].slice();
 let ev={},signals=0;
 for(let i=0;i<Math.min(start+index,stop);i++){
  const e=events[i],id=e.edgeId,k=e.nodeId?.[0];
  if(e.type==='addEdge'&&edges[id][0]!=='Here')active.add(id);
  if(e.type==='removeEdge')active.delete(id);
  if(i<start)continue;
  ev=e;
  if(e.type==='edgeSignaled'){dirty.add(id);signals++}
  if(['removeEdge','edgeAligned','updateEdge'].includes(e.type))dirty.delete(id);
  if(e.type==='forceBegin')stack.push(id);
  if(e.type==='forceEnd'&&stack.pop()!==id)throw Error('Force order');
  if(e.type==='repairBegin')repair.add(k);
  if(e.type==='repairEnd')repair.delete(k);
  // This engine emits addNode for changed cell versions. Step thunks return unit.
  if(e.type==='pokeNode'||(e.type==='addNode'&&k.endsWith('value)')))changed.add(k);
  if(e.type==='addNode'&&k.startsWith('out')){
   answer[row(k)]=frames[edit+1][row(k)];
   if(answer[row(k)]!==frames[edit][row(k)])changed.add(k)
  }
 }
 if(last){
  active.clear();traceData.checkpoints[edit+1].forEach(id=>active.add(id))
 }
 const final=last?settled(history,start,stop,{repair,actions:[...active].map(id=>({ids:[id]}))},sites[0],sites[1],new Set(traceData.changes[edit])):null;
 return {active,dirty,repair,answer,signals,stack,ev:last?{}:ev,final}
}
function draw(){
 const {active,dirty,repair,answer,signals,stack,ev,final}=replay();
 const edge=edges[ev.edgeId],focus=edge?.slice(0,2)||[ev.nodeId?.[0]];
 const removed=edit%2===0?index>0:index===0;
 const y=i=>100+i*49;
 const project=(x,y,z)=>[Math.round(165+(x-165)*Math.cos(angle)+z*Math.sin(angle)),Math.round(y-z*.087)];
 const pos=new Map();
 let svg='',nodes='',arrows='';
 const x=flat?390:20;
 svg+=`<g transform="translate(${x} 0) scale(${Math.cos(angle)} 1)"><rect x="0" y="70" width="344" height="${508+(lines-9)*49}" rx="12" fill="#10242e" stroke="#496773"/>`;
 svg+=text(16,103,'SOURCE     ·     BINDING','#8bead7',15);
 for(let i=1;i<=lines;i++){
  const target=answer[i],ty=target<0?'#ff9070':'#ffd181',blank=i===activeLine&&removed;
  if(i===activeLine||i===row(selected))svg+=`<rect x="5" y="${y(i)-26}" width="334" height="39" rx="6" fill="${i===activeLine?'#493f32':'#254b56'}"/>`;
  svg+=text(14,y(i),i,'#91adba')+text(66,y(i),blank?'· removed':src[1+(i-1)%9],blank?'#ffbd72':'#f3faff',20);
  if(target){
   svg+=text(225,y(i),'L'+Math.abs(target)+(target<0?' error':' Int'),ty,17);
   if($('links').checked)svg+=`<path d="M63 ${y(i)-6} Q${i===5?0:26} ${(y(i)+y(Math.abs(target)))/2} 109 ${y(Math.abs(target))+5}" stroke="${ty}" stroke-dasharray="4 3" stroke-width="2" fill="none"/>`
  }
 }
 svg+='</g>';
 if(!flat){
  for(const k of names){
   const i=row(k),tree=k.endsWith('-node)');
   if(tree&&!$('tree').checked)continue;
   const z=tree?1370-depth.get(k)*60:k.startsWith('src')?340:k.endsWith('step)')?478:k.startsWith('out')?946:
    k.startsWith('export')?795:k.startsWith('context')?(k.endsWith('(/)')?725:852):606;
   const v=project(165,y(i)+(tree?5:k.endsWith("(/0)")?-13:k.endsWith("(/1)")?16:0)+(i===0?22:19),z);pos.set(k,v);
   if(k.startsWith('src'))svg+=line([x+344*Math.cos(angle),y(i)-6],v,'#88acc466');
  }
  for(const [z,t]of [[340,'input'],[478,'check'],[606,'scope'],[773,client==='general'?'trie':'export'],[946,'result'],[1190,'force tree']]){
   if(z<1000||$('tree').checked)svg+=text(project(165,0,z)[0]-20,27,t,'#9ac9d6',14)
  }
  for(const id of active){
   const [a,b,t]=edges[id],p=pos.get(a),q=pos.get(b);
   if(!p||!q)continue;
   const status=final?.edgeDiff.get(id),hot=id===ev.edgeId;
   const c=hot?'#8affec':dirty.has(id)?'#f06ecb':status==='cleaned'?'#5edaff':status==='new'?'#8be78e':t==='put'?'#16b995':edges[id][3]?'#dcadff':'#32c8ef';
   const dx=q[0]-p[0],dy=q[1]-p[1],len=Math.hypot(dx,dy)-11;
   const tip=d=>`<path d="M${d} 0l-8 -4v8Z" stroke="${c}" fill="${t==='force'?'#142938':c}"/>`;
   arrows+=`<g transform="translate(${p}) rotate(${Math.atan2(dy,dx)*180/Math.PI})" opacity="${hot||dirty.has(id)||status||[a,b].includes(selected)?1:t==='force'?.58:.33}">${line([0,0],[len,0],c,status==='cleaned'?'5 3':'',hot?4:t==='force'?2.5:1.6)}${tip(len)}${t==='put'?tip(len-10):''}</g>`
  }
  for(const [k,p]of pos){
   const thunk=traceData.nodes[k],diff=final?.diff.get(k);
   if(k.startsWith('context')||k.startsWith('export')){
    const label=k.startsWith('export')?'x'+row(k):k.split('(')[1].slice(0,-1);
    svg+=text(p[0]+11,p[1]+4,label,'#e1c1ff',13)
   }
   const ring=(r,c)=>`<circle r="${r}" fill="none" stroke="${c}" stroke-width="2.5"/>`;
   nodes+=`<g data-key="${k}" transform="translate(${p})"><title>${k}</title>${thunk?'<circle r="9" fill="#5aafd8"/>':'<rect x="-8" y="-8" width="16" height="16" fill="#83c85a"/>'}${diff?ring(13,diff==='changed'?'#ff9865':'#cf9aff'):''}${repair.has(k)?ring(13,'#e6b775'):''}${focus.includes(k)?ring(17,'#8affec'):''}${selected===k?ring(20,'white'):''}</g>`
  }
 }
 $('scene').innerHTML=svg+arrows+nodes;
 $('count').textContent=index+' / '+$('seek').max;
 $('seek').value=index;
 $('event').textContent=final?'Settled · stack empty · '+final.summary:
  (ev.type?'t'+ev.metaTime+' '+ev.type+' · '+(edge?'#'+ev.edgeId+' '+edge[0]+' → '+edge[1]+' '+edge[2]:ev.nodeId[0]):'Before edit')+' · '+signals+' signals · stack '+stack.length;
 $('details').textContent=flat?'Binding labels show the most recently published result for each use.':selected+'  ·  '+[...active].filter(id=>edges[id].slice(0,2).includes(selected)).map(id=>{const [a,b,t,proj]=edges[id];return '#'+id+' '+a+' → '+b+' '+t+(proj?' '+proj:'')}).join('   ·   ');
}
function pause(){clearTimeout(advance);cycling=false;$('cycle').textContent='Play all pairs';clearInterval(timer);timer=null;$('play').textContent='Play'}
function go(i){pause();index=Math.min(+$('seek').max,Math.max(i,0));draw()}
function choose(i){
 edit=i;pair=Math.floor(i/2);activeLine=traceData.edits[pair]
 load(traceData);menu(lines,traceData.edits,pair)
 $('seek').max=frames[i+1][0]-frames[i][0]+1;
 $('remove').textContent='Remove L'+activeLine
 $('restore').textContent='Restore L'+activeLine
 $('write').textContent='Redirect L'+(activeLine+1)
 selected='scope(L'+(activeLine+1)+'-step)'
 for(const [j,k]of ['remove','restore'].entries())$(k).setAttribute('aria-pressed',j===i%2);
 $('scene').setAttribute('viewBox','0 0 1060 '+(590+(lines-9)*49))
 go(0)
 const stage=$('stage')
 stage.scrollTop=((activeLine*49+110)/1060)*$('scene').clientWidth-stage.clientHeight*.4
}
$('remove').onclick=()=>choose(pair*2);$('restore').onclick=()=>choose(pair*2+1);
$('play').onclick=()=>{if(timer||cycling)return pause();play(false)}
$('cycle').onclick=()=>{if(cycling)return pause();choose(0);play(true)}
function play(all){
 if(index===+$('seek').max)go(0)
 cycling=all
 if(all)$('cycle').textContent='Stop sequence'
 $('play').textContent='Pause'
 timer=setInterval(()=>{
  index=Math.min(+$('seek').max,index+ +$('pace').value);draw()
  if(index===+$('seek').max){
   clearInterval(timer);timer=null
   if(cycling&&edit+1<traceData.movies.length)advance=setTimeout(()=>{choose(edit+1);play(true)},650)
   else pause()
  }
 },85)
}
$('seek').oninput=e=>go(+e.target.value);$('next').onclick=()=>go(index+1);$('prev').onclick=()=>go(index-1);$('end').onclick=()=>go(Infinity);
for(const [id,type]of [['signal','edgeSignaled'],['repair','repairBegin'],['write','addNode']])$(id).onclick=()=>go(1+events.slice(frames[edit][0]).findIndex(e=>e.type===type&&(id!=='write'||e.nodeId[0]==='out'+(activeLine+1))));
$('source').onclick=()=>{flat=true;angle=0;draw()};$('view3').onclick=()=>{flat=false;angle=.65;draw()};
$('links').onchange=$('tree').onchange=draw;
let drag;
$('scene').onpointerdown=e=>{
 const k=e.target.closest('[data-key]')?.dataset.key;
 if(k){selected=k;draw();return}
 if(!flat){drag=[e.clientX,angle];$('scene').setPointerCapture(e.pointerId)}
};
$('scene').onpointermove=e=>{if(drag){angle=Math.max(.46,Math.min(.69,drag[1]+(e.clientX-drag[0])*.003));draw()}};
$('scene').onlostpointercapture=()=>drag=null;
async function switchClient(){
 pause();const token=++serial
 const end=index>0&&index===+$('seek').max;
 client=$('client').value;
 const key='replays/2d-'+client+'-'+lines+'.json'
 if(!cache.has(key))cache.set(key,fetch(key).then(r=>r.json()))
 const next=await cache.get(key)
 if(token!==serial)return
 traceData=next
 $('stage').dataset.dcgLegend=client==='general'?'scopeGeneral':'scope';
 choose(edit);
 if(end)go(Infinity);
 plot()
}
$('client').onchange=switchClient;
function plot(){
 $('method').value=client;
 const width=+$('names').value;
 const rows=width?paired.filter(r=>r.w===width):original;
 const data=rows.filter(r=>r.client===client&&r.n===+$('size').value),r=data.find(r=>r.k===+$('level').value);
 const other=rows.find(o=>o.client!==client&&o.n===r.n&&o.k===r.k);
 const horizon=+$('horizon').value;
 $('plot').setAttribute('aria-label','Cumulative CPU milliseconds through '+horizon+' edits for fresh, '+client+' and '+other.client);
 const max=Math.max(r.f[horizon],r.a[horizon],other.a[horizon]),ratio=x=>x.toFixed(2)+'×';
 let s='';
 for(let i=0;i<=4;i++)s+=line([75,205-i*46],[655,205-i*46],'#36505c')+text(4,210-i*46,(max*i/4000).toFixed(1),'#bed2db',13)+text(73+i*144,229,i*horizon/4,'#bed2db',13);
 for(const [curve,c]of [[r.f,'#ffcf84'],[r.a,'#8bead7'],[other.a,'#dcadff']])s+='<polyline '+(curve===other.a?'stroke-dasharray="6 5" ':'')+'stroke="'+c+'" stroke-width="3" fill="none" points="'+curve.slice(0,horizon+1).map((v,i)=>[75+i*576/horizon,205-184*v/max].join(',')).join(' ')+'"/>';
 $('plot').innerHTML=s;
 $('readout').textContent='CPU ms vs edits · first answer '+(r.f[0]/1000).toFixed(3)+' ms fresh / '+(r.a[0]/1000).toFixed(3)+' ms '+client+' · '+(r.cross==null?'no lead through 128':'sustained lead at edit '+r.cross);
 const badge=(v,c)=>'<span class="badge" style="background:'+c+'">'+v+'</span>';
 const crossing=x=>badge(x,x<=1?'#76f4ae':x<=5?'#73d9b1':x<=10?'#82cbff':x<=20?'#ffd98a':x>50?'#ff918a':'#ffb07a');
 const speed=x=>badge(ratio(x),x>10?'#76f4ae':x>=5?'#73d9b1':x>=2?'#82cbff':x<.5?'#ff918a':x<.95?'#ffd98a':'#bdcdd4');
 $('pairRows').innerHTML=paired.filter(d=>d.n===r.n&&d.client===client).map(d=>{
  const peaks=d.byEdit[$('direction').value]||d.worst;
  return '<tr>'+['K'+d.k,d.w,ratio(d.a[0]/d.f[0]),crossing(d.cross),...[8,32,128].map(i=>speed(d.f[i]/d.a[i])),...peaks].map(x=>'<td>'+x+'</td>').join('')+'</tr>'
 }).join('');
 $('original').innerHTML=original.filter(d=>d.n===r.n&&d.client===client).map(d=>'<tr class="'+(d===r?'pick':'')+'">'+[d.k,ratio(d.a[0]/d.f[0]),d.cross??'—',ratio(d.f.at(-1)/d.a.at(-1)),...d.worst.slice(0,3)].map(x=>'<td>'+x+'</td>').join('')+'</tr>').join('')
}
$('method').onchange=()=>{$('client').value=$('method').value;switchClient()};
$('horizon').onchange=$('names').onchange=$('direction').onchange=$('size').onchange=$('level').onchange=plot;switchClient();

const spatialFrame=$('spatial').querySelector('iframe')
function viewSpatial(on){
 pause()
 $('movie').hidden=on;$('spatial').hidden=!on
 $('three').setAttribute('aria-pressed',String(on));$('two').setAttribute('aria-pressed',String(!on))
 if(on)spatialFrame.src='../027/gallery.html?embed=1&scene='+$('client').value+'&lines='+lines+'&pair='+pair
 else {
  const key=spatialFrame.contentDocument?.querySelector('#tabs [aria-pressed=true]')?.dataset.mode
  if(key){
   const doc=spatialFrame.contentDocument
   lines=Number(doc.getElementById('lines')?.value)||lines
   pair=Number(doc.getElementById('pair')?.value)||0
   edit=pair*2+(doc.getElementById('restore')?.getAttribute('aria-pressed')==='true'?1:0)
   $('client').value=key;switchClient()
  }
  spatialFrame.removeAttribute('src')
 }
}
spatialFrame.onload=()=>{
 const body=spatialFrame.contentDocument?.body
 if(body&&spatialFrame.hasAttribute('src'))new ResizeObserver(()=>{spatialFrame.style.height=Math.ceil(body.getBoundingClientRect().height+4)+'px'}).observe(body)
}
$('two').onclick=()=>viewSpatial(false)
$('three').onclick=()=>viewSpatial(true)
if(location.hash==='#3d')viewSpatial(true)
