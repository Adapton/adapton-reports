const data=await fetch(new URL('sweep.json',import.meta.url)).then(r=>r.json());
const host=document.querySelector('#sweep'),q=id=>host.querySelector('#ks-'+id);
const fmt=x=>x.toLocaleString('en-US'),ms=x=>(x/1000).toFixed(2),ratio=x=>x.toFixed(2)+'×';
const names=['Signals','Reader visits','Checks','Reevaluations','Misses','Puts','Forces','Input slots copied','Replacements replayed','Items sorted in leaves','Items emitted by merges'];
const td=(x,label)=>'<td data-label="'+label+'">'+x+'</td>';
const chip=(x,c)=>'<span class="cross '+c+'">'+x+'</span>';
const crossing=x=>x==null?'—':chip(x,x<=1?'c1':x<=5?'c5':x<=10?'c10':x<=20?'c20':x>50?'slow':'');
const speed=x=>chip(ratio(x),x<.5?'slow':x<.95?'c20':x<2?'':x<5?'c10':x<=10?'c5':'c1');
function glyph(k){
 const x=2**Math.floor((k+2)/3),z=2**Math.floor((k+1)/3),h=2**Math.floor(k/3);
 const pt=(i,j,l)=>[(i-j-(x-z)/2)*1.9,((x+z)/2-i-j)*.85+(h/2-l)*1.7].join(',');
 let s='<svg width="64" height="56" viewBox="-32 -28 64 56" aria-hidden="true" stroke="var(--a)" stroke-width=".65" fill="none">';
 const line=(...p)=>s+='<polyline points="'+p.join(' ')+'"/>';
 for(let i=0;i<=x;i++)line(pt(i,0,0),pt(i,0,h),pt(i,z,h));
 for(let j=0;j<=z;j++)line(pt(0,j,0),pt(0,j,h),pt(x,j,h));
 for(let l=0;l<=h;l++)line(pt(x,0,l),pt(0,0,l),pt(0,z,l));
 return s+'</svg>'
}
let row,y;
function choose(){
 const n=+q('size').value, rows=data.filter(r=>r.n===n&&r.variant===q('method').value);
 const k=+q('k').value||9;
 q('k').innerHTML=rows.map(r=>'<option value="'+r.k+'">K'+r.k+'</option>').join('');
 q('k').value=Math.max(k,rows[0].k);
 row=rows.find(r=>r.k===+q('k').value);
 q('body').innerHTML=rows.map(t=>{
 const a=t[q('kind').value];
 return '<tr '+(t===row?'class="selected"':'')+'>'+td('<button data-k="'+t.k+'" aria-pressed="'+(t===row)+'">K'+t.k+'</button><small>≈ '+fmt(2**t.k)+'</small>'+glyph(t.k),'K')+td(ratio(t.startup),'Startup')+td(crossing(t.lead[0]),'First')+td(crossing(t.lead[1]),'Sustained')+td(t.seed.map(crossing).join(' '),'By seed')+t.speed.map((v,i)=>td(speed(v),[8,32,128][i]+' edits')).join('')+[0,3,4,10].map(j=>td(fmt(a[j][2]),names[j])).join('')+'</tr>'
 }).join('');
 const [m,w]=row.shape[0];
 q('sizes').textContent='K'+row.k+' · '+fmt(m)+' input leaves averaging '+(n/m).toFixed(1)+' items, largest '+fmt(w)+'. Largest initial output chunks by seed · '+row.shape.map(x=>fmt(x[3])).join(' / ')+'.';
 q('kind').disabled=!row.heads;
 if(!row.heads)q('kind').value='stats';
 const label=q('method').selectedOptions[0].text;
 q('legend').textContent='━ '+label;
 q('legend').href=row.variant==='anchor'?'#ks-anchor':'#ks-direct';
 q('peaks').textContent='Last four columns · worst counts on '+(q('kind').value==='stats'?'random replacements':'cut-key replacements');
 counts();plot()
}
function counts(){
 const kind=q('kind').value;
 q('sample').textContent=(kind==='heads'?fmt(row.targeted)+' targeted': '384 random')+' replacements · '+fmt(row.n)+' items · K'+row.k;
 const other=data.find(r=>r.n===row.n&&r.k===row.k&&r.variant!==row.variant);
 q('opposite').textContent=(other.variant==='anchor'?'Balanced + sticky':'Direct')+' worst';
 q('counts').innerHTML=row[kind].map(([mid,p95,max,s,i,p],j)=>'<tr>'+td(names[j],'Counter')+td(fmt(mid),'Median')+td(fmt(p95),'95th percentile')+td(fmt(max),'Worst')+td(fmt(other[kind][j][2]),q('opposite').textContent)+td(s+' · '+i+' · '+fmt(p),'Seed · edit · slot')+'</tr>').join('')
}
function inspect(){
 const i=+q('step').value;
 q('cursor').setAttribute('transform','translate('+(86+736*i/+q('step').max)+' 0)');
 [row.fresh,row.inc].forEach((a,j)=>q('p'+j).setAttribute('cy',y(a[i])));
 q('info').textContent=(i?'Edit '+i:'Initial answer')+' · fresh '+ms(row.fresh[i])+' ms · '+q('method').selectedOptions[0].text+' '+ms(row.inc[i])+' ms · speedup '+ratio(row.fresh[i]/row.inc[i])
}
function plot(){
 const limit=+q('window').value,chart=q('plot'),max=Math.max(row.inc[limit],row.fresh[limit]);
 const unit=10**Math.floor(Math.log10(max)),cap=Math.ceil(4*max/unit)*unit/4;
 y=v=>248-218*v/cap;
 let s='<text x="8" y="18">CPU ms</text><text x="453" y="299" text-anchor="middle">Edits</text>';
 for(let j=0;j<=4;j++){
  const v=cap*j/4;
  s+='<path stroke="currentColor" opacity=".17" d="M86 '+y(v)+' H822"/><text x="77" y="'+(y(v)+5)+'" text-anchor="end">'+Number(ms(v))+'</text>'
 }
 for(let j=0;j<=8;j++)s+='<text x="'+(86+92*j)+'" y="273" text-anchor="middle">'+j*limit/8+'</text>';
 const colors=['var(--ink)','var(--a)'];
 [row.fresh,row.inc].forEach((a,j)=>{
  const pts=a.slice(0,limit+1).map((v,i)=>[86+736*i/limit,y(v)]);
  s+='<polyline fill="none" stroke="'+colors[j]+'" stroke-width="4" '+(j?'':'stroke-dasharray="10 6"')+' points="'+pts.map(p=>p.join(',')).join(' ')+'"/>';
 });
 chart.innerHTML=s+'<g id="ks-cursor"><path d="M0 30 V248" stroke="currentColor" opacity=".5"/>'+colors.map((c,j)=>'<circle id="ks-p'+j+'" cx="0" r="6" fill="'+c+'" stroke="var(--bg)" stroke-width="2"/>').join('')+'</g>';
 q('step').max=limit;inspect()
}
q('plot').onpointermove=e=>{
 const x=new DOMPoint(e.clientX,e.clientY).matrixTransform(q('plot').getScreenCTM().inverse()).x;
 q('step').value=Math.round((x-86)/736*q('step').max);inspect()
};
q('size').onchange=q('k').onchange=choose;
q('step').oninput=inspect;q('window').onchange=plot;q('kind').onchange=q('method').onchange=choose;
q('body').onclick=e=>{const k=e.target.closest('tr')?.querySelector('button')?.dataset.k;if(k){q('k').value=k;choose();q('body').querySelector('[aria-pressed=true]').focus({preventScroll:true})}};
choose()
