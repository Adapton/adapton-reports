// Group by matching prefix. Average both client orders before forming ratios.
(()=>{
 function comparison(panel, file, variant, title){
 const by=id=>document.getElementById(panel+id);
 const median=a=>a.slice().sort((a,b)=>a-b)[1];
 const fmt=v=>v.toFixed(2)+'×';
 const sizes=[100000,250000,500000,1000000];
 const modes=['demanded',variant];
 const names=['Demanded',title];
 const color=['var(--b)','var(--a)'];
 function render(rows){
  const tree=by('Tree').value, task=by('Task').value;
  const editsOnly=by('Cost').value==='edits';
  const units=editsOnly?'µs':'ms';
  const stamp=v=>v.toFixed(2)+' '+units;
  function pair(n,k){
   const triples=rows.filter(r=>r.n===n&&r.task===task&&r.client===tree+k);
   if(new Set(triples.map(r=>r.prefix)).size!==3||triples.length!==3)throw Error('Missing paired trial');
   function cost(r,m){
    const times=variant==='region'?[r[m]]:r[m];
    return times.reduce((a,[setup,local,rebuild=0])=>a+(editsOnly?(local+rebuild)/r.edits/1000:(setup+local+rebuild)/1e6),0)/times.length;
   }
   const ratios=(a,b)=>triples.map(r=>cost(r,a)/cost(r,b));
   return {
    fresh:median(triples.map(r=>cost(r,'fresh'))),
    times:modes.map(m=>median(triples.map(r=>cost(r,m)))),
    speeds:modes.map(m=>median(ratios('fresh',m))),
    relative:ratios('demanded',variant)
   }
  }
  const entries=sizes.map(n=>pair(n,10));
  const values=entries.flatMap(p=>p.speeds);
  const svg=by('Plot'),w=Math.max(360,Math.round(svg.clientWidth));
  const lo=Math.min(-1,Math.floor(Math.log2(Math.min(...values))));
  const hi=Math.max(1,Math.ceil(Math.log2(Math.max(...values))));
  const x=n=>62+(n-100000)*(w-96)/900000;
  const y=v=>286-250*(Math.log2(v)-lo)/(hi-lo);
  const label=(x,y,v,anchor='middle')=>'<text x="'+x+'" y="'+y+'" font-size="14" fill="var(--muted)" text-anchor="'+anchor+'">'+v+'</text>';
  svg.setAttribute('viewBox','0 0 '+w+' 342');
  let ink=label(5,17,'K10 speedup relative to Fresh/vector','start');
  for(let e=lo;e<=hi;e++){
   const v=2**e;
   ink+=label(49,y(v)+4,v+'×','end')+'<path stroke="'+(e?'var(--line)':'var(--ink)')+'" stroke-dasharray="'+(e?'none':'5 4')+'" d="M54 '+y(v)+'H'+(w-18)+'"/>';
  }
  sizes.forEach((n,i)=>{ink+=label(x(n),308,['100k','250k','500k','1M'][i])});
  ink+=label(w/2,335,'Input size');
  for(let j=0;j<2;j++){
   ink+='<polyline stroke="'+color[j]+'" stroke-width="2.6" fill="none" stroke-dasharray="'+(j?'7 5':'none')+'" points="'+entries.map((p,i)=>x(sizes[i])+','+y(p.speeds[j])).join(' ')+'"/>';
   entries.forEach((p,i)=>{
    ink+='<g transform="translate('+x(sizes[i])+' '+y(p.speeds[j])+')"><title>'+names[j]+' '+fmt(p.speeds[j])+'</title>'+(j?'<rect x="-4" y="-4" width="8" height="8" fill="'+color[j]+'"/>':'<circle r="7" fill="var(--panel)" stroke="'+color[j]+'" stroke-width="2.5"/>')+'</g>'
   })
  }
  svg.innerHTML=ink;
  const client=tree==='m'?'Adapton/mrope':'Adapton/levelTree';
  by('Legend').innerHTML=names.map((m,j)=>'<span style="color:'+color[j]+'">'+(j?'■ ':'○ ')+client+' K10 · '+m+'</span>').join('');
  by('Measure').textContent=editsOnly?'Mean time per edit, excluding startup':'Whole session, including startup';
  by('Rows').innerHTML=[[100000,4],[100000,7],...sizes.map(n=>[n,10])].map(([n,k])=>{
   const p=pair(n,k);
   return '<tr><th>'+n.toLocaleString('en-US')+' · K'+k+'</th><td>'+stamp(p.fresh)+'</td>'+p.times.map((t,i)=>'<td>'+stamp(t)+'<small>'+fmt(p.speeds[i])+'</small></td>').join('')+
    '<td>'+fmt(median(p.relative))+'<small>'+fmt(Math.min(...p.relative))+' – '+fmt(Math.max(...p.relative))+'</small></td></tr>'
  }).join('');
 }
 fetch(file).then(r=>r.json()).then(rows=>{
  if(variant==='region'){
   function detail(){
    const [n,k]=by('Case').value.split('-');
    const prefix=+by('Prefix').value;
    const r=rows.find(r=>r.n===+n&&r.task===by('Task').value&&r.client===by('Tree').value+k&&r.prefix===prefix);
    const total=m=>r[m].reduce((a,b)=>a+b,0);
    const max=Math.max(...modes.map(total));
    by('EventCount').textContent=(r.edits-r.cuts).toLocaleString('en-US')+' first-array updates and '+r.cuts+' new leaves in '+r.edits.toLocaleString('en-US')+' edits.';
    const labels=['Lazy (Demanded)','Standing Region'];
    by('Breakdown').innerHTML=modes.map((m,i)=>{
     const bar=r[m].map((v,j)=>'<span style="width:'+100*v/max+'%;background:var(--'+['muted','b','c'][j]+')"></span>').join('');
     return '<div class="cost44"><strong>'+labels[i]+'</strong><div>'+bar+'</div></div>'
    }).join('');
    const ms=x=>(x/1e6).toFixed(2)+' ms';
    function outcome(part,delta){
     if(Math.abs(delta)<5000)return 'The modes differ by less than 0.005 ms on '+part+'.';
     const winner=delta>0?'Standing Region':'Lazy evaluation';
     return winner+' saves '+ms(Math.abs(delta))+' on '+part+'.';
    }
    const delta=i=>r.demanded[i]-r.region[i];
    by('Verdict').textContent=[
     outcome('startup',delta(0)),
     outcome('ordinary updates',delta(1)),
     r.cuts?outcome('edits that add leaves',delta(2)):'No edit adds a leaf.',
     outcome('the full session',total('demanded')-total('region'))
    ].join(' ');
    by('Parts').innerHTML=modes.map((m,i)=>'<tr><th>'+labels[i]+'</th>'+r[m].map((v,j)=>'<td>'+(j===2&&!r.cuts?'—':ms(v))+'</td>').join('')+'<td>'+ms(total(m))+'</td></tr>').join('');
   }
   for(const id of ['Case','Prefix'])by(id).onchange=detail;
   for(const id of ['Tree','Task'])by(id).addEventListener('change',detail);
   detail()
  }
  for(const id of ['Tree','Task','Cost'])by(id).onchange=()=>render(rows);
  window.addEventListener('resize',()=>render(rows));
  render(rows)
 }).catch(()=>{by('Measure').textContent='Could not load the trials. See the replay appendix.'});
 }
 comparison('mode','modes.json','standing','Standing Group');
 comparison('region','region.json','region','Standing Region');
})();
