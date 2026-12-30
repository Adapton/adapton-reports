(()=>{
const by=id=>document.getElementById('f'+id), names={fresh:'Fresh Rust',c4:'CEAL · K4',c7:'CEAL · K7',c10:'CEAL · K10',m4:'Rust mrope · K4',m7:'Rust mrope · K7',m10:'Rust mrope · K10',ceal:'CEAL mrope',mrope:'Rust mrope',level:'Level · single',k4:'Level · K4',k7:'Level · K7',k10:'Level · K10'};
const median=a=>a.slice().sort((x,y)=>x-y)[a.length>>1];
const plot=by('plot'),slider=by('edit'),select=by('client');
let data=[],curves={},last=0;
function prepare(){
 const rows=data.filter(r=>(r.study||'')+r.task+r.n===by('case').value&&(!+by('seed').value||r.seed===+by('seed').value));
 last=rows[0].edits;slider.max=last;
 const clients=Object.keys(names).filter(c=>rows.some(r=>r.client===c));
 const old=select.value;
 select.replaceChildren(...clients.slice(1).map(c=>new Option(names[c],c)));
 select.value=clients.includes(old)?old:clients.includes('c10')?'c10':'k10';
 const samples=c=>rows.filter(r=>r.client===c).sort((a,b)=>a.seed-b.seed).map(r=>r.elapsed);
 const fresh=samples('fresh');
 by('table').innerHTML=clients.map(c=>{
  const trials=samples(c),v=curves[c]=Array.from({length:last+1},(_,i)=>median(trials.map(t=>t[i])));
  const speed=median(trials.map((t,j)=>fresh[j][last]/t[last]));
  const ahead=v.map((x,i)=>x<curves.fresh[i]);
  const first=ahead.indexOf(true),held=ahead.lastIndexOf(false)+1;
  const mean=median(trials.map(t=>(t[last]-t[0])*1000/last));
  const columns=[v[0].toFixed(3),mean.toFixed(2),v[last].toFixed(3),(speed<.01?speed.toPrecision(2):speed.toFixed(2))+'×',first<0?'—':first,held>last?'—':held];
  return '<tr><th>'+names[c]+'</th>'+columns.map(x=>'<td>'+x+'</td>').join('')+'</tr>'
 }).join('');
 draw()
}
function draw(){
 if(!last)return;
 const i=+slider.value,c=select.value,a=curves.fresh,b=curves[c],w=plot.clientWidth,h=275,d=devicePixelRatio;
 by('which').textContent=i;by('label').textContent='— '+names[c];
 by('detail').textContent='Fresh '+a[i].toFixed(3)+' ms · '+names[c]+' '+b[i].toFixed(3)+' ms · '+(b[i]<a[i]?names[c]+' leads':b[i]>a[i]?'Fresh leads':'Tie');
 plot.width=w*d;plot.height=h*d;
 const ctx=plot.getContext('2d'),color=k=>getComputedStyle(document.documentElement).getPropertyValue('--'+k);
 ctx.scale(d,d);ctx.font='12px system-ui';ctx.fillStyle=color('muted');ctx.fillText('Cumulative time · ms',3,13);
 const top=Math.max(a[last],b[last])*1.04,x=j=>48+(w-70)*j/last,y=v=>242-211*v/top;
 for(let j=0;j<=4;j++){const v=top*j/4;ctx.fillText(v.toFixed(top<10?2:0),2,y(v)+4);ctx.fillRect(48,y(v),w-65,.5);ctx.fillText(j*last/4,x(j*last/4)-9,263)}
 ctx.fillRect(x(i),28,1,214);
 for(const line of [a,b]){
 ctx.strokeStyle=ctx.fillStyle=color(line===a?'ink':'a');ctx.lineWidth=2;ctx.beginPath();
 line.forEach((v,j)=>ctx.lineTo(x(j),y(v)));ctx.stroke();ctx.beginPath();ctx.arc(x(i),y(line[i]),4,0,Math.PI*2);ctx.fill()
 }
 plot.onclick=e=>{slider.value=Math.round((e.offsetX-48)*last/(w-70));draw()}
}
Promise.all(['chunks','filter-12345','filter-12346','filter-12347'].map(async file=>(await fetch(file+'.json')).json())).then(files=>{
 for(const row of files[0])row.study='matched';
 data=files.flat();for(const row of data){let ns=0;row.elapsed=row.ns.map(v=>(ns+=v)/1e6)}
 by('case').onchange=()=>{prepare();slider.value=last;draw()};by('seed').onchange=prepare;select.onchange=slider.oninput=draw;
 window.addEventListener('resize',draw);matchMedia('(prefers-color-scheme:dark)').addEventListener('change',draw);prepare()
}).catch(()=>by('detail').textContent='Could not load the data. See the filter appendix for raw samples.')
})();
