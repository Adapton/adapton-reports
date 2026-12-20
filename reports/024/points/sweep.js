const panel=document.querySelector('#scaling'), find=q=>panel.querySelector(q);
const data=await fetch('points/sweep.json').then(r=>r.json());
const peaks=Object.keys(data[8]),variants=['absolute_coord','relative_coord'];
const fmt=n=>n.toLocaleString('en-US',{maximumFractionDigits:2});
const styles=['var(--abs)','var(--link)'];
function plot(el,series,title){
 const max=Math.max(1,...series.flat()), unit=10**Math.floor(Math.log10(max));
 const ceiling=Math.ceil(max/unit*2)*unit/2;
 const X=i=>76+i*63,Y=n=>255-211*n/ceiling;
 let html='<text x="12" y="21" font-weight="600">'+title+'</text>';
 for(let i=0;i<=4;i++){
  const n=i*ceiling/4;
  html+='<path stroke="currentColor" opacity=".19" d="M76 '+Y(n)+' H580"/><text x="67" y="'+(Y(n)+5)+'" text-anchor="end">'+(n>=10000?Intl.NumberFormat('en',{notation:'compact',maximumFractionDigits:1}).format(n):fmt(n))+'</text>';
 }
 peaks.forEach((p,i)=>html+='<text x="'+X(i)+'" y="280" text-anchor="middle">'+p+'</text>');
 series.forEach((values,j)=>{
  html+='<polyline fill="none" stroke-width="3" stroke="'+styles[j]+'" '+(j?'':'stroke-dasharray="8 4"')+' points="'+values.map((n,i)=>X(i)+','+Y(n)).join(' ')+'"/>';
  values.forEach((n,i)=>{
   const label='<title>'+variants[j]+' · '+peaks[i]+' strips · '+fmt(n)+'</title>';
   html+=j?'<circle cx="'+X(i)+'" cy="'+Y(n)+'" r="4" fill="'+styles[j]+'">'+label+'</circle>':
    '<rect x="'+(X(i)-6)+'" y="'+(Y(n)-6)+'" width="12" height="12" stroke="'+styles[j]+'" stroke-width="2" fill="var(--bg)">'+label+'</rect>';
  });
 });
 el.innerHTML=html+'<text x="328" y="309" text-anchor="middle">Peak open strips</text>';
 el.setAttribute('aria-label',title+' by peak open strips. Values in table below.');
}
function draw(){
 const k=find('#sk').value,g=find('#sg').value,metric=find('#sc'),j=+metric.value;
 const global=g==='total'||g==='build',unit=global?'ms':'µs';
 const rows=peaks.map(p=>variants.map(v=>data[k][p][v][g]));
 const series=f=>variants.map((_,v)=>rows.map(row=>f(row[v])));
 const label=metric.selectedOptions[0].textContent;
 plot(find('#st'),series(x=>x[0]),global?'CPU time · '+unit:'Mean CPU time per action · '+unit);
 plot(find('#sn'),series(x=>x[1][j][0]),'Median '+label.toLowerCase()+(g==='total'?' per run':g==='build'?' at build':' per action'));
 const counts=x=>x[1][j].map(fmt).join(' / ');
 const time=x=>x[0].toFixed(2);
 find('thead').innerHTML='<tr><th>Peak</th><th>Absolute '+unit+'</th><th>Relative '+unit+'</th><th>Abs / rel</th><th>Absolute '+label.toLowerCase()+'</th><th>Relative '+label.toLowerCase()+'</th></tr>';
 find('tbody').innerHTML=rows.map(([a,b],i)=>'<tr><th>'+peaks[i]+'</th><td>'+time(a)+'</td><td>'+time(b)+'</td><td>'+(a[0]/b[0]).toFixed(2)+'×</td><td>'+counts(a)+'</td><td>'+counts(b)+'</td></tr>').join('');
}
panel.querySelectorAll('select').forEach(s=>s.onchange=draw);
draw();
