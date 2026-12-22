(()=>{
 const rows=@@HULLDATA@@;
 const el=id=>document.getElementById('qh-'+id),pick=el('case'),pos=el('step');
 const styles={
  'fresh':['Fresh','f','2 4'], 'isolate':['Adapton','a','none'],
  'ordinary':['Incremental · ordinary','b','8 3'],
  'ordered':['Incremental · ordered read','b','8 3'],
  'twice':['Incremental · two passes','o','8 3 2 3']
 };
 const label=r=>(r.dist==='disk'?'Uniform disk':'Gaussian')+' · '+r.n/1000+'K · '+(r.schedule==='pivot'?'original pivots':'targeted neighbor');
 rows.forEach((r,i)=>pick.add(new Option(label(r),i)));
 pick.value='4';
 function draw(){
  const row=rows[+pick.value], curves=row.curves, step=+pos.value;
  const show=el('fresh').checked;
  const max=Math.max(...Object.entries(curves).filter(([k])=>show||!k.startsWith('fresh')).map(([,c])=>c[32]))*1.05;
  const X=i=>50+i*12.25,Y=v=>209-184*v/max;
  el('label').textContent=step?'Through edit '+step+' · '+(step%2?'removal':'restoration'):'Setup and initial demand';
  el('stale').textContent='On this schedule the ordinary hull and both corrected readers passed all 99 checks. The separate watch was stale on '+row.stale+' demands, including the initial empty read for each seed. The successor changed on '+row.changed+' edits.';
  for(const [id,keys] of [['ordinary',['fresh','isolate','ordinary']],['read',['fresh-read','isolate-read','ordered','twice']]]){
   let svg='<text x="4" y="14">ms</text>';
   for(let i=0;i<=4;i++){
    const v=max*i/4,y=Y(v);
    svg+='<path d="M50 '+y+'H442" stroke="var(--line)"/><text x="45" y="'+(y+4)+'" text-anchor="end">'+v.toFixed(1)+'</text><text x="'+X(i*8)+'" y="228" text-anchor="middle">'+i*8+'</text>';
   }
   svg+='<text x="246" y="246" text-anchor="middle">Edits</text><path d="M'+X(step)+' 24V209" stroke="var(--muted)"/>';
   const plot=el(id);
   el(id+'-times').innerHTML=keys.map(k=>{
    const [name,color,dash]=styles[k.replace('-read','')],c=curves[k];
    const stroke='stroke="var(--'+color+')" stroke-width="2.6" stroke-dasharray="'+dash+'"';
    if(show||!k.startsWith('fresh'))svg+='<polyline fill="none" '+stroke+' points="'+c.map((v,i)=>X(i)+','+Y(v)).join(' ')+'"/><circle cx="'+X(step)+'" cy="'+Y(c[step])+'" r="4" fill="var(--'+color+')"/>';
    return '<p><span><svg style="width:28px;display:inline;vertical-align:middle" viewBox="0 0 28 10"><path d="M0 5H28" '+stroke+'/></svg> '+name+'</span><b>'+c[step].toFixed(3)+' ms</b></p>';
   }).join('');
   plot.innerHTML=svg;
  }
  document.querySelectorAll('[data-hull]').forEach(b=>b.closest('tr').classList.toggle('selected',b.dataset.hull===pick.value));
 }
 for(const id of ['ordinary','read']) el(id).onpointermove=e=>{
  const box=e.currentTarget.getBoundingClientRect();pos.value=Math.round(((e.clientX-box.left)*460/box.width-50)/12.25);draw();
 };
 document.querySelectorAll('[data-hull]').forEach(b=>b.onclick=()=>{
  pick.value=b.dataset.hull;pos.value=32;draw();el('panel').scrollIntoView();
 });
 pick.onchange=el('fresh').onchange=pos.oninput=draw;
 draw();
})();
