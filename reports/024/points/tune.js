const host=document.getElementById('tuning'),q=id=>host.querySelector('#t-'+id);
const data=await fetch('points/tune.json').then(r=>r.json());
const peaks=Object.keys(data),levels=Array.from({length:11},(_,i)=>i);
const fmt=(x,n=0)=>x.toLocaleString('en-US',{maximumFractionDigits:n,minimumFractionDigits:n});
const svg=k=>{
 const x=2**Math.floor((k+2)/3),y=2**Math.floor((k+1)/3),z=2**Math.floor(k/3);
 let paths='';
 const pt=(i,j,h)=>[21+1.65*(i-j)-.825*(x-y),26-.83*(i+j)-1.62*h].join(',');
 const line=(...points)=>paths+='<polyline points="'+points.join(' ')+'"/>';
 for(let i=0;i<=x;i++)line(pt(i,0,0),pt(i,0,z),pt(i,y,z));
 for(let j=0;j<=y;j++)line(pt(0,j,0),pt(0,j,z),pt(x,j,z));
 for(let h=0;h<=z;h++)line(pt(0,y,h),pt(0,0,h),pt(x,0,h));
 return '<svg viewBox="0 -10 42 38" aria-hidden="true" width="42" height="38" fill="none" stroke="currentColor" stroke-width=".55">'+paths+'</svg>'
};
q('peak').innerHTML=peaks.map(p=>'<option>'+p+'</option>').join('');
q('peak').value='1025';
function draw(){
 const k=q('k').value,v=q('repr').value,p=q('peak').value;
 const group=n=>data[n][k][v],times=n=>group(n).map(x=>x.cpu[0]);
 const header=levels.map(a=>'<th>K'+a+svg(a)+'<small>≈'+2**a+'</small></th>').join('');
 q('matrix').innerHTML='<thead><tr><th>Peak</th>'+header+'</tr></thead><tbody>'+peaks.map(n=>{
  const t=times(n),min=Math.min(...t);
  return '<tr class="'+(p===n?'picked':'')+'"><th><button data-peak="'+n+'" aria-pressed="'+(p===n)+'">'+n+'</button></th>'+t.map((val,a)=>{
   const r=val/min;
   return '<td class="'+(r===1?'winner':r<=1.05?'near':r>1.2?'lag':'')+'" title="K'+a+' · '+fmt(val,2)+' ms · '+fmt((r-1)*100,1)+'% above minimum">'+fmt(val,1)+'</td>';
  }).join('')+'</tr>'
 }).join('')+'</tbody>';
 const t=times(p),min=Math.min(...t),best=t.indexOf(min),chunks=data[p].chunks;
 const eq=levels.filter(a=>chunks[a][2]===chunks[best][2]);
 const winners=[0,1,2].map(j=>{const ts=group(p).map(x=>x.seeds[j]);return 'K'+ts.indexOf(Math.min(...ts))});
 q('best').textContent=p+' strips · '+v+' · point K'+k+' · lowest total at axis K'+best+' ('+fmt(min,2)+' ms). Seed minima in order: '+winners.join(', ')+'.';
 q('same').textContent=eq.length>1?'The same chunk boundaries occurred at every demand for '+eq.map(a=>'K'+a).join(', ')+'. Small timing differences between these settings are weak evidence for a preference.':'The winning setting produced a distinct sequence of chunk boundaries.';
 const g=q('group').value,j=+q('counter').value;
 q('rows').innerHTML=group(p).map((x,a)=>{
  const pair=([mid,max])=>fmt(mid,mid%1?1:0)+' / '+fmt(max);
  const c=chunks[a];
  return '<tr class="'+(best===a?'winner':t[a]<=min*1.05?'near':'')+'"><th>K'+a+'</th><td>'+fmt(c[0],1)+' / '+c[1]+'</td>'+x.cpu.map(u=>'<td>'+fmt(u,2)+'</td>').join('')+'<td>'+fmt(x.total[j])+'</td><td>'+pair(x[g][j])+'</td></tr>';
 }).join('');
}
host.querySelectorAll('select').forEach(s=>s.onchange=draw);
q('matrix').onclick=e=>{
 const row=e.target.closest('tbody tr');if(!row)return;
 q('peak').value=row.querySelector('button').dataset.peak;
 draw();q('matrix').querySelector('[aria-pressed="true"]').focus({preventScroll:true});
};
draw();
