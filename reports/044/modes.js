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
 let options;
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
  options ??= axes44.controls(panel+'Plot',()=>render(rows));
  const {logX,logY}=options();
  const horizontal=axes44.axis(100000,1000000,logX);
  const vertical=axes44.range(values,logY,true);
  const x=n=>62+(w-96)*horizontal(n);
  const y=v=>286-250*vertical.pos(v);
  const label=(x,y,v,anchor='middle')=>'<text x="'+x+'" y="'+y+'" font-size="14" fill="var(--muted)" text-anchor="'+anchor+'">'+v+'</text>';
  svg.setAttribute('viewBox','0 0 '+w+' 342');
  let ink=label(5,17,'K10 speedup relative to Fresh/vector','start');
  for(const v of vertical.ticks){
   const e=v!==1;
   ink+=label(49,e?y(v)+4:Math.min(y(v)+4,272),axes44.label(v)+'×','end')+'<path stroke="'+(e?'var(--line)':'var(--ink)')+'" stroke-dasharray="'+(e?'none':'5 4')+'" d="M54 '+y(v)+'H'+(w-18)+'"/>';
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
   const breakdown=axes44.controls('regionBreakdown',detail);
   function detail(){
    const [n,k]=by('Case').value.split('-');
    const prefix=+by('Prefix').value;
    const r=rows.find(r=>r.n===+n&&r.task===by('Task').value&&r.client===by('Tree').value+k&&r.prefix===prefix);
    const total=m=>r[m].reduce((a,b)=>a+b,0);
    const max=Math.max(...modes.map(total));
    by('EventCount').textContent=(r.edits-r.cuts).toLocaleString('en-US')+' first-array updates and '+r.cuts+' new leaves in '+r.edits.toLocaleString('en-US')+' edits.';
    const labels=['Lazy (Demanded)','Standing Region'];
    const {logX}=breakdown();
    const values=modes.flatMap(m=>r[m]).filter(v=>v>0).map(v=>v/1e6);
    const lo=Math.floor(Math.log10(Math.min(...values))),hi=Math.max(lo+1,Math.ceil(Math.log10(Math.max(...values))));
    const x=ms=>100*(Math.log10(ms)-lo)/(hi-lo);
    const grid=Array.from({length:hi-lo+1},(_,j)=>{
     const ms=10**(lo+j);
     return '<i style="left:'+x(ms)+'%"><em>'+Number(ms.toPrecision(2))+'</em></i>';
    }).join('');
    by('Breakdown').innerHTML=modes.map((m,i)=>{
     if(logX){
      const dots=r[m].map((v,j)=>v?'<b style="top:'+(5+j*18)+'px;left:'+x(v/1e6)+'%;background:var(--'+['muted','b','c'][j]+')"></b>':'').join('');
      return '<div class="cost44"><strong>'+labels[i]+'</strong><div class="dots44">'+grid+dots+'</div></div>';
     }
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
