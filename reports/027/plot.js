const chip=(x,s=false)=>'<i class="c'+(x==null?0:s?x>10?1:x>=5?2:x>=2?3:x>=.95?0:x>=.7?4:5:x<=1?1:x<=5?2:x<=10?3:x<=20?4:x>50?5:0)+'">'+(x==null?'—':s?x.toFixed(2)+'×':x)+'</i>'
function cube(k){
 const a=2**Math.ceil(k/3),b=2**Math.floor((k+1)/3),c=2**Math.floor(k/3)
 return '<svg width="34" height="30" viewBox="-17 -21 34 30" aria-label="About '+2**k+' items"><path fill="#61958e" stroke="#a0e2db" d="M0 0l'+a+' '+(-a/2)+'v'+(-c)+'L0 '+(-c)+'l-'+b+' '+(-b/2)+'v'+c+'Z"/><path fill="#a0e2db" d="M0 '+(-c)+'l'+a+' '+(-a/2)+'l-'+b+' '+(-b/2)+'l-'+a+' '+a/2+'Z"/><path stroke="#14333a" d="M0 0V-'+c+'"/></svg>'
}
export function plotTable(el,name,rows,links,initial=6){
 el.insertAdjacentHTML('beforeend',`<nav><strong></strong><label>Through edit <select><option>8</option><option>32</option><option selected>128</option></select></label> ${links}</nav>
 <div class="amount"></div>${rows[0].beyond!=null?'<small class="seedStats"></small>':''}<div class="typical"></div><figure><figcaption><span class="fresh">━ Fresh <span class="lang"></span></span>　<span class="inc">━ Adapton <span class="lang"></span></span>　Cumulative ms</figcaption><svg tabindex="0" role="img" aria-label="${name} cumulative time"></svg><output></output></figure>
 <div class="scroll" tabindex="0"><table><thead><tr>${['Size','K',...(rows[0].variant?['Client']:[]),'Startup','Crossing','By seed','Per edit','Cum. 8','Cum. 32','Cum. 128',...(rows[0].look?['Extra p50','Extra max','Full stream']:rows[0].initial?['Initial items by seed']:[]),'Signals','Reruns','Misses','Gets','Puts','Work'].map(h=>'<th>'+h+'</th>').join('')}</tr></thead><tbody>${rows.map(r=>`<tr><td>${r.n/1000}K</td><td><button title="About ${2**r.k} items">K${r.k}${cube(r.k)}</button></td>${r.variant?'<td>'+r.variant+'</td>':''}<td>${(r.a[0]/r.b[0]).toFixed(2)}×</td><td>${chip(r.cross)}</td><td>${r.seeds.map(x=>chip(x)).join('')}</td><td title="Median fresh ${(r.fresh/1000).toFixed(2)} µs / repair ${(r.repair/1000).toFixed(2)} µs">${chip(r.fresh/r.repair,true)}</td>${[8,32,128].map(i=>'<td>'+chip(r.b[i]/r.a[i],true)+'</td>').join('')}${r.look?[...r.look,r.full].map(x=>'<td>'+x.toLocaleString('en-US')+'</td>').join(''):r.initial?'<td>'+r.initial.join(' / ')+'</td>':''}${r.peaks.map(x=>'<td>'+x.toLocaleString('en-US')+'</td>').join('')}</tr>`).join('')}</tbody></table></div>`)
 const $=s=>el.querySelector(s),svg=$('svg'),trs=[...el.querySelectorAll('tbody tr')]
 let row=Math.min(initial,rows.length-1),pos=128
 function plot(){
  const {a,b,n,k,cross:c}=rows[row],m=+$('select').value,w=Math.max(310,svg.clientWidth),h=w<600?225:285,max=Math.max(a[m],b[m])*1.05
  svg.setAttribute('viewBox',`0 0 ${w} ${h}`);svg.style.height=h+'px'
  trs.forEach((tr,i)=>tr.setAttribute('aria-current',i===row))
  const r=rows[row]
  el.querySelectorAll('.lang').forEach((n,i)=>n.textContent=(i?r.variant:null)||r.language||'Rust')
  $('.typical').textContent='Time per edit (median) · '+(r.fresh/1000).toFixed(2)+' µs fresh ÷ '+(r.repair/1000).toFixed(2)+' µs repair = '+(r.fresh/r.repair).toFixed(2)+'×'
  if(r.lengths){
   const fmt=x=>x.toLocaleString('en-US'),[lo,hi]=r.lengths
   const size=lo===hi?fmt(lo):fmt(lo)+'–'+fmt(hi)
   $('.amount').textContent=r.d===100 && lo===n && hi===n
    ? 'Full output · All '+fmt(n)+' items on every demand'
    : (r.d===0?'First chunk':r.rule==='rank'?'Through rank '+fmt(Math.ceil(n*r.d/100)):r.d+'% level cutoff')+' · Observed output '+size+' of '+fmt(n)+' items'
   if(r.look)$('.amount').textContent+=' · Peak lookahead '+fmt(r.look[1])+' extra items · Full stream '+r.full+'/'+(r.seeds.length*r.a.length)+(r.beyond==null?'':' · Positive lookahead on '+r.beyond+' of '+(r.seeds.length*r.a.length)+' answers')
   else if(r.rule&&r.d>0&&r.d<100)$('.amount').textContent+=' · '+r.short+' of '+(r.seeds.length*r.a.length)+' answers short of rank '+fmt(Math.ceil(n*r.d/100))
  }
  if(r.beyond!=null){
   const detail=el.querySelector('.seedStats')
   detail.textContent='Peak extra items by seed (12345–12351) · '+r.seedMax.map(x=>x.toLocaleString('en-US')).join(' / ')+' · Worst merge work at seed '+r.worstWork[0]+', edit '+r.worstWork[1]
  }
  $('strong').textContent=(r.variant?r.variant+' · ':'')+n/1000+'K · K'+k+' · '+(c==null?'No sustained lead':'Crossing at edit '+c)
  const x=i=>55+(w-74)*i/m,y=t=>h-30-(h-45)*t/max
  let html=''
  for(let i=0;i<=4;i++){
   const t=max*i/4,j=m*i/4
   html+=`<path d="M55 ${y(t)}H${w-19}" stroke="#36505a"/><g fill="#c4d7df" font-size="12"><text x="49" y="${y(t)+4}" text-anchor="end">${+(t/1e6).toPrecision(3)}</text><text x="${x(j)}" y="${h-8}" text-anchor="middle">${j}</text></g>`
  }
  for(const v of [b,a])html+=`<path fill="none" stroke="${v===b?'#d4c1ff':'#85e6d1'}" stroke-width="${v===b?2:3}" d="M${v.slice(0,m+1).map((t,i)=>x(i)+','+y(t)).join('L')}"/>`
  if(c!=null&&c<=m)html+=`<circle cx="${x(c)}" cy="${y(a[c])}" r="5" fill="#ffce79"/>`
  svg.innerHTML=html+'<path stroke="#e9eff2" stroke-dasharray="3 4"/>'
  function trace(i){
   pos=Math.min(m,Math.max(0,i));svg.lastChild.setAttribute('d','M'+x(pos)+' 10V'+(h-30))
   $('output').textContent='Edit '+pos+' · Fresh '+(b[pos]/1e6).toFixed(3)+' ms · Adapton '+(a[pos]/1e6).toFixed(3)+' ms · cumulative '+(b[pos]/a[pos]).toFixed(2)+'×'
  }
  trace(pos);svg.onpointermove=e=>trace(Math.round((e.clientX-svg.getBoundingClientRect().left-55)*m/(w-74)))
  svg.onkeydown=e=>{if(['ArrowLeft','ArrowRight'].includes(e.key)){e.preventDefault();trace(pos+(e.key==='ArrowRight'?1:-1))}}
 }
 trs.forEach((tr,i)=>tr.onclick=()=>{row=i;plot()});$('select').onchange=()=>{pos=+$('select').value;plot()};window.addEventListener('resize',plot);plot()
}
