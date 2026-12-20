const rows=(await Promise.all(['construction','scale'].map(name=>fetch('points/'+name+'.json').then(r=>r.json())))).flat();
const host=document.querySelector('#rebuild'),q=id=>host.querySelector('#build-'+id);
const fmt=x=>x.toLocaleString('en-US'),ms=x=>(x/1000).toFixed(2),ratio=x=>x.toFixed(2)+'×';
const chip=(x,c)=>'<span class="cross '+c+'">'+x+'</span>';
const crossing=x=>x==null?'—':chip(x,x<=1?'c1':x<=5?'c5':x<=10?'c10':x<=20?'c20':x>50?'slow':'');
const speed=x=>chip(ratio(x),x<.5?'slow':x<1?'c20':x<2?'':x<5?'c10':x<=10?'c5':'c1');
const names=['Signals','Reader visits','Checks','Reevaluations','Misses','Puts','Forces'];
const selected=r=>String(r.n)+(r.distribution==='clustered'?'-clustered':'')===q('size').value;
const row=()=>rows.find(r=>selected(r)&&r.k===+q('k').value);
function options(){
 const k=+q('k').value||9;
 q('k').innerHTML=rows.filter(selected).map(r=>'<option value="'+r.k+'">K'+r.k+'</option>').join('');
 q('k').value=Math.min(+q('k').options[q('k').length-1].value,Math.max(k,+q('k').options[0].value));
 render()
}
function inspect(){
 const {plain,fused}=row(),i=+q('step').value;
 q('info').textContent=(i===0?'Initial answer':'Edit '+i+(i%2?' · remove':' · restore'))+'　 Fresh '+ms(plain[i])+' ms　 Guard + fuse '+ms(fused[i])+' ms　 Fresh / fused '+ratio(plain[i]/fused[i]);
 const x=78+752*i/+q('step').max;
 q('cursor').setAttribute('transform','translate('+x+' 0)');
 [plain,fused].forEach((a,j)=>q('p'+j).setAttribute('cy',y(a[i])))
}
let y;
function plot(){
 const r=row(),limit=+q('window').value,chart=q('plot');
 const raw=Math.max(r.plain[limit],r.fused[limit]),unit=10**Math.floor(Math.log10(raw)),cap=Math.ceil(2*raw/unit)*unit/2;
 y=v=>265-235*v/cap;
 let s='';
 for(let i=0;i<=4;i++){
  const t=cap*i/4;
  s+='<path stroke="currentColor" opacity=".17" d="M78 '+y(t)+' H830"/><text text-anchor="end" x="68" y="'+(y(t)+6)+'">'+Number(ms(t))+'</text>';
 }
 for(let i=0;i<=8;i++)s+='<text text-anchor="middle" x="'+(78+94*i)+'" y="292">'+(i*limit/8)+'</text>';
 s+='<text x="10" y="18">CPU ms</text><text x="455" y="317" text-anchor="middle">Edits</text>';
 const colors=['var(--fresh)','var(--link)'];
 [r.plain,r.fused].forEach((c,j)=>{
  const pts=c.slice(0,limit+1).map((v,i)=>[78+752*i/limit,y(v)]);
  s+='<polyline stroke="'+colors[j]+'" fill="none" stroke-width="4" '+(j?'':'stroke-dasharray="10 6"')+' points="'+pts.map(p=>p.join(',')).join(' ')+'"/>';
  if(limit===8)for(const [x,b]of pts)s+='<circle cx="'+x+'" cy="'+b+'" r="4" fill="'+colors[j]+'"/>';
 });
 chart.innerHTML=s+'<g id="build-cursor"><path d="M0 27 V265" stroke="currentColor" opacity=".55"/>'+colors.map((c,j)=>'<circle id="build-p'+j+'" cx="0" r="6" fill="'+c+'" stroke="var(--bg)" stroke-width="2"/>').join('')+'</g>';
 q('step').max=limit;inspect()
}
function render(){
 const r=row();
 q('scope').disabled=!r.stress;
 if(!r.stress)q('scope').value='random';
 const counts=q('scope').value==='marked'?r.stress:r,m=counts.worst.map((w,j)=>w[j+3]);
 q('body').innerHTML=rows.filter(selected).map(t=>{
 const a=t.worst;
 return '<tr '+(r===t?'class="chosen"':'')+'><th><button aria-pressed="'+(r===t)+'" data-k="'+t.k+'">K'+t.k+'</button><small>≈ '+fmt(2**t.k)+'</small>'+glyph(t.k)+'</th><td>'+ratio(t.startup)+'</td><td>'+crossing(t.cross[0])+'</td><td>'+crossing(t.cross[1])+'</td><td>'+t.seed.map(s=>crossing(s[1])).join(' ')+'</td>'+t.ratios.map(x=>'<td>'+speed(x)+'</td>').join('')+'<td>'+a[0][3]+'</td><td>'+a[1][4]+'</td><td>'+a[4][7]+'</td></tr>'
 }).join('');
 q('initial').textContent=q('size').selectedOptions[0].text+' · K'+r.k+' · first answer in '+ms(r.plain[0])+' ms fresh and '+ms(r.fused[0])+' ms fused. At edit 128, '+ms(r.plain[128])+' ms fresh and '+ms(r.fused[128])+' ms fused.';
 if(r.trials){
  const counts=[0,1,2].map(n=>r.trials.filter(t=>t===n).length);
  q('initial').textContent+=' Sustained leads in 12 individual trials · '+counts[0]+' at startup, '+counts[1]+' at edit 1, '+counts[2]+' at edit 2, '+(12-counts.reduce((a,b)=>a+b))+' later or never.';
 }
 q('length').textContent='Input · '+fmt(r.layout[0][0])+' leaves, mean '+(r.n/r.layout[0][0]).toFixed(1)+', largest '+fmt(r.layout[0][1])+'. Occupied output buckets · '+r.layout.map(z=>fmt(z[2])).join(' / ')+' by seed, largest bucket '+fmt(Math.max(...r.layout.map(z=>z[3])))+' points.'+(r.depth?' Mean depth per point · '+r.depth.toFixed(2)+'.':'');
 q('counts').innerHTML=names.map((label,j)=>{
 const [seed,i,id]=counts.worst[j];
 return '<tr><th>'+label+'</th><td>'+counts.remove[j].join(' / ')+'</td><td>'+counts.restore[j].join(' / ')+'</td><td>'+m[j]+'</td><td>'+seed+' · '+i+' · '+fmt(id)+'</td></tr>'
 }).join('');
 plot()
}
function glyph(k){
 const x=2**Math.floor((k+2)/3),z=2**Math.floor((k+1)/3),h=2**Math.floor(k/3);
 const pt=(i,j,l)=>[(i-j-(x-z)/2)*1.9,((x+z)/2-i-j)*.85+(h/2-l)*1.7].join(',');
 let s='<svg width="64" height="56" viewBox="-32 -28 64 56" aria-hidden="true" stroke="var(--link)" stroke-width=".65" fill="none">';
 const line=(...p)=>s+='<polyline points="'+p.join(' ')+'"/>';
 for(let i=0;i<=x;i++)line(pt(i,0,0),pt(i,0,h),pt(i,z,h));
 for(let j=0;j<=z;j++)line(pt(0,j,0),pt(0,j,h),pt(x,j,h));
 for(let l=0;l<=h;l++)line(pt(x,0,l),pt(0,0,l),pt(0,z,l));
 return s+'</svg>'
}
q('plot').onpointermove=e=>{
 const x=new DOMPoint(e.clientX,e.clientY).matrixTransform(q('plot').getScreenCTM().inverse()).x;
 q('step').value=Math.round((x-78)/752*q('step').max);inspect()
};
q('step').oninput=inspect;
q('window').onchange=plot;q('scope').onchange=render;
q('size').onchange=options;
q('k').onchange=render;
q('body').onclick=e=>{const k=e.target.closest('tr')?.querySelector('button')?.dataset.k;if(k){q('k').value=k;render();q('body').querySelector('[aria-pressed=true]').focus({preventScroll:true})}};
options();
