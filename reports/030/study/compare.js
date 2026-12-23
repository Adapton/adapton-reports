(()=>{
const cases=DATASET, el=id=>document.getElementById('tour-'+id), menu=el('case'),fresh=el('fresh'),cross=el('cross'),range=el('range'),svg=el('svg'),focus=el('focus');
const recent=cases.findIndex(d=>d.extra);
const paired=cases.findIndex(d=>d.backend);
for(const [title,start,end] of [['Browser and matched native',paired,cases.length],['Native OCaml',recent+8,paired],['Rust',recent,recent+8],['Earlier experiments',0,recent]]){
 const group=document.createElement('optgroup');group.label=title;
 for(let i=start;i<end;i++)group.append(new Option(cases[i].label.replace('Earlier · ','')+' · '+cases[i].metric,i));
 menu.append(group);
}
menu.value=paired;
function reset(){
 const d=cases[menu.value],names=Object.keys(d.lines).filter(n=>n.startsWith('Adapton'));
 focus.replaceChildren(...names.map(n=>new Option(n,n)));
 focus.disabled=names.length===1;
 fresh.disabled=!d.lines.Fresh;
 const toggle=el('switch'),other=cases.findIndex(a=>a.label===d.label&&a.metric!==d.metric);
 toggle.hidden=other<0;toggle.textContent=d.metric==='ms'?'Show MB':'Show ms';
 toggle.onclick=()=>{const k=range.value,n=focus.value;menu.value=other;reset();range.value=k;focus.value=n;draw()};
 range.max=Object.values(d.lines)[0].length-1;range.value=range.max;
 el('source').href=d.file;
 draw()
}
function draw(){
 const d=cases[menu.value],i=+range.value,end=+range.max,a=d.lines[focus.value];
 const pairs=Object.entries(d.lines).filter(([n])=>fresh.checked||n!=='Fresh');
 const max=Math.max(...pairs.map(([,y])=>y[end]))*1.04;
 const width=Math.max(310,svg.clientWidth),height=280,x=k=>56+(width-73)*k/end,y=v=>238-207*v/max;
 svg.setAttribute('viewBox','0 0 '+width+' '+height);
 let s='<text x="8" y="16">'+(d.metric==='ms'?'Cumulative time (ms)':'Cumulative allocation (MB)')+'</text>';
 for(let j=0;j<=4;j++){
  const t=max*j/4,k=end*j/4;
  s+='<path stroke="var(--line)" d="M56 '+y(t)+'H'+(width-17)+'"/><text x="50" text-anchor="end" y="'+(y(t)+4)+'">'+Number(t.toPrecision(3))+'</text><text text-anchor="middle" x="'+x(k)+'" y="255">'+k+'</text>'
 }
 s+='<text text-anchor="middle" x="'+x(end/2)+'" y="277">Edits so far</text><path stroke="currentColor" opacity=".45" d="M'+x(i)+' 28V238"/>';
 const rows=[];
 let marks='';
 for(const [n,b] of pairs){
  const others=Object.keys(d.lines).filter(k=>k!=='Fresh'&&k!==focus.value);
  const color=n==='Fresh'?'f':n===focus.value?'a':['b','o','ink','f','scope'][others.indexOf(n)];
  const ink='var(--'+color+')', dash=({a:'none',b:'8 3',f:'2 4',o:'9 3 2 3',ink:'5 4',scope:'12 3 3 3'})[color];
  s+='<polyline fill="none" stroke="'+ink+'" stroke-width="2.5" stroke-dasharray="'+dash+'" points="'+b.map((v,k)=>x(k)+','+y(v)).join(' ')+'"/><circle fill="'+ink+'" cx="'+x(i)+'" cy="'+y(b[i])+'" r="4"/>';
  let first=a.findIndex((v,k)=>v<b[k]),last=a.findLastIndex((v,k)=>v>=b[k])+1;
  const inFocus=n===focus.value;
  const selfCell='<span title="Same system" aria-label="Same system">—</span>';
  function step(k){return inFocus?selfCell:k<0||k>end?'none':'<button data-step="'+k+'">'+k+'</button>'}
  if(cross.checked&&n!==focus.value)for(const k of new Set([first,last]))if(k>=0&&k<=end)marks+='<circle cx="'+x(k)+'" cy="'+y(a[k])+'" r="6" fill="var(--bg)" stroke="'+ink+'" stroke-width="2"><title>'+focus.value+' vs '+n+' · edit '+k+'</title></circle>';
  let extra='';
  if(d.extra){
   const [repairs,typical,live]=d.extra[n],ref=d.ends[focus.value];
   const wins=ref.filter((v,j)=>v<d.ends[n][j]).length;
   extra=d.metric==='ms'?'<td>'+repairs.toFixed(3)+'</td><td>'+(d.backend==='chrome' && typical===0?'below resolution':typical.toFixed(1))+'</td><td>'+(inFocus?selfCell:wins+'/'+ref.length)+'</td>':'<td>'+live.toFixed(3)+'</td>';
  }
  rows.push({value:b[i],html:(inFocus?'<tr aria-current="true">':'<tr>')+'<th style="color:'+ink+'">'+n+'</th><td>'+b[0].toFixed(3)+'</td><td>'+b[i].toFixed(3)+'</td>'+(cross.checked?'<td>'+step(first)+'</td><td>'+step(last)+'</td>':'')+extra+'</tr>'});
 }
 svg.innerHTML=s+marks;
 rows.sort((a,b)=>a.value-b.value);
 el('table').innerHTML='<thead><tr><th>'+d.metric+'</th><th>Opening</th><th aria-sort="ascending">Cumulative '+d.metric+' through edit '+i+'</th>'+(cross.checked?'<th>First</th><th>Sustained</th>':'')+(d.extra?(d.metric==='ms'?'<th>All repairs (ms)</th><th>Typical edit (µs)</th><th>Seeds won by '+focus.value+' vs. row at edit '+end+'</th>':'<th>Final live (MB)</th>'):'')+'</tr></thead><tbody>'+rows.map(row=>row.html).join('')+'</tbody>';
 el('detail').textContent=d.extra?(d.metric==='ms'?'Lower is better. Cumulative time includes opening and all repairs through the selected edit. We take the median of totals, so separate medians may not add up. Repairs and seed wins cover the full session. Each win means '+focus.value+' took less time than that row on the same seed. The median for each line can come from a different seed.':(d.lang==='rs'?'Rust live measures net outstanding bytes above prepared inputs.':'OCaml live includes prepared inputs and runtime roots after a major collection.')+' The curve measures requests including temporary allocations. Final live is a snapshot.'):'Earlier experiment. See the appendix for the protocol.';
 if(d.backend)el('detail').textContent='Cumulative wall time includes the first answer and all edits through the cursor. Repairs and seed wins cover the full session. Each win means '+focus.value+' took less time than that row on the same seed. Short edit intervals can fall below the browser clock resolution.';
 el('note').textContent='The highlighted row is the system in focus. A dash marks a comparison with itself. '+(fresh.disabled?'This job had no Fresh control. ':'')+(cross.checked?'Rings mark the first and sustained strict leads of '+focus.value+' over each row through edit '+end+'. Choose a number to inspect it.':'');
}
el('table').onclick=e=>{if(e.target.dataset.step){range.value=e.target.dataset.step;draw()}};
menu.onchange=reset;
for(const c of [focus,fresh,cross,range])c.oninput=draw;
for(const b of document.querySelectorAll('[data-tour]'))b.onclick=()=>{menu.value=b.dataset.tour;reset();if(b.dataset.edit){range.value=b.dataset.edit;draw()}el('case').scrollIntoView()};
window.addEventListener('resize',draw); reset();
function reveal(){let t=document.getElementById(location.hash.slice(1));if(t&&t.closest('#earlier-body')){el('archive').open=true;t.scrollIntoView()}}
window.addEventListener('hashchange',reveal);reveal()
})();
