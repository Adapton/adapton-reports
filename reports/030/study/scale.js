const workloads={
 'mergesort-tree':['Merge sort · tree','items','Merge sorted chunks in a balanced tree.'],
 'mergesort-list':['Merge sort · list','items','Merge the same chunks from right to left.'],
 'listtree-tree':['Conversion · tree','items','Join unsorted chunks in a balanced tree.'],
 'listtree-list':['Conversion · list','items','Join unsorted chunks from right to left.'],
 'typecheck':['Type check','definitions','Change a literal to a sum, change its type and restore it.'],
 'rename-27':['Rename · seed 27','definitions','Rename a used binding and demand all spellings and diagnostics.'],
 'rename-2026':['Rename · seed 2026','definitions','Use a second seeded binding graph and rename sequence.'],
 'typecheck-scope':['Scope','slots','Walk ten scope changes within a six-slot block before moving to another.'],
 'QuickHull':['QuickHull · gates','points','Remove and restore odd pivots on a parabola. Higher partitions stay fixed.'],
 'mergeSort-key':['Merge sort · key','records','Move one key across partitions and restore it. Demand all four ranges.']
};
const cases={};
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
   const ms=methods(l,k),a=l==='rust'?0:1;
   const time=rows=>choice==='repair'?stats(rows.map(r=>r.slice(1)),119,true)[0]:
       stats(rows,choice==='build'?0:120,true)[0];
   const x=time(ms[a]),y=time(ms[a+1]);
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
  const row=body.insertRow();
  row.id='row-'+k;
  row.classList.toggle('selected',k===pick.value);
  const button=document.createElement('button');
  button.textContent=name;
  button.onclick=()=>{pick.value=k;cum=true;load();pos.value=t;read();$('case').scrollIntoView({block:'center'})};
  row.insertCell().append(button);
  for(const l of langs){
   const ms=methods(l,k),v=ms.map(r=>stats(r,t,true)[0]);
   const a=l==='rust'?0:1,b=a+1;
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
pick.value='QuickHull/4097/0';
horizon.onchange=compare;
compare();
