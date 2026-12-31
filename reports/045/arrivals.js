const $=id=>document.getElementById(id);
for(const h of document.querySelectorAll('h2')){
 const a=document.createElement('a'),btn=document.createElement('button');
 a.href='#'+h.id;a.textContent='#';a.setAttribute('aria-label','Link to '+h.textContent);
 btn.textContent='copy link';
 btn.onclick=async()=>{try{await navigator.clipboard.writeText(a.href);btn.textContent='copied';setTimeout(()=>btn.textContent='copy link',1600)}
 catch{prompt('Copy this section URL',a.href)}};
 h.append(a,btn)
}
const median = values => [...values].sort((a,b)=>a-b)[1]
const sum = values => values.reduce((a,b)=>a+b,0)
function elapsed(row,client,i){
 return sum(row.elapsed[client].map(run=>sum(run.slice(0,i+1))))/2e6
}
function start(data){
 const rows=(n,policy,demand)=>data.filter(r=>r.n===n&&r.policy===policy&&r.demand===demand)
 for(const [rank,label] of Object.entries({min:'Minimum',middle:'Middle',max:'Maximum',random:'Random'})){
  const matches=rows(16384,rank,'full')
  $('fullRows').innerHTML+='<tr><td>'+label+'</td>'+['fresh','rope','level','set'].map(c=>'<td>'+median(matches.map(r=>elapsed(r,c,64))).toFixed(2)+'</td>').join('')+'</tr>'
 }
 function draw(){
  const full=$('read').value==='full'
  $('mode').options[2].disabled=!full
  if(!full&&$('mode').selectedIndex===2)$('mode').selectedIndex=0
  const sample=rows(+$('size').value,$('rankChoice').value,$('read').value)
  const mid=f=>median(sample.map(f))
  const tree=$('tree').value+$('mode').value
  const clients=[tree,'fresh','set'],i=+$('edit').value
  const lines=clients.map(c=>Array.from({length:65},(_,j)=>mid(r=>elapsed(r,c,j))))
  const [cost,fresh]=lines
  const lead=cost.findIndex((v,j)=>v<fresh[j])
  const last=cost.findLastIndex((v,j)=>v>=fresh[j])
  const unchanged=mid(r=>sum(r.trace.slice(1,i+1).map(t=>t[1])))
  const merged=mid(r=>sum((r.counts[tree]||[]).slice(1,i+1).map(t=>t[1])))
  $('step').value=i
  $('stats').innerHTML='<table><tr><th>Client</th><th>Setup ms</th><th>Total ms</th><th>Speedup</th></tr>'+
   clients.map((c,j)=>'<tr><td>'+['Tree','Fresh','Set'][j]+'</td><td>'+lines[j][0].toFixed(3)+'</td><td>'+lines[j][i].toFixed(3)+'</td><td>'+mid(r=>elapsed(r,'fresh',i)/elapsed(r,c,i)).toFixed(2)+'×</td></tr>').join('')+
   '</table><p>Tree’s first lead '+(lead<0?'—':'at edit '+lead)+' · sustained lead '+(last===64?'—':'from edit '+(last+1))+'</p>'+
   'Median read length '+mid(r=>r.output[i][0])+' · unchanged reads '+unchanged+' of '+i+
   (sample[0].counts[tree]?' · internal merge emissions since setup '+merged.toLocaleString('en-US'):' · eager merges uncounted')
  plot($('chart'),lines,i,$('lx').checked,$('ly').checked)
 }
 document.addEventListener('input',draw)
 window.addEventListener('resize',draw)
 draw()
}
function plot(chart,lines,i,logX,logY){
  const n=lines[0].length-1,w=Math.max(270,chart.clientWidth),h=245
  chart.setAttribute('viewBox','0 0 '+w+' '+h)

  const x=j=>50+(w-66)*(logX?Math.log1p(j)/Math.log1p(n):j/n)
  const lo=logY?Math.min(...lines.flat()):0,hi=Math.max(...lines.flat())
  const scale=logY?Math.log:v=>v
  const y=v=>210-188*(scale(v)-scale(lo))/(scale(hi)-scale(lo))
  let svg='<g fill="currentColor" font-size="12">'
  for(let t=0;t<=4;t++){
   const v=logY?lo*(hi/lo)**(t/4):hi*t/4
   svg+='<path stroke="var(--rule)" d="M50 '+y(v)+' H'+(w-16)+'"/><text x="44" y="'+(y(v)+4)+'" text-anchor="end">'+Number(v.toPrecision(3))+'</text>'
  }
  for(const j of logX?[0,1,3,7,15,31,n]:[0,n/4,n/2,n*3/4,n])
   svg+='<text x="'+x(j)+'" y="233" text-anchor="middle">'+j+'</text>'
  svg+='<path d="M'+x(i)+' 15V210" stroke="currentColor" opacity=".5"/>'
  lines.forEach((line,j)=>{
   if(!line.length)return
   const color=['var(--a)','var(--b)','var(--c)'][j]
   svg+='<polyline fill="none" stroke="'+color+'" stroke-width="2.6" stroke-dasharray="'+['none','8 4','3 3'][j]+'" points="'+line.map((v,k)=>x(k)+','+y(v)).join(' ')+'"/><circle fill="'+color+'" cx="'+x(i)+'" cy="'+y(line[i])+'" r="4"/>'
  })
  chart.innerHTML=svg+'</g>'
}
fetch('trials.json').then(r=>r.json()).then(start).catch(()=>{$('stats').textContent='Could not load trials. Open the offline edition or serve this directory over HTTP.'})
