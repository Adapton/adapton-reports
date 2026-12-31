(()=>{
const by=id=>document.getElementById('f'+id), names={"fresh": "Fresh/vector", "ceal": "CEAL/mrope", "mrope": "Adapton/mrope", "level": "Adapton/levelTree", "c4": "CEAL/mrope K4", "c7": "CEAL/mrope K7", "c10": "CEAL/mrope K10", "m4": "Adapton/mrope K4", "m7": "Adapton/mrope K7", "m10": "Adapton/mrope K10", "k4": "Adapton/levelTree K4", "k7": "Adapton/levelTree K7", "k10": "Adapton/levelTree K10"};
const median=a=>a.slice().sort((x,y)=>x-y)[a.length>>1];
const plot=by('plot'),slider=by('edit'),select=by('client');
let data=[],curves={},last=0;
function prepare(){
 const width=by('case').value.startsWith('matched');
 by('passLabel').hidden=!width;
 const rows=data.filter(r=>(!width||r.pass===by('pass').value)&&(r.study||'')+r.task+r.n===by('case').value&&(!+by('seed').value||r.seed===+by('seed').value));
 last=rows[0].edits;slider.max=last;
 const clients=Object.keys(names).filter(c=>rows.some(r=>r.client===c));
 const old=select.value;
 select.replaceChildren(...clients.slice(1).map(c=>new Option(names[c],c)));
 select.value=clients.includes(old)?old:clients.includes('c10')?'c10':'k10';
 const samples=c=>rows.filter(r=>r.client===c).sort((a,b)=>a.seed-b.seed).map(r=>r.elapsed);
 // One Fresh execution per seed serves every engine and width in this selection.
 const baseline=new Map();
 for(const row of rows.filter(r=>r.client==='fresh')){
  if(baseline.has(row.seed))throw Error('Duplicate Fresh/vector trial');
  baseline.set(row.seed,row.elapsed);
 }
 by('table').innerHTML=clients.map(c=>{
  const trials=samples(c),v=curves[c]=Array.from({length:last+1},(_,i)=>median(trials.map(t=>t[i])));
  const speed=median(rows.filter(r=>r.client===c).map(r=>{
   const fresh=baseline.get(r.seed);
   if(!fresh||fresh.length!==r.elapsed.length)throw Error('Missing matched Fresh/vector trial');
   return fresh[last]/r.elapsed[last];
  }));
  const ahead=v.map((x,i)=>x<curves.fresh[i]);
  const first=ahead.indexOf(true),held=ahead.lastIndexOf(false)+1;
  const mean=median(trials.map(t=>(t[last]-t[0])*1000/last));
  const typical=median(rows.filter(r=>r.client===c).map(r=>{
   const edits=r.ns.slice(1).sort((a,b)=>a-b);
   return (edits[Math.floor((edits.length-1)/2)]+edits[Math.floor(edits.length/2)])/2000;
  }));
  const columns=[v[0].toFixed(3),typical.toFixed(2),mean.toFixed(2),v[last].toFixed(3),(speed<.01?speed.toPrecision(2):speed.toFixed(2))+'×',first<0?'—':first,held>last?'—':held];
  return '<tr><th>'+names[c]+'</th>'+columns.map(x=>'<td>'+x+'</td>').join('')+'</tr>'
 }).join('');
 draw()
}
const plotOptions=axes44.controls('fplot',draw);
function draw(){
 if(!last)return;
 const i=+slider.value,c=select.value,a=curves.fresh,b=curves[c],w=plot.clientWidth,h=275,d=devicePixelRatio;
 by('which').textContent=i;by('label').textContent='— '+names[c];
 by('detail').textContent='Fresh/vector '+a[i].toFixed(3)+' ms · '+names[c]+' '+b[i].toFixed(3)+' ms · '+(b[i]<a[i]?names[c]+' leads':b[i]>a[i]?'Fresh/vector leads':'Tie');
 plot.width=w*d;plot.height=h*d;
 const ctx=plot.getContext('2d'),color=k=>getComputedStyle(document.documentElement).getPropertyValue('--'+k);
 ctx.scale(d,d);ctx.font='12px system-ui';ctx.fillStyle=color('muted');ctx.fillText('Cumulative time · ms',3,13);
 const {logX,logY}=plotOptions();
 const horizontal=axes44.edits(0,last,logX);
 const vertical=axes44.range([a[0],b[0],a[last],b[last]],logY);
 const x=j=>48+(w-70)*horizontal.pos(j),y=v=>242-211*vertical.pos(v);
 ctx.textAlign='right';
 for(const v of vertical.ticks){
  ctx.fillText(axes44.label(v),44,y(v)+4,43);
  ctx.fillRect(48,y(v),w-65,.5);
 }
 ctx.textAlign='center';
 for(const j of horizontal.ticks)ctx.fillText(j,x(j),263);
 ctx.fillRect(x(i),28,1,214);
 for(const line of [a,b]){
 ctx.strokeStyle=ctx.fillStyle=color(line===a?'ink':'a');ctx.lineWidth=2;ctx.beginPath();
 line.forEach((v,j)=>ctx.lineTo(x(j),y(v)));ctx.stroke();ctx.beginPath();ctx.arc(x(i),y(line[i]),4,0,Math.PI*2);ctx.fill()
 }
 plot.onclick=e=>{slider.value=horizontal.nearest((e.offsetX-48)/(w-70));draw()}
}
const filesToLoad=['chunks','filter-12345','filter-12346','filter-12347','scale','chunks-2','chunks-3','chunks-archive'];
Promise.all(filesToLoad.map(async file=>(await fetch(file+'.json')).json())).then(files=>{
 files.forEach((rows,i)=>{
  if(filesToLoad[i].startsWith('chunks'))for(const row of rows){
   row.study='matched';row.pass=filesToLoad[i];
  }
 });
 for(const row of files[4]){row.study='scale';row.seed=row.symbol}
 data=files.flat();for(const row of data){let ns=0;row.elapsed=row.ns.map(v=>(ns+=v)/1e6)}
 by('pass').onchange=prepare;
 by('case').onchange=()=>{
  const scale=by('case').value.startsWith('scale');
  by('seed').replaceChildren(new Option('Median','0'),...(scale?[100,101,102]:[12345,12346,12347]).map(v=>new Option((scale?'Prefix ':'Seed ')+v,v)));
  prepare();slider.value=last;draw()};by('seed').onchange=prepare;select.onchange=slider.oninput=draw;
 window.addEventListener('resize',draw);matchMedia('(prefers-color-scheme:dark)').addEventListener('change',draw);prepare()
}).catch(()=>by('detail').textContent='Could not load the data. See the filter appendix for raw samples.')
Promise.all(['histories','events'].map(async file=>(await fetch(file+'.json')).json())).then(([sessions,traces])=>{
 const task=$('historyTask'), prefix=$('historyPrefix');
 function show(){
  const session=sessions[task.selectedIndex],index=prefix.selectedIndex;
  const times=session.trials[index], trace=traces[index];
  $('historyTimes').innerHTML=Object.keys(names).filter(c=>c in times).map(c=>
   '<tr><th>'+names[c]+'</th><td>'+(times[c]/1e6).toFixed(2)+'</td><td>'+(times.fresh/times[c]).toFixed(2)+'×</td></tr>').join('');
  const events=trace.events.filter(([i])=>i<=session.edits);
  const filter=session.task==='filter';
  $('historyText').textContent=filter?'CEAL/mrope K10 created '+events.length+' new leaves. '+(events.length?'The table shows recursive entries on those edits.':'No edit entered the recursive balance function.'):'The recursive balance counts apply only to filter.';
  $('eventTable').hidden=!filter||!events.length;
  $('eventRows').innerHTML=events.map(([i,f,b])=>'<tr><th>'+i+'</th><td>'+f+'</td><td>'+b+'</td></tr>').join('');
 }
 function choose(){
  const old=prefix.value||'106';
  prefix.replaceChildren(...sessions[task.selectedIndex].trials.map((_,j)=>new Option(traces[j].prefix,traces[j].prefix)));
  prefix.value=+old<100+prefix.length?old:'100';
  show()
 }
 task.onchange=choose;prefix.onchange=show;choose()
}).catch(()=>{$('historyText').textContent='Could not load the history samples. See the replay appendix.'});
})();
