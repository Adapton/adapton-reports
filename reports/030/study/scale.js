
const $=id=>document.getElementById(id),pick=$('case'),pos=$('pos');

const short={
'mergesort-tree':['Merge sort · tree','Stable merge of 75 chunks arranged as a balanced tree. Remove and replace values by original slot.'],
'mergesort-list':['Merge sort · list','The same chunks and edits, merged from right to left.'],
'listtree-tree':['Conversion · tree','Concatenate the same chunks in a balanced tree, preserving input order.'],
'listtree-list':['Conversion · list','Concatenate from right to left, preserving input order.'],
'typecheck':['Type check','Eight pairs of definitions. Replace an integer, change its type, then restore it.'],
'typecheck-rename-8':['Rename · 8','Five renames across eight definitions. Demand spellings and diagnostic codes.'],
'typecheck-rename-17':['Rename · 17','Five renames across seventeen definitions. Demand spellings and diagnostic codes.'],
'typecheck-scope':['Scope','Move and shadow binders across six slots. Demand identities and diagnostic codes.'],
'QuickHull':['QuickHull · pivot','Remove pivot 6 and restore it. Demand the complete ordered hull.'],
'mergeSort-key':['Merge sort · key','Change the second key from 2 to 6 and back. Ties preserve input order.']};

const langs=['rust','ocaml'],names=[['adapton-rs','Salsa','Fresh'],['adapton-ml','Incremental','Fresh']];
const fmt=x=>(x/1000).toLocaleString('en-US',{maximumFractionDigits:2}),sum=a=>a.reduce((v,x)=>v+x,0);
function stats(rows,i,cum){
 const a=rows.map(r=>cum?sum(r.slice(0,i+1)):r[i]).sort((x,y)=>x-y);
 // Median and quartiles with linear interpolation at fractional ranks.
 const q=p=>{const r=p*(a.length-1),lo=Math.floor(r);return a[lo]+(r-lo)*(a[Math.ceil(r)]-a[lo])};
 return [q(.5),q(.25),q(.75)];
}
const styles=['abf','abf'];
const methods=(lang,k)=>(lang==='rust'?['adapton','salsa','fresh']:['optimized','incremental','fresh']).map(key=>data[lang][k][key]);
const speed=(a,b)=>b?(a/b).toFixed(Math.abs(a/b-1)<.005?4:2)+'×':'—';
let cum=true,end,series;
const workloads={
 'mergesort-tree':['Merge sort · tree','items','Merge sorted chunks in a balanced tree.'],
 'mergesort-list':['Merge sort · list','items','Merge the same chunks from right to left.'],
 'listtree-tree':['Conversion · tree','items','Join unsorted chunks in a balanced tree.'],
 'listtree-list':['Conversion · list','items','Join unsorted chunks from right to left.'],
 'typecheck-large':['Large chain','definitions','The same direct chain with a higher height limit.'],
 'typecheck':['Type check','definitions','Change a literal to a sum, change its type and restore it.'],
 'rename-27':['Rename · seed 27','definitions','Rename a used binding and demand all spellings and diagnostics.'],
 'rename-2026':['Rename · seed 2026','definitions','Use a second seeded binding graph and rename sequence.'],
 'typecheck-scope':['Scope','slots','Walk ten scope changes within a six-slot block before moving to another.'],
 'QuickHull':['QuickHull · gates','points','Remove and restore odd pivots on a parabola. Higher partitions stay fixed.'],
 'mergeSort-key':['Merge sort · key','records','Move one key across partitions and restore it. Demand all four ranges.']
};
const cases={};
for(const [k,[name,description]] of Object.entries(short))cases['short/'+k]=['Short · '+name,description];
for(const [family,[name,unit,task]] of Object.entries(workloads)){
 const keys=Object.keys(data.rust).filter(k=>k.startsWith(family+'/'));
 for(const key of keys){
  const [,n,k]=key.split('/');
  const label=name+' · '+Number(n).toLocaleString('en-US')+(+k?' · K'+k:'');
  cases[key]=[label,n+' '+unit+'. '+task+(+k?' Alternate removal and replacement at distinct slots.':'')];
 }
}
/*summary*/
const horizon=$('horizon');
function sizes(){
 const body=$('sizes'),choice=$('measure').value;
 body.replaceChildren();
 for(const [family,[label,unit]] of Object.entries(workloads)){
  const keys=Object.keys(cases).filter(k=>k.startsWith(family+'/')&&!/\/(4|8)$/.test(k));
  const row=body.insertRow();
  row.insertCell().textContent=label;
  row.insertCell().textContent=keys.map(k=>k.split('/')[1]).join(' / ')+' '+unit;
  for(const l of langs)for(const k of keys){
   const ms=methods(l,k);
   const time=rows=>choice==='repair'?stats(rows.map(r=>r.slice(1)),119,true)[0]:
       stats(rows,choice==='build'?0:120,true)[0];
   const x=time(ms[0]),y=time(ms[1]);
   const btn=document.createElement('button');
   btn.textContent=speed(y,x);
   btn.className=x<y?'a':'b';
   btn.title=cases[k][0]+' · '+l+' · '+fmt(y)+' / '+fmt(x)+' µs';
   btn.setAttribute('aria-label',btn.title+' · '+btn.textContent);
   btn.onclick=()=>{pick.value=k;cum=true;load();pos.value=choice==='build'?0:120;read();$('case').scrollIntoView({block:'center'})};
   row.insertCell().append(btn);
  }
 }
}
$('measure').onchange=sizes;
sizes();
function compare(){
 const body=$('rows'),t=+horizon.value;
 body.replaceChildren();
 for(const [k,[name]] of Object.entries(cases)){
  if(k.startsWith('short/'))continue;
  const row=body.insertRow();
  row.id='row-'+k;
  row.classList.toggle('selected',k===pick.value);
  const button=document.createElement('button');
  button.textContent=name;
  button.onclick=()=>{pick.value=k;cum=true;load();pos.value=t;read();$('case').scrollIntoView({block:'center'})};
  row.insertCell().append(button);
  for(const l of langs){
   const ms=methods(l,k),v=ms.map(r=>stats(r,t,true)[0]);
   const a=0,b=a+1;
   const wins=ms[a].filter((r,i)=>sum(r.slice(0,t+1))<sum(ms[b][i].slice(0,t+1))).length;
   const ratio=row.insertCell();
   ratio.textContent=speed(v[b],v[a]);
   if(v[a]<v[b])ratio.className='a';
   row.insertCell().textContent=wins+'/12';
   let since=t+1;
   while(since>0 && stats(ms[a],since-1,true)[0]<stats(ms[b],since-1,true)[0])since--;
   row.insertCell().textContent=since>t?'—':since;
   for(const x of v){
    const cell=row.insertCell();
    cell.textContent=fmt(x);
    if(x===Math.min(...v))cell.style.fontWeight='bold';
   }
  }
 }
}
for(const [k,[label]] of Object.entries(cases))pick.add(new Option(label,k));
pick.value=location.hash==='#typecheck'?'typecheck-large/50000/0':'mergesort-tree/8192/6';
for(const k of Object.keys(cases).filter(k=>k.startsWith('typecheck/')||k.startsWith('typecheck-large/')).sort((a,b)=>+a.split('/')[1]-b.split('/')[1])){
 const row=$('chains').insertRow();
 const btn=document.createElement('button');
 btn.textContent=Number(k.split('/')[1]).toLocaleString('en-US');
 btn.onclick=()=>{pick.value=k;cum=true;load();$('case').scrollIntoView({block:'center'})};
 row.insertCell().append(btn);
 for(const l of langs){
  const ms=methods(l,k);
  const v=ms[0][0].map((_,i)=>stats(ms[0],i,true)[0]);
  const fresh=v.map((_,i)=>stats(ms.at(-1),i,true)[0]);
  const first=v.findIndex((x,i)=>x<fresh[i]);
  const last=v.findLastIndex((x,i)=>x>=fresh[i]);
  row.insertCell().textContent=first<0?'—':first;
  row.insertCell().textContent=last===v.length-1?'—':last+1;
  const gain=row.insertCell();
  gain.textContent=speed(fresh.at(-1),v.at(-1));
  gain.className=v.at(-1)<fresh.at(-1)?'a':'b';
 }
}
for(const [key,[label]] of Object.entries(cases)){
 if(key.startsWith('short/')){
  const row=$('short-rows').insertRow();
  const btn=document.createElement('button');
  btn.textContent=label.slice(8);
  btn.onclick=()=>{pick.value=key;cum=true;load();$('case').scrollIntoView({block:'center'})};
  row.insertCell().append(btn);
  row.insertCell().textContent=data.rust[key].fresh[0].length-1;
  for(const lang of langs){
   const times=methods(lang,key).map(rs=>stats(rs,rs[0].length-1,true)[0]);
   for(const x of times){
    const cell=row.insertCell();
    cell.textContent=fmt(x);
    if(x===Math.min(...times))cell.style.fontWeight='bold';
   }
  }
 }
 const row=$('revision-rows').insertRow(),rs=data.ocaml[key],i=rs.fresh[0].length-1;
 const a=stats(rs.adapton,i,true)[0],b=stats(rs.optimized,i,true)[0];
 for(const x of [label,fmt(a),fmt(b),speed(a,b),rs.optimized.filter((r,j)=>sum(r)<sum(rs.adapton[j])).length+'/'+rs.adapton.length])row.insertCell().textContent=x;
}
horizon.onchange=compare;
compare();

function load(reset=true){
 const k=pick.value;
 end=data.rust[k].fresh[0].length-1;
 pos.max=end;if(reset)pos.value=end;
 $('desc').textContent=cases[k][1]+' '+end+' edits.';
 document.querySelectorAll('#rows tr').forEach(r=>r.classList.toggle('selected',r.id==='row-'+k));
 $('total').setAttribute('aria-pressed',cum);$('step').setAttribute('aria-pressed',!cum);
 $('plots').innerHTML='';
 series=langs.map((l,j)=>{
  const ms=methods(l,k).map(rs=>rs[0].map((_,i)=>stats(rs,i,cum)));
  const max=Math.max(...ms.flat().map(t=>t[0]))*1.05;
  const X=i=>73+371*i/end,Y=v=>221-192*v/max;
  let svg='<text x="4" y="14">µs</text>';
  for(let i=0;i<=4;i++){
   const v=max*i/4,y=Y(v);
   svg+='<path stroke="var(--line)" d="M73 '+y+'H444"/><text x="67" y="'+(y+4)+'" text-anchor="end">'+(v>=1e6?Math.round(v/1e6)+'k':v>=100000?Math.round(v/1000):fmt(v))+'</text>';
  }
  for(let i=0;i<=end;i++)if(i===end||i%Math.ceil(end/6)===0)
    svg+='<text x="'+X(i)+'" y="242" text-anchor="middle">'+i+'</text>';
  svg+='<text x="250" y="261" text-anchor="middle">Edits</text>';
  let links='';
  ms.forEach((arr,m)=>{
    const c=styles[j][m],color='var(--'+c+')';
    links+='<a href="#'+c+'" class="'+c+'">'+names[j][m]+'</a>';
    svg+='<polyline fill="none" stroke="'+color+'" stroke-linejoin="round" stroke-width="2.6" stroke-dasharray="'+({a:'none',o:'11 3 2 3',b:'7 4',f:'2 4'})[c]+'" points="'+arr.map((v,i)=>X(i)+','+Y(v[0])).join(' ')+'"/>';
    svg+='<circle id="dot'+j+m+'" r="4" fill="'+color+'" stroke="var(--bg)"/>';
  });
  const fresh=ms[2], first=ms[0].findIndex(([x],t)=>x<fresh[t][0]);
  const sustained=1+ms[0].findLastIndex(([x],t)=>x>=fresh[t][0]);
  if(cum&&sustained<=end){
    const x=X(sustained),anchor=x>320?'end':'start';
    svg+='<path stroke="var(--a)" stroke-dasharray="2 3" opacity=".75" d="M'+x+' 19V221"/><text x="'+x+'" y="14" text-anchor="'+anchor+'">Ahead from '+sustained+'</text>';
  }
  const panel=document.createElement('section');
  panel.innerHTML='<h3>'+['Rust','OCaml'][j]+'</h3><div class="keys">'+links+'</div><svg viewBox="0 0 462 268" role="img" aria-label="'+l+' '+cases[k][0]+', median microseconds by edit">'+svg+'<path stroke="var(--muted)" opacity=".55" id="guide'+j+'"/></svg><div class="out" id="out'+j+'"></div>';
  $('plots').append(panel);
  function point(e){const r=e.currentTarget.getBoundingClientRect();pos.value=Math.round(((e.clientX-r.left)*462/r.width-73)*end/371);read()}
  panel.querySelector('svg').onpointermove=point;panel.querySelector('svg').onclick=point;
  if(cum){
    const note=document.createElement('p');
    note.className='note';
    note.textContent=first<0?'No lead over Fresh through edit '+end+'.':'First lead over Fresh at '+first+'. ';
    if(sustained<=end){
      const jump=document.createElement('button');
      jump.textContent='Sustained from '+sustained;
      jump.onclick=()=>{pos.value=sustained;read()};
      note.append(jump);
    }else if(first>=0)note.append('No sustained lead.');
    panel.append(note);
  }
  return {ms,X,Y}
 });
 read()
}
function read(){
 const i=+pos.value;
 $('poslabel').textContent=i===0?'Initial build and first demand':(cum?'Through edit ':'Edit ')+i+' of '+end;
 series.forEach(({ms,X,Y},j)=>{
  $('guide'+j).setAttribute('d','M'+X(i)+' 23V221');
  $('out'+j).innerHTML='<b>'+(!i?'Initial build':(cum?'Through edit ':'Edit ')+i)+'</b> · median [Q1, Q3] in µs'+ms.map((a,m)=>{
   const [v,lo,hi]=a[i],dot=$('dot'+j+m);
   dot.setAttribute('cx',X(i));dot.setAttribute('cy',Y(v));
   return '<p><span class="'+styles[j][m]+'">'+names[j][m]+'</span><bdi>'+fmt(v)+' ['+fmt(lo)+', '+fmt(hi)+'] '+(m&&ms[0][i][0]?' · '+(v/ms[0][i][0]).toFixed(2)+'×':'')+'</bdi></p>'
  }).join('');
  $('out'+j).insertAdjacentHTML('beforeend','<p class="gain">Fresh / '+names[j][0]+' <b>'+speed(ms[2][i][0],ms[0][i][0])+'</b></p>');

 })
}
pick.onchange=()=>load();pos.oninput=read;
$('total').onclick=()=>{cum=true;load(false)};$('step').onclick=()=>{cum=false;load(false)};
load();
