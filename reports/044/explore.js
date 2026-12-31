const $=id=>document.getElementById(id);
for(const h of document.querySelectorAll('h2')){
 const a=document.createElement('a'),btn=document.createElement('button');
 a.href='#'+h.id;a.textContent='#';a.setAttribute('aria-label','Link to '+h.textContent);
 btn.textContent='copy link';
 btn.onclick=async()=>{try{await navigator.clipboard.writeText(a.href);btn.textContent='copied';setTimeout(()=>btn.textContent='copy link',1600)}
 catch{prompt('Copy this section URL',a.href)}};
 h.append(a,btn)
}
const names={"fresh": "Fresh/vector", "ceal": "CEAL/mrope", "mrope": "Adapton/mrope", "level": "Adapton/levelTree"};
const clients=Object.keys(names),data={},chart=$('chart'),med=a=>a.slice().sort((x,y)=>x-y)[Math.floor(a.length/2)];
const sum=a=>a.reduce((x,y)=>x+y,0);
const chartOptions=axes44.controls('chart',draw);
function draw(){
 const rows=data[$('run').value]?.filter(x=>x.n===+$('size').value&&(!+$('seed').value||x.seed===+$('seed').value));
 if(!rows)return;
 const idx=+$('edit').value,m=$('metric').value,count=m==='signals'||m==='bodies';
 const group=(c,k)=>rows.filter(x=>x.client===c&&x[k]).map(x=>x[k]);
 const fmt=a=>med(a).toFixed(2)+(a.length>1?'<small>'+Math.min(...a).toFixed(2)+' – '+Math.max(...a).toFixed(2)+'</small>':'');
 $('timing').innerHTML=clients.map(c=>{
  const arr=group(c,'ns');
  return '<tr><th class="'+c+'">'+names[c]+'</th>'+[a=>a[0]/1e6,a=>sum(a.slice(1))/128000,a=>sum(a)/1e6].map(f=>'<td>'+fmt(arr.map(f))+'</td>').join('')+'</tr>'
 }).join('');
 const shown=count?['mrope','level']:clients;
 const series=shown.map(c=>{
  const a=group(c,count?m:'ns');
  return Array.from({length:129},(_,i)=>med(a.map(t=>m==='total'?sum(t.slice(0,i+1))/1e6:count?t[i]:t[i]/1000)))
 });
 const first=m==='total'?0:1;
 const {logX,logY}=chartOptions();
 const horizontal=axes44.edits(first,128,logX);
 const vertical=axes44.range(series.flatMap(a=>a.slice(first)),logY);
 const w=chart.clientWidth,h=245,d=devicePixelRatio;
 chart.width=w*d;chart.height=h*d;
 const ctx=chart.getContext('2d');ctx.scale(d,d);
 const x=i=>53+(w-72)*horizontal.pos(i),y=v=>211-190*vertical.pos(v);
 const color=k=>getComputedStyle(document.documentElement).getPropertyValue('--'+k);
 ctx.font='12px system-ui';ctx.fillStyle=color('muted');
 ctx.textAlign='right';
 for(const v of vertical.ticks){
  ctx.fillText(axes44.label(v),46,y(v)+4,45);
  ctx.fillRect(50,y(v),w-62,.45)
 }
 ctx.textAlign='center';
 for(const i of horizontal.ticks)ctx.fillText(i,x(i),232);
 ctx.fillRect(x(Math.max(first,idx)),14,1,198);
 $('legend').innerHTML=shown.map((c,j)=>{
  const a=series[j];ctx.strokeStyle=color(({ceal:'c',mrope:'b',level:'a',fresh:'ink'})[c]);
  ctx.lineWidth=1.8;ctx.beginPath();
  for(let i=first;i<=128;i++)ctx.lineTo(x(i),y(a[i]));
  ctx.stroke();
  if(idx>=first){ctx.beginPath();ctx.arc(x(idx),y(a[idx]),4,0,Math.PI*2);ctx.fillStyle=ctx.strokeStyle;ctx.fill()}
  return '<span class="'+c+'">● '+names[c]+'</span>'
 }).join('');
 $('which').textContent=idx;
 $('detail').innerHTML=shown.map((c,j)=>'<strong class="'+c+'">'+names[c]+'</strong> '+series[j][idx].toFixed(count?0:2)+(count?'':m==='total'?' ms':' µs')).join(' · ')+
 (idx===0?' (startup)':'')+(+$('seed').value?' · Sum '+(rows[0].initial_sum+idx*99999).toLocaleString('en-US'):'');
 $('peak').onclick=()=>{const a=group('mrope','bodies')[0];$('metric').value='bodies';$('edit').value=a.indexOf(Math.max(...a.slice(1)));draw()};
 chart.onclick=e=>{$('edit').value=horizontal.nearest((e.offsetX-53)/(w-72));draw()}
}
document.querySelectorAll('#run,#size,#seed,#metric,#edit').forEach(el=>el.oninput=draw);
window.onresize=draw;matchMedia('(prefers-color-scheme:dark)').onchange=draw;
Promise.all(['runs','paired-first'].map(async k=>{data[k]=await (await fetch(k+'.json')).json()})).then(draw).catch(()=>{$('detail').textContent='Could not load the measurements. Please use the raw data links below.'});
