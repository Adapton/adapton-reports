// Uses fixed checkpoint coordinates during event playback. All sites and action IDs come from
// the expanded history. Pointer links and membership have distinct styles.
export function layers({hover,T,V,$,d,mesh,mat,rod,ball,cube,cone,ring:ringForLayer,label,pickable,outputs,graphs}){
 const triangle=new T.BufferGeometry();
 triangle.setAttribute('position',new T.BufferAttribute(new Float32Array(9),3));
 const face=new T.MeshBasicMaterial({color:0xffbf54,side:T.DoubleSide,transparent:true,opacity:.23,depthWrite:false});
 const axis=V(0,1,0);
 function tag(s,p,cls=''){const el=label(s,p);el.classList.add(...cls.split(' ').filter(Boolean))}
 function link(a,b,w,c,opacity=1){rod(a,b,w,c,opacity)}
 function action(a,b,kind,alpha,tint){
  if(a.distanceTo(b)<.65)return;
  const dir=b.clone().sub(a).normalize(),pf=kind==='putForce',force=kind==='force'||pf;
  const tip=b.clone().addScaledVector(dir,-.52);
  const blue=tint||0x20c3e1,green=tint||0x08bc99;
  if(pf){const side=V(0,0,1).cross(dir).normalize();for(const w of [-.11,.11])link(a.clone().addScaledVector(side,w),tip.clone().addScaledVector(side,w),.049,blue,alpha)}
  if(tint!==0x5edaff)link(a,tip,pf?.083:force?.09:.058,pf?green:kind==="get"||force?blue:green,alpha);
  if(force){
   const side=V(0,0,1).cross(dir).normalize();
   const q=tip.clone().addScaledVector(dir,-.59);
   const l=q.clone().addScaledVector(side,.31),r=q.clone().addScaledVector(side,-.31);
   for(const [x,y]of [[l,tip],[r,tip],[l,r]])link(x,y,.055,blue,alpha)
  }
  if(!force||pf)for(let i=0;i<(kind==='put'?2:1);i++){
   const p=tip.clone().addScaledVector(dir,pf?-.86:-.21-i*.4);
   const h=mesh(cone,mat(kind==='get'?blue:green,alpha),p,1);h.scale.set(.22,.42,.22);h.quaternion.setFromUnitVectors(axis,dir)
  }
 }
 return function draw(frame,choice,selected,movie){
  const out=outputs[frame],g=graphs[frame],order=g.order;
  const p=new Map(),family=new Map(),pointers=[],names=new Map(),path=new Map();
  const gap=+$('spread').value/100,heights=new Map(),members=new Map();
  const point=i=>V(d.points[i][1]*1.77/1e12,0,-d.points[i][2]*1.77/1e12);
  const mean=ids=>ids.reduce((v,i)=>v.add(point(i)),V()).divideScalar(ids.length);
  function place(k,ids,y,layer){
   const at=mean(ids);at.y=y*gap;p.set(k,at);family.set(k,layer);heights.set(k,y);members.set(k,ids)
  }
  const pivots={...g.pivots};
  if(movie&&!movie.link)delete pivots['solve-20-21'];
  const tracked=hover()||selected;
  const linked=pivots[tracked]??(/^(point |cons-|tail-)\d+$/.test(tracked)?Number(tracked.match(/\d+/)[0]):undefined);
  const active=linked??choice,after=String(active),id=active==='close'?0:+active;
  const pivot='cons-'+after,slot=order.indexOf(pivot);
  const reservation=g.reservations.findIndex(x=>x[1]===id);
  const call=Object.keys(pivots).find(v=>pivots[v]===id);
  const highlighted=new Set([call,pivot,'tail-'+after,'point '+id]);
  for(const [i,x,y]of d.points)if(frame!==292||i!==6)place('point '+i,[i],0,'domain');
  const leaves=Object.keys(g.members).sort((a,b)=>+a.slice(6)- +b.slice(6));
  for(const [j,k]of leaves.entries()){
   const omit=k.slice(6)+'-omit';
   place(k,g.members[k],-4,'input');place(omit,g.members[k],-2,'input');
   names.set(k,k.slice(6)+' · '+g.members[k].length);
   if(g.members[k].includes(id)){highlighted.add(k);highlighted.add(omit)}
  }
  function input(k){
   if(p.has(k))return p.get(k);
   const [l,r]=g.children[k],a=input(l),b=input(r);
   place(k,members.get(l).concat(members.get(r)),Math.min(heights.get(l),heights.get(r))-2.55,'input');
   pointers.push([k,l],[k,r]);return p.get(k)
  }
  const bottom=Object.keys(g.children).find(v=>!Object.values(g.children).flat().includes(v));input(bottom);
  order.forEach((k,i)=>{
   const s=k.slice(5),ids=[s==='close'?0:+s],h=s==='close'?20.7:17.5;
   place(k,ids,h,'list');place('tail-'+s,ids,h+1.45,'list');
   names.set(k,s==='close'?'0′':s);
   pointers.push([k,'tail-'+s]);if(i+1<order.length)pointers.push(['tail-'+s,order[i+1]])
  });
  function solve(k,depth){
   const pivot=pivots[k];
   const ids=k==='solve'?[0,23]:pivot===undefined?k.split('-').slice(1).map(Number):[pivot];
   if(pivot!==undefined)names.set(k,'P'+pivot);
   place(k,ids,1.8+depth*2.2,'solve');
   for(const child of g.calls[k])solve(child,depth+1)
  }
  solve('solve',0);
  let start=0,chunk='',index=0;
  for(const [key,xs]of out.chunks){
   const producer=key==='0'?'head':key+'-more',leaf=key+'-oelement';
   place(producer,[xs[0]],key==='0-close'?24:21.3,'index');place(leaf,xs,25.5,'index');
   names.set(leaf,key==='0-close'?'close':'C'+key);
   if(start<=slot&&slot<start+xs.length){
    chunk=key;index=slot-start;highlighted.add(producer);highlighted.add(leaf)
   }
   start+=xs.length
  }
  place('end',[0],27,'index');
  function tree(t){
   if(typeof t==='string')return t+'-oelement';
   const [key,level,left,right]=t,k=key+'-obinary',l=tree(left),r=tree(right);
   for(const [i,c]of [l,r].entries())place(key+'-orec'+(i+1),members.get(c),heights.get(c)+1.35,'index');
   place(k,members.get(l).concat(members.get(r)),Math.max(heights.get(l),heights.get(r))+2.6,'index');
   pointers.push([k,l],[k,r]);path.set(l,k);path.set(r,k);
   names.set(k,key==='0-close'?'close':key);return k
  }
  const top=tree(out.tree);place('demand',members.get(top),heights.get(top)+2.2,'index');names.set('demand','demand');
  const route=[];for(let k=chunk+'-oelement';k;k=path.get(k)){route.push(k);highlighted.add(k)}
  if(Object.keys(g.sites).some(k=>!p.has(k)))throw Error('Unplaced site');
  const visible=k=>p.has(k)&&$('show-'+family.get(k)).checked;
  const connected=k=>!movie||movie.reached.has(k);
  const focus=k=>movie?.focus.includes(k);
  const absent=movie&&!movie.point;
  if(movie){
   highlighted.clear();
   if(movie.point)highlighted.add('point 6');
   if(movie.link)highlighted.add('cons-6');
   if(movie.chunk)highlighted.add('17-oelement');
   if(!movie.link){
    names.delete('solve-20-21');
    const j=pointers.findIndex(([a,b])=>a==='tail-20'&&b==='cons-6');
    if(j>=0)pointers[j][1]='cons-21';
   }
  }
  if(linked!==undefined||movie&&call&&selected===call)for(const k of [call,pivot,'tail-'+after,'point '+id])highlighted.add(k);
  const bundles=new Map(),details=[];
  for(const [a,b,t,i] of movie?.actions||g.actions){
   const signaled=movie?.dirty.has(i);
   const now=movie?.e.edgeId===i,change=movie?.edgeDiff?.get(i);
   if(selected&&(a===selected||b===selected))details.push('#'+i+' '+a+' → '+b+' · '+t+(signaled?' · signaled':change?' · '+change:''));
   const key=a+'|'+b+(signaled?'!':'')+(change||'');let rec=bundles.get(key)||{a,b,types:new Set(),signaled,change};rec.now||=now;rec.types.add(t);bundles.set(key,rec)
  }
  const bright=0xffc361;
  if($('show-domain').checked){
   for(let x=-18;x<=18;x+=6){
    link(V(-18,0,x),V(18,0,x),.024,0x96c4cf,.3);link(V(x,0,-18),V(x,0,18),.024,0x96c4cf,.3)
   }
   const coords=order.filter(k=>!absent||k!=='cons-6').map(k=>p.get('point '+(k==='cons-close'?0:k.slice(5))));
   coords.slice(1).forEach((v,j)=>link(coords[j],v,.064,0xffcc78,.72));
   if(absent||frame===292)mesh(ringForLayer,mat(0xff9865),point(6),.53);
   if(call&&(!movie||linked!==undefined)){
    const [,a,b]=call.split('-'),tri=[a,id,b].map(point);
    tri.forEach((q,i)=>{link(q,tri[(i+1)%3],.075,bright);triangle.attributes.position.setXYZ(i,q.x,q.y,q.z)});
    triangle.attributes.position.needsUpdate=true;triangle.computeBoundingSphere();mesh(triangle,face,V(),1)
   }
   for(const [k,i]of Object.entries(pivots)){
    if(!visible(k)||(!$('columns').checked&&k!==call))continue;
    const q=point(i),end=visible('tail-'+i)?p.get('tail-'+i):p.get(k);
    for(let j=0;j<16;j++)link(q.clone().lerp(end,j/16),q.clone().lerp(end,(j+.56)/16),k===call?.048:.019,bright,k===call?.96:.34)
   }
   if($('membership').checked)for(const [k,ids]of Object.entries(g.members))if(visible(k))for(const i of ids){
    if(i===6&&absent)continue;const q=p.get('point '+i);if(q)link(p.get(k),q,i===id?.105:.04,i===id?bright:0xadc4eb,i===id?1:.63)
   }
  }
  for(const [a,b] of pointers)if(visible(a)&&visible(b)&&connected(a)&&connected(b)){
   const hot=highlighted.has(a)&&highlighted.has(b);
   link(p.get(a),p.get(b),hot?.136:.081,hot?bright:family.get(a)==='list'?0xb1cfeb:0x84dc93,.95)
  }
  for(const {a,b,types,signaled,now,change}of bundles.values()){
   if(!visible(a)||!visible(b))continue;
   const pf=types.has('put')&&types.has('force'),primary=pf&&family.get(a)==='solve';
   const hot=selected?(a===selected||b===selected):(!movie&&a===call&&b===pivot);
   if(movie?.diff){
    const x=p.get(a),y=p.get(b),kind=pf?'putForce':[...types][0];
    if(change){
     const color=change==='cleaned'?0x5edaff:0x8be78e;
     action(x,y,kind,1,color);
     if(!pf){
      const d=x.distanceTo(y),stop=Math.max(0,d-1.4);
      if(change==='cleaned'){
       for(let l=0;l<stop;l+=.94)link(x.clone().lerp(y,l/d),x.clone().lerp(y,Math.min(l+.55,stop)/d),.14,color)
      }else link(x,x.clone().lerp(y,stop/d),.091,color)
     }
    }else if(primary||hot||$('actions').checked)link(x,y,primary?.07:.03,0x79a0b3,hot?.95:primary?.61:.14);
    continue
   }
   if(signaled||now){
    const color=signaled?0xf06ecb:0x8affec;
    const kind=pf?'putForce':[...types][0];
    action(p.get(a),p.get(b),kind,1,color);
    if(!pf)link(p.get(a),p.get(b).clone().lerp(p.get(a),Math.min(.8,1.3/p.get(a).distanceTo(p.get(b)))),kind==='force'?.145:.093,color);
    continue
   }
   if(!primary&&!hot&&!$('actions').checked)continue;
   const type=pf?'putForce':[...types][0];
   if(pf&&primary)action(p.get(a),p.get(b),type,hot?1:.98);
   else if(hot)action(p.get(a),p.get(b),type,1);
   else link(p.get(a),p.get(b),.024,type==='put'?0x1ecda1:0x58bdff,.22)
  }

  if(!movie&&slot>=0&&visible(pivot)&&visible(chunk+'-oelement'))link(p.get(pivot),p.get(chunk+'-oelement'),.052,bright,.8);
  for(const [k,v] of p){
   if(!visible(k))continue;
   const domain=family.get(k)==='domain',thunk=!domain&&g.sites[k][0]==='thunk',hot=highlighted.has(k)||k===selected;
   const tail=k.startsWith('tail-'),branch=k.startsWith('solve-')&&!g.calls[k].length;
   const c=domain?bright:thunk?0x4488aa:0x55aa44,r=domain?.34:tail?.29:branch?.39:k.startsWith('cons-')?.65:.55;
   const faded=movie&&(domain?absent&&k==='point 6':!connected(k));
   if(domain&&absent&&k==='point 6')continue;
   const obj=mesh(thunk||domain?ball:cube,mat(c,faded?.13:1,true),v,r);
   if(movie){
    const halo=(color,size)=>{const o=mesh(ringForLayer,mat(color),v,size);o.userData.face=true};
    if(movie.repair.has(k))halo(0xe6b775,1.09);
    if(focus(k))halo(0x8affec,1.38);
    if(movie.diff?.has(k))halo(movie.diff.get(k)==='changed'?0xff9865:0xcf9aff,1.08);
    if(movie.reach?.has(k))tag(movie.reach.get(k)==='detached'?'−':'+',v.clone().add(V(.86,.7,0)),'treeName');
    if(k==='3-omit'&&absent&&!movie.diff)halo(0xf06ecb,.86)
   }pickable(obj,k);
   if(hot&&(!movie?.diff||k===selected)){const halo=mesh(ringForLayer,mat(k===selected?0xffffff:bright),v,r*1.5);halo.userData.face=true}
   if(movie?.diff?.has(k)&&k==='cons-6')tag('6',v,'slot');
   else if(movie&&focus(k)&&!k.startsWith('cons-'))tag(k,v,'treeName chosenName');
   else if(faded&&!hot)continue;
   else if(names.has(k)&&(hot||$('layerNames').checked||k==='demand')){
    const cons=k.startsWith('cons-');
    tag(names.get(k),v,(cons?'slot':'treeName')+(hot?' chosenName':''))
   }else if(domain&&(hot||$('layerNames').checked))tag(k.slice(6),v.clone().add(V(0,.82,0)),'domainID');
  }
  $('scope').textContent=Object.keys(g.sites).length+' DCG sites · '+g.actions.length+' action edges';
  $('phase').textContent=frame===185?'Initial answer':frame===292?'Removed 6':'Restored 6';
  if(movie){
   $('phase').textContent=movie.point?'Point 6 present':'Point 6 omitted';
   $('scope').textContent=movie.reached.size+' reachable sites · '+movie.actions.length+' actions';
   const items=outputs[movie.chunk?185:292].chunks.find(([key])=>key==='17')[1];
   $('pivotInfo').innerHTML='<h3>Point 6</h3>Input · '+(movie.point?'present':'omitted')+
    '<p>List · <strong>'+(movie.link?'20 → 6 → 21':'20 → 21')+'</strong></p><p>Chunk 17 · '+items.join(' ')+'</p>'+
    '<div class="note">'+(selected?selected+(movie.diff&&movie.versions.has(selected)?' · '+(movie.diff.get(selected)||'untouched')+(movie.reach.has(selected)?' · '+movie.reach.get(selected):''):'')+(movie.versions.has(selected)?' · v'+movie.versions.get(selected):''):'Select a site to pause and inspect')+'</div>';
   $('siteEdges').replaceChildren();
   for(const row of details){const li=document.createElement('div');li.textContent=row;$('siteEdges').append(li)}
   return {call,pivot,chunk,choice,selected}
  }
  $('reserveSeek').max=g.reservations.length;$('reserveSeek').value=Math.max(1,reservation+1);
  $('reserveCount').textContent=(reservation<0?'—':reservation+1)+' / '+g.reservations.length;
  const chunkValues=out.chunks.find(([k])=>k===chunk)?.[1]||[];
  const desc=call?'Segment '+call.slice(6).replace('-',' → '):'Endpoint';
  $('pivotInfo').innerHTML='<h3>'+(call?'Pivot ':'Point ')+(choice==='close'?'0 · close':id)+'</h3>'+desc+' · slot '+(slot+1)+' of '+order.length+
    '<p>Chunk <b>'+chunk+'</b> · offset '+index+'</p><div id="chunkText">'+chunkValues.map((v,i)=>i===index?'<mark>'+v+'</mark>':v).join('  ')+'</div><div class="note" id="treePath">Leaf → root · '+route.map(v=>v.split('-o')[0]).join(' → ')+'</div>';
  $('outExplain').textContent=(reservation<0?'No new pivot reservation for this slot.':'Reservation '+(reservation+1)+' · '+call+' allocates '+pivot+'.')+'  '+(selected?'Selected '+selected:'Click any site to inspect its recorded edges.');
  $('siteEdges').replaceChildren();
  if(selected)for(const row of details){const li=document.createElement('div');li.textContent=row;$('siteEdges').append(li)}
  return {call,pivot,chunk,choice,selected}
 }
}
