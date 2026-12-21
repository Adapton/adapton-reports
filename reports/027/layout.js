// Coordinates depend on the union of the recorded checkpoints, never on play time.
export const num=k=>Number(k.match(/\d+/)?.[0]||0);
export function region(path){
 let x=-300,z=-300,w=600;
 for(const d of path){w/=2;x+=w*(d%2);z+=w*(d>>1)}
 return [x+w/2,z+w/2,w]
}
export function layout(d,mode){
 const pos=new Map(),guides=[],labels=new Map(),plane=[],layers=new Set();
 const put=(k,g,x,y,z,l='')=>{
  if(!Object.hasOwn(d.nodes,k))return;
  pos.set(k,{p:[x,y,z],g});layers.add(g);if(l)labels.set(k,l)
 };
 const keys=Object.keys(d.nodes),edges=Object.values(d.edges),links=d.links?.[0]||{};
 const row=(xs,g,y,z,width=940)=>xs.forEach((k,i)=>put(k,g,width*((i+.5)/xs.length-.5),y,z));
 const child=(a,b)=>guides.push([a,b]);
 function tree(root,kids,g,y,dy,z,width=940){
  const items=[];
  function go(k,depth){
   const cs=kids(k);
   if(!cs.length){items.push(k);return}
   cs.forEach(c=>go(c,depth+1))
  }
  go(root,0);
  function place(k,depth){
   const cs=kids(k);
   const x=cs.length?cs.map(c=>place(c,depth+1)).reduce((a,b)=>a+b)/cs.length:width*((items.indexOf(k)+.5)/items.length-.5);
   put(k,g,x,y+dy*depth,z,depth?'':root);return x
  }
  place(root,0)
 }
 const groupBy=(xs,fn)=>{
  const m=new Map();for(const k of xs){const id=fn(k);if(!m.has(id))m.set(id,[]);m.get(id).push(k)}return m
 };
 const inputs=keys.filter(k=>/^(gap-|\d+-fork|\d+-binary|input\(\d+-binary)/.test(k));
 const roots=xs=>xs.filter(k=>!xs.some(a=>links[a]?.includes(k)));
 const kids=k=>links[k]?.length===2?links[k]:[];
 const quad=mode==='quad',hull=mode==='hull',scope=!!d.program;
 if(inputs.length){
  const root=roots(inputs)[0];
  tree(root,kids,'Input tree',quad||hull?-390:-180,quad||hull?29:22,quad||hull?0:225,quad?730:980);
  labels.set(root,'input')
 }
 if(quad){
  for(const [x,y] of d.points)plane.push([(x/65536-.5)*600,0,(y/65536-.5)*600]);
  function visit(k,call,depth){
   const cs=kids(k);
   const ids=cs.length?cs.flatMap((c,i)=>visit(c,'rec'+(i?'Right':'Left')+'('+num(k)+')',depth+1)):links[k][0].split(',').map(Number);
   const avg=j=>ids.reduce((v,i)=>v+plane[i][j],0)/ids.length;
   if(depth)put(call,'Input reduction',avg(0),cs.length?178-depth*12:49,avg(2));
   return ids
  }
  visit(roots(inputs)[0],'',0);
  const joins=keys.filter(k=>k.includes('-join('));
  for(const [path,ks]of groupBy(joins,k=>k.split('J')[1].slice(0,-1))){
   const [x,z,w]=region(path);
   ks.forEach((k,i)=>{
    const a=i*2.4,r=Math.sqrt(i)*Math.min(19,w/9);
    put(k,'Quadrant joins',x+r*Math.cos(a),294-18*path.length+(i%4)*14,z+r*Math.sin(a))
   })
  }
  for(const k of keys.filter(k=>/^Q/.test(k))){
   const [x,z]=region(k.slice(1)),y=592-(k.length-1)*47;
   put(k,'Output cells',x,y,z,k.length<3?k:'');
   put(k==='Q'?'index':'emit-'+k,'Publication',x-14,y-14,z-12,k==='Q'?'index':'')
  }
 }else if(hull){
  for(const [x,z]of d.points)plane.push([x*328,0,z*328]);
  for(const k of keys.filter(k=>k.endsWith('-omit'))){
   const p=pos.get('input-'+num(k)).p;put(k,'Input tree',p[0],p[1]+12,24)
  }
  const cs=k=>edges.filter(([a,b,t])=>a===k&&b.startsWith('solve-')&&t==='force').map(x=>x[1]);
  tree('solve',k=>[...new Set(cs(k))],'Recursive calls',330,-28,0,1150);
  d.orders[0].forEach((id,j)=>{
   const name=j===d.points.length?'close':id,x=(j/d.points.length-.5)*1100;
   put('cons-'+name,'Pivot list',x,382,0);put('tail-'+name,'Pivot list',x,398,0);
   put(name+'-more','Stream',x,427,0)
  });
  put('demand','Demand',0,692,0,'demand')
 }else if(scope){
  const small=d.program.length===9;
  const ids=keys.filter(k=>k.endsWith('-branch'));
  const root=edges.find(([a,b])=>a===d.root&&ids.includes(b))[1];
  const call=k=>k===root?d.root:k+'-visit';
  const branches=k=>[...new Set(edges.filter(([a,b,t])=>a===call(k)&&b.endsWith('-visit')&&t==='force').map(([,b])=>b.slice(0,-6)))];
  const n=d.program.length, lines=small?9:d.edits?18:Math.max(32,Math.round(Math.sqrt(n*8)));
  const cols=Math.ceil(n/lines),pitch=small?56:d.edits?31:18;
  const loc=i=>[(Math.ceil(i/lines)-(cols+1)/2)*235,0,((i-1)%lines-(lines-1)/2)*pitch];
  const minZ=-lines*pitch/2-34;
  const parents=new Map(ids.flatMap(k=>branches(k).map(c=>[c,k])));
  const levels=Math.max(1,...ids.map(k=>{let count=0;while(parents.has(k)){count++;k=parents.get(k)}return count}));
  d.program.forEach((_,i)=>plane.push(loc(i+1)));
  function branch(k,depth){
   const i=num(k),[x,,z]=loc(i);
   put(k,'Input tree',x-70,-310+depth*Math.min(small?39:23,210/levels),z,depth?'':'input');
   put('src'+i,'Input tree',x-70,-48,z);
   child(k,'src'+i);
   put(call(k),'Force tree',x,374-depth*Math.min(small?32:18,162/levels),z,depth?'':'demand');
   put('scope(L'+i+'-step)','Checks',x-72,50,z);
   put('scope(L'+i+'-value)','Environments',x-30,99,z);
   put('out'+i,'Answers',x+94,74,z);
   for(const c of branches(k)){child(k,c);branch(c,depth+1)}
  }
  branch(root,0);
  put('scope(init)','Environments',-120,84,minZ,'init');
  const env=mode==='general'?'Trie versions':'Exports';
  for(const k of keys.filter(k=>/^(export|context)/.test(k))){
   const i=num(k),[x,,z]=i?loc(i):[-120,0,minZ];
   const leaf=k.match(/\(\/(\d)\)/),exp=k.match(/x(\d)/);
   const dx=leaf?(leaf[1]==='0'?12:83):exp?(+exp[1]%4)*33:46;
   put(k,env,x+dx,leaf?120:exp?135+Math.floor(+exp[1]/4)*30:178,z,small?(leaf?'/'+leaf[1]:exp?'x':'/'):'')
  }
 }else{
  if(mode==='reverse')row(keys.filter(k=>/^\d+$|^head$/.test(k)).sort((a,b)=>num(a)-num(b)),'Source list',-240,365);
  const calls=keys.filter(k=>/^rec(Left|Right)|^outputTree\((\d+|chunkSort\(\d+\))\)$/.test(k));
  const root=d.root==='output'?'reverse':d.root;
  const cs=k=>[...new Set(edges.filter(([a,b,t])=>a===k&&calls.includes(b)&&t==='force').map(x=>x[1]))];
  tree(root,cs,'Divide and conquer',175,-27,75);
  const groups=groupBy(keys.filter(k=>/append\(|cmerge\(/.test(k)),num);
  [...groups.keys()].sort((a,b)=>a-b).forEach((id,i)=>{
   const x=((i+.5)/groups.size-.5)*940;
   groups.get(id).forEach((k,j)=>put(k,'Streams',x,-112+(j%12)*18,-55-30*Math.floor(j/12)))
  });
  row(keys.filter(k=>/input\(.*rec/.test(k)),'Conversion',-94,295);
  put('output','Demand',0,320,-275,'output')
 }
 const output=keys.filter(k=>k.includes('-obinary'));
 if(output.length){
  const root=roots(output)[0];
  tree(root,kids,'Output tree',hull?642:230,-19,hull?0:-252);
  for(const k of keys.filter(k=>/-orec/.test(k))){
   const p=pos.get(k.replace(/-orec[12]/,'-obinary'))?.p;
   if(p)put(k,'Demand',p[0]+(k.includes('orec1')?-7:7),p[1]+10,p[2]+18)
  }
 }
 const other=keys.filter(k=>!pos.has(k));
 if(other.length)row(other,'Other sites',hull?450:-207,hull?0:-120);
 return {pos,plane,labels,layers,guides}
}
