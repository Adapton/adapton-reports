const tests=[
 ['reverse','List reversal','Fresh reverses the chunk order and the items in each chunk. Adapton converts a chunked list to a tree, reverses leaves and demands a tree over the output stream. Remove 64 distinct random items, restoring each immediately.'],
 ['sort','mergeSort-tree','Fresh clones the edited array and uses stable sort_by_key. Adapton uses direct leaf handles, balanced splits and sticky separators. Both keep ties in input order. Replace 128 distinct random keys cumulatively.'],
 ...['quad','cluster'].map((id,i)=>[id,'Quadtree · '+(i?'eight clusters':'uniform'),(i?'Eight equal squares occupy one eighth of the domain.':'Points span the full 16-bit square.')+' Fresh partitions live points from scratch. Adapton guards vacant children and fuses the last join with publication. K controls both input chunks and spatial marks, so the output can change across K. Remove and restore 64 distinct random points.']),
 ...[1,8].flatMap(w=>['General','Bespoke'].map(kind=>['scope-'+kind.toLowerCase()+w,'Scope · '+kind+' · '+(w===1?'one name':'eight names'),'After eight initial bindings, roughly one slot in eight binds an integer or Boolean. Others use a name in addition. Remove and restore 64 sampled shadowing definitions with replacement. Fresh scans the chunks with an array environment. Loop steps over the same chunks. '+(kind==='General'?'General batches trie writes and projects lookups.':'Bespoke passes a small environment vector.')]))
]
const chip=(x,s=false)=>'<i class="c'+(x==null?0:s?x>10?1:x>=5?2:x>=2?3:x>=.95?0:x>=.7?4:5:x<=1?1:x<=5?2:x<=10?3:x<=20?4:x>50?5:0)+'">'+(x==null?'—':s?x.toFixed(2)+'×':x)+'</i>'
function cube(k){
 const a=2**Math.ceil(k/3),b=2**Math.floor((k+1)/3),c=2**Math.floor(k/3)
 return '<svg width="34" height="30" viewBox="-17 -21 34 30" aria-label="About '+2**k+' items"><path fill="#61958e" stroke="#a0e2db" d="M0 0l'+a+' '+(-a/2)+'v'+(-c)+'L0 '+(-c)+'l-'+b+' '+(-b/2)+'v'+c+'Z"/><path fill="#a0e2db" d="M0 '+(-c)+'l'+a+' '+(-a/2)+'l-'+b+' '+(-b/2)+'l-'+a+' '+a/2+'Z"/><path stroke="#14333a" d="M0 0V-'+c+'"/></svg>'
}
for(const [id,name,desc] of tests){
 const el=document.createElement('section');el.id=id;document.querySelector('main').append(el)
 document.querySelector('#links').insertAdjacentHTML('beforeend','<a href="#'+id+'">'+name+'</a>')
 el.innerHTML='<h2><a href="#top">↑</a>'+name+'</h2><p>'+desc+'</p>'
}
function median(xs){
 xs.sort((a,b)=>a-b)
 const mid=xs.length/2
 return (xs[mid-1]+xs[mid])/2
}
await Promise.all(tests.map(async ([id,name])=>{
 const el=document.getElementById(id),rows=await (await fetch('ports/'+id+'.json')).json()
 const edits=await (await fetch('ports/'+id+'-edits.json')).json()
 for(const r of rows){
  const samples=edits.find(x=>x.n===r.n&&x.k===r.k).samples
  const typical=c=>median(samples.flatMap(sample=>sample[c].slice(1)))
  r.fresh=typical('fresh');r.repair=typical('inc')
 }
 el.insertAdjacentHTML('beforeend',`<nav><strong></strong><label>Through edit <select><option>8</option><option>32</option><option selected>128</option></select></label> <a href="ports/${id}.json">Curves</a> · <a href="ports/${id}-edits.json">Edit times</a> ${id==="sort"?'<a href="#matched">Matched OCaml replay</a>':""}</nav>
 <p class="typical"></p><figure><figcaption><span class="fresh">━ Fresh Rust</span>　<span class="inc">━ Adapton Rust</span>　Cumulative ms</figcaption><svg tabindex="0" role="img" aria-label="${name} cumulative time"></svg><output></output></figure>
 <div class="scroll" tabindex="0"><table><thead><tr>${'Size K Startup Crossing By_seed Per_edit Cum._8 Cum._32 Cum._128 Signals Reruns Misses Gets Puts Work'.split(' ').map(h=>'<th>'+h.replace('_',' ')+'</th>').join('')}</tr></thead><tbody>${rows.map(r=>`<tr><td>${r.n/1000}K</td><td><button title="About ${2**r.k} items">K${r.k}${cube(r.k)}</button></td><td>${(r.a[0]/r.b[0]).toFixed(2)}×</td><td>${chip(r.cross)}</td><td>${r.seeds.map(x=>chip(x)).join('')}</td><td title="Median fresh ${(r.fresh/1000).toFixed(2)} µs / repair ${(r.repair/1000).toFixed(2)} µs">${chip(r.fresh/r.repair,true)}</td>${[8,32,128].map(i=>'<td>'+chip(r.b[i]/r.a[i],true)+'</td>').join('')}${r.peaks.map(x=>'<td>'+x.toLocaleString('en-US')+'</td>').join('')}</tr>`).join('')}</tbody></table></div>`)
 const $=s=>el.querySelector(s),svg=$('svg'),trs=[...el.querySelectorAll('tbody tr')]
 let row=id==='sort'?5:6,pos=128
 function plot(){
  const {a,b,n,k,cross:c}=rows[row],m=+$('select').value,w=Math.max(310,svg.clientWidth),h=w<600?225:285,max=Math.max(a[m],b[m])*1.05
  svg.setAttribute('viewBox',`0 0 ${w} ${h}`);svg.style.height=h+'px'
  trs.forEach((tr,i)=>tr.setAttribute('aria-current',i===row))
  const r=rows[row]
  $('.typical').textContent='Median per edit · '+(r.fresh/1000).toFixed(2)+' µs fresh ÷ '+(r.repair/1000).toFixed(2)+' µs repair = '+(r.fresh/r.repair).toFixed(2)+'×'
  $('strong').textContent=n/1000+'K · K'+k+' · '+(c==null?'No sustained lead':'Crossing at edit '+c)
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
}))
if(location.hash)document.getElementById(location.hash.slice(1))?.scrollIntoView()
