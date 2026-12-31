const $=id=>document.getElementById(id);
for(const h of document.querySelectorAll('h2')){
 const a=document.createElement('a'),btn=document.createElement('button');
 a.href='#'+h.id;a.textContent='#';a.setAttribute('aria-label','Link to '+h.textContent);
 btn.textContent='copy link';
 btn.onclick=async()=>{try{await navigator.clipboard.writeText(a.href);btn.textContent='copied';setTimeout(()=>btn.textContent='copy link',1600)}
 catch{prompt('Copy this section URL',a.href)}};
 h.append(a,btn)
}
$('cy').onchange=()=>{
 $('demo').textContent=['Cy misses the cutoff. The board reads Ada, Bea.','Cy enters the shortlist. The board stays Ada, Bea.','Cy enters the shortlist and displaces Bea. The board reads Ada, Cy.'][$('cy').selectedIndex]
}
const sizes=[10000,50000,100000,500000,1000000]
const demands=['first','10','25','50','100']
const labels=['First chunk','10%','25%','50%','Full']
const clients=['fresh','adapton','rope']
const names=['Fresh','Level','Mrope']
const colors=['var(--b)','var(--a)','var(--c)']
const median=a=>a.slice().sort((x,y)=>x-y)[Math.floor(a.length/2)]
const curve=rows=>rows[0].map((_,i)=>median(rows.map(row=>row[i])))
const number=x=>x.toLocaleString('en-US')
const short=n=>n===1000000?'1M':n/1000+'K'
function lead(line,fresh){
 const first=line.findIndex((v,i)=>v<fresh[i])
 const last=line.findLastIndex((v,i)=>v>=fresh[i])
 return [first===-1?'—':first,last===128?'—':last+1]
}
function study(data){
 const cases={}
 for(const n of sizes)for(const d of demands){
  const block=data.times.filter(r=>r[0]===n&&r[1]===d)
  const all=clients.map(c=>block.map(row=>row[3].filter(r=>r[1]===c).map(r=>r[2])))
  const seeds=all.map(rows=>rows.map(curve))
  const lines=seeds.map(rows=>curve(rows).map(t=>t/1e6))
  const speed=seeds.map(rows=>rows.map((v,i)=>seeds[0][i][128]/v[128]))
  const repair=all.map(rows=>median(rows.map(rs=>median(rs.map(v=>median(v.slice(1).map((t,j)=>t-v[j]))))))/1000)
  const work=clients.map(c=>data.counts.filter(r=>r[0]===n&&r[1]===d&&r[3]===c)
   .map(r=>[0,1,2].map(k=>r[4].slice(1).reduce((a,v)=>a+v[k],0))))
  cases[n+d]={lines,speed,repair,work,leads:lines.map(l=>lead(l,lines[0]))}
 }
 const widths={}
 for(const n of sizes)for(const d of demands){
  const middle=d==='first'?10:9
  widths[n+d]=[middle-1,middle,middle+1].map(k=>{
   const block=data.tune.filter(r=>r[0]===n&&r[1]===d&&r[4]===k)
   if(block.length!==3)return null
   const lines=clients.map(c=>curve(block.map(r=>curve(r[3].filter(t=>t[1]===c).map(t=>t[2])))))
   const lengths=block.flatMap(r=>r[5].slice(1))
   return {k,lengths,lines:lines.map(l=>l.map(v=>v/1e6)),totals:lines.map(l=>l[128]),leads:lines.map(l=>lead(l,lines[0])),
     leaves:block[0][5][0],lo:Math.min(...lengths),hi:Math.max(...lengths)}
  }).filter(Boolean)
 }
 function showWidths(){
  const group=widths[key()]
  const winner=(metric,entries=group,unit=null)=>{
   const group=entries
   const values=group.map(metric).filter(Number.isFinite)
   if(!values.length)return unit?'—':'none'
   return group.filter(v=>metric(v)===Math.min(...values)).map(v=>'K'+v.k).join(' & ')+(unit?' · '+(unit==='ms'?(Math.min(...values)/1e6).toFixed(2):Math.min(...values)):'')
  }
  $('widthMap').innerHTML=sizes.map(n=>{
   const entries=widths[n+$('demand').value]
   return row(['<button data-size="'+n+'" aria-pressed="'+(n===+$('size').value)+'">'+short(n)+'</button>',
    ...[1,2].flatMap(j=>[winner(v=>v.totals[j],entries,'ms'),winner(v=>v.leads[j][1],entries,'lead')])])
  }).join('')
  for(const [i,option] of Array.from($('showK').options).entries()){
   option.textContent='K'+(($('demand').value==='first'?9:8)+i)
  }
  if(group.length===3){
   const changes=group[0].lengths.filter((len,i)=>group.some(v=>v.lengths[i]!==len)).length
   $('equal').textContent=changes?('At '+changes+' of 387 matched reads, the requested prefix ends at different positions across K.'):'All 387 matched reads return identical ordered keys across K.'
  }else $('equal').textContent=''
  $('best').innerHTML=[1,2].map(j=>'<b>'+names[j]+'</b> · least time '+winner(v=>v.totals[j])+' · earliest sustained lead '+winner(v=>v.leads[j][1])).join('<br>')
  $('widthRows').innerHTML=group.map(v=>row([v.k,number(v.leaves),number(v.lo)+(v.lo===v.hi?'':'–'+number(v.hi)),...v.totals.map(t=>(t/1e6).toFixed(3))])).join('')
  const picked=group[+$('showK').value]
  if(picked){
   const h=+$('widthWindow').value
   $('widthEdit').max=h
   const i=+$('widthEdit').value
   $('widthStep').value=i
   const ticks=$('widthPlotX').checked?[0,1,3,7,...(h===128?[15,31,63]:[]),h]:[0,h/4,h/2,3*h/4,h]
   draw('widthPlot',picked.lines.map(l=>l.slice(0,h+1)),Array.from({length:h+1},(_,k)=>k),ticks,i,picked.leads.slice(1).map(a=>a[1]))
   $('widthPoint').textContent=names.map((c,j)=>c+' '+picked.lines[j][i].toFixed(3)+' ms').join(' · ')
  }
  $('widthCross').innerHTML=group.map(v=>row([v.k,...v.leads.slice(1).flat()])).join('')
 }
 const mirrors={widthSize:'size',widthDemand:'demand',secondDemand:'demand',thirdDemand:'demand',thirdSize:'size'}
 for(const [id,source] of Object.entries(mirrors)){
  $(id).innerHTML=$(source).innerHTML
  $(id).oninput=()=>{$(source).value=$(id).value;selectCase()}
 }
 const key=()=>$('size').value+$('demand').value
 function draw(id,series,xs,ticks,focus,marks){
  const el=$(id),w=Math.max(260,el.clientWidth),right=w-21
  const logX=$(id+'X').checked,logY=$(id+'Y').checked
  const ratio=id==='speed'
  const transform=v=>logX?Math.log(v+(ratio?0:1)):v
  const x=v=>52+(right-52)*(transform(v)-transform(xs[0]))/(transform(xs.at(-1))-transform(xs[0]))
  const vals=series.flat()
  if(ratio)vals.push(1)
  const lo=logY?Math.min(...vals)*.94:0,hi=Math.max(...vals)*1.05
  const scale=logY?Math.log:v=>v
  const y=v=>232-210*(scale(v)-scale(lo))/(scale(hi)-scale(lo))
  let out='<g fill="currentColor" font-size="12">'
  for(let j=0;j<=4;j++){
   const v=logY?lo*(hi/lo)**(j/4):hi*j/4
   out+='<path stroke="var(--rule)" d="M52 '+y(v)+' H'+right+'"/><text x="46" y="'+(y(v)+4)+'" text-anchor="end">'+Number(v.toPrecision(3))+'</text>'
  }
  for(const v of ticks)out+='<text x="'+x(v)+'" y="253" text-anchor="middle">'+(ratio?short(v):v)+'</text>'
  if(ratio)out+='<path stroke="currentColor" stroke-dasharray="3 4" d="M52 '+y(1)+' H'+right+'"/>'
  for(const edit of new Set(marks.filter(j=>typeof j==='number'&&j<=xs.at(-1)))){
   out+='<path stroke="#c59932" stroke-width="2" d="M'+x(edit)+' 14V232"/>'
  }
  out+='<path stroke="currentColor" opacity=".38" d="M'+x(focus)+' 16V232"/>'
  series.forEach((line,j)=>{
   if(!line.length)return
   const color=colors[j]
   out+='<polyline stroke-width="'+(j===1?3.5:2.4)+'" stroke="'+color+'" fill="none" stroke-dasharray="'+(j===2?'6 4':'none')+'" points="'+line.map((v,k)=>x(xs[k])+','+y(v)).join(' ')+'"/>'
   line.forEach((v,k)=>{
    if(ratio||xs[k]===focus)out+='<circle cx="'+x(xs[k])+'" cy="'+y(v)+'" r="'+(xs[k]===focus?4.5:3)+'" fill="'+color+'"><title>'+names[j]+' '+v.toFixed(3)+(ratio?'×':' ms')+'</title></circle>'
   })
  })
  el.setAttribute('viewBox','0 0 '+w+' 265')
  el.innerHTML=out+'</g>'
 }
 const td=v=>'<td>'+v+'</td>'
 const row=values=>'<tr>'+values.map(td).join('')+'</tr>'
 function render(){
  for(const [id,source] of Object.entries(mirrors))$(id).value=$(source).value
  showWidths()
  const {lines,repair,leads,work}=cases[key()]
  const d=$('demand').value,n=+$('size').value,h=+$('horizon').value
  $('edit').max=h
  const i=+$('edit').value
  $('step').value=i
  const indices=Array.from({length:h+1},(_,k)=>k)
  const ticks=$('chartX').checked?[0,1,3,7,...(h===128?[15,31,63]:[]),h]:[0,h/4,h/2,3*h/4,h]
  draw('chart',lines.map(l=>l.slice(0,h+1)),indices,ticks,i,leads.slice(1).map(a=>a[1]))
  $('summary').innerHTML=names.map((name,j)=>row([name,lines[j][0].toFixed(3),repair[j].toFixed(2),lines[j][i].toFixed(3),lines[j][128].toFixed(3),...(j?leads[j]:['',''])])).join('')
  $('at').textContent='Edit '+i+' ms'
  $('crossing').textContent=names.slice(1).map((name,k)=>{
   const j=leads[k+1][1]
   return name+(j==='—'?' has no sustained lead':' stays ahead from edit '+j)
  }).join(' · ')
  $('matrix').innerHTML=sizes.map(size=>row([short(size),...demands.map(demand=>{
   const cell=cases[size+demand].leads
   return '<button data-size="'+size+'" data-demand="'+demand+'" aria-pressed="'+(size===n&&demand===d)+'" aria-label="'+short(size)+' '+labels[demands.indexOf(demand)]+' Level '+cell[1][1]+' Mrope '+cell[2][1]+'">'+cell[1][1]+' / '+cell[2][1]+'</button>'
  })])).join('')
  $('demandLabel').textContent=labels[demands.indexOf(d)]
  $('speedRows').innerHTML=sizes.map(size=>row([short(size),...[1,2].flatMap(j=>{
   const a=cases[size+d].speed[j]
   return [median(a).toFixed(2)+'×',Math.min(...a).toFixed(2)+'–'+Math.max(...a).toFixed(2)]
  })])).join('')
  draw('speed',[[],...[1,2].map(j=>sizes.map(size=>median(cases[size+d].speed[j])))],sizes,
   $('speedX').checked?sizes:[10000,250000,500000,750000,1000000],n,[])
  $('workLabel').textContent=short(n)+' · '+labels[demands.indexOf(d)]
  $('workRows').innerHTML=[1,2].map(j=>row([names[j],...[0,1].map(k=>number(median(work[j].map(t=>t[k])))),work[j].reduce((a,t)=>a+t[2],0)])).join('')
 }
 function selectCase(){
  const crossing=cases[key()].leads[1][1]
  $('horizon').value=typeof crossing==='number'&&crossing<=14?'16':'128'
  $('edit').max=$('horizon').value
  $('edit').value=crossing==='—'?128:crossing
  render()
 }
 $('widthMap').onclick=e=>{
  if(!e.target.dataset.size)return
  $('size').value=e.target.dataset.size
  selectCase()
  $('widthMap').querySelector('[aria-pressed=true]').focus({preventScroll:true})
 }
 for(const id of ['showK','widthPlotX','widthPlotY','widthWindow','widthEdit'])$(id).oninput=showWidths
 $('matrix').onclick=e=>{
  if(!e.target.dataset.size)return
  $('size').value=e.target.dataset.size
  $('demand').value=e.target.dataset.demand
  selectCase()
  $('matrix').querySelector('[aria-pressed=true]').focus({preventScroll:true})
 }
 for(const id of ['size','demand'])$(id).oninput=selectCase
 for(const id of ['edit','chartX','chartY','horizon','speedX','speedY'])$(id).oninput=render
 window.addEventListener('resize',render)
 selectCase()
}
fetch('scale.json').then(r=>r.json()).then(study).catch(e=>{$('crossing').textContent='Could not load the measurements.';console.error(e)})
