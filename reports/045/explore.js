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
$('cy').onchange=()=>{
 $('demo').textContent=['Cy misses the cutoff. The board reads Ada, Bea.','Cy enters the shortlist. The board stays Ada, Bea.','Cy enters the shortlist and displaces Bea. The board reads Ada, Cy.'][$('cy').selectedIndex]
}
function corrections(data){
 const med=values=>{
  const v=values.slice().sort((a,b)=>a-b),j=Math.floor(v.length/2)
  return (v[j]+v[v.length-1-j])/2
 }
 const seeds=Array.from({length:7},(_,i)=>12345+i)
 const clients=['adapton','fresh','midpoint'], names=['Level','Fresh','Midpoint']
 const cache={}
 for(const demand of ['first','10']){
  cache[demand]=clients.map((c,j)=>{
   const runs=seeds.map(seed=>data.split45rows.filter(r=>r[1]===demand&&r[2]===seed&&r[4]===c).map(r=>r[5]))
   const combine=rs=>rs[0].map((_,i)=>med(rs.map(r=>r[i])))
   const individual=runs.map(combine)
   const overall=combine(individual)
   const repair=med(runs.map(rs=>med(rs.map(r=>med(r.slice(1).map((t,i)=>t-r[i]))))))
   const row=$('matched').insertRow()
   for(const value of [demand==='first'?'First':'10%',names[j],(overall[0]/1e6).toFixed(3),(repair/1e3).toFixed(3),(overall[128]/1e6).toFixed(3)])row.insertCell().textContent=value
   return [overall,...individual].map(line=>line.map(v=>v/1e6))
  })
 }
 function refresh(){
  const i=+$('correction').value
  const lines=cache[$('demand').value].map(set=>set[$('seed').selectedIndex])
  const trees=$('which').value==='trees'
  $('freshLabel').hidden=trees
  $('position').value=i
  $('reading').textContent=lines.map((line,j)=>{
   if(j===1)return trees?'':names[j]+' '+line[i].toFixed(3)+' ms'
   const first=line.findIndex((t,k)=>t<lines[1][k])
   const last=line.findLastIndex((t,k)=>t>=lines[1][k])
   return names[j]+' '+line[i].toFixed(3)+' ms (first lead over Fresh '+(first<0?'none':first)+', sustained through 128 '+(last===128?'none':'from '+(last+1))+')'
  }).filter(Boolean).join(' · ')
  if(trees)lines[1]=[]
  plot($('repairChart'),lines,i,$('rx').checked,$('ry').checked)
 }
 for(const id of ['correction','seed','which','demand','rx','ry'])$(id).addEventListener('input',refresh)
 window.addEventListener('resize',refresh)
 refresh()
}
fetch('replacements.json').then(r=>r.json()).then(corrections)
fetch('trials.json').then(r=>r.json()).then(start).catch(()=>{$('stats').textContent='Could not load trials. Open the offline edition or serve this directory over HTTP.'})
