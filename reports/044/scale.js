// Every point uses the same three matched Fresh/vector trials as its table row.
(()=>{
 const sizes=[100000,250000,500000,1000000], clients=['c10','m10','k10'];
 const colors=['var(--c)','var(--b)','var(--a)'];
 const names=['CEAL/mrope K10','Adapton/mrope K10','Adapton/levelTree K10'];
 const median=v=>v.slice().sort((a,b)=>a-b)[1];
 function setup(task,data){
  const host=document.getElementById(task+'Scale'),svg=host.querySelector('svg');
  const slider=host.querySelector('input[type=range]'),output=host.querySelector('output');
  const paired=sizes.map(n=>[100,101,102].map(prefix=>{
   const group=data.filter(r=>r.task===task&&r.n===n&&r.symbol===prefix);
   if(group.length!==4||new Set(group.map(r=>r.client)).size!==4)throw Error('Incomplete scale trials');
   return Object.fromEntries(group.map(r=>{
    let total=0;
    return [r.client,r.ns.map(t=>total+=t)]
   }))
  }));
  const options=axes44.controls(svg.id,draw);
  function draw(){
   const edit=+slider.value;
   output.textContent=edit.toLocaleString('en-US');
   const series=clients.map(c=>paired.map(group=>median(group.map(r=>r.fresh[edit]/r[c][edit]))));
   const {logX,logY}=options();
   const horizontal=axes44.axis(100000,1000000,logX);
   const vertical=axes44.range(series.flat(),logY,true);
   const w=Math.max(350,Math.round(host.clientWidth-44)),h=306;
   const x=n=>61+(w-95)*horizontal(n);
   const y=v=>h-(h-30)*vertical.pos(v);
   svg.setAttribute('viewBox','0 0 '+w+' 366');
   const label=(a,b,t,anchor='middle',color='var(--muted)')=>'<text x="'+a+'" y="'+b+'" text-anchor="'+anchor+'" fill="'+color+'" font-size="14">'+t+'</text>';
   let ink=label(6,15,'Speedup relative to Fresh/vector','start');
   for(const v of vertical.ticks){
    const base=v===1,yy=y(v);
    ink+='<path d="M54 '+yy+'H'+(w-18)+'" stroke="'+(base?'var(--ink)':'var(--line)')+'" stroke-width="'+(base?2:1)+'" '+(base?'stroke-dasharray="6 4"':'')+'/>';
    ink+=label(47,base?Math.min(yy+5,h-14):yy+5,axes44.label(v)+'×','end',base?'var(--ink)':'var(--muted)');
   }
   sizes.forEach((n,i)=>{ink+=label(x(n),329,['100k','250k','500k','1M'][i])});
   ink+=label(w/2,357,'Input size');
   series.forEach((ys,i)=>{
    const color=colors[i],path=ys.map((v,j)=>x(sizes[j])+','+y(v)).join(' ');
    ink+='<polyline points="'+path+'" stroke="'+color+'" fill="none" stroke-width="2.6" stroke-linejoin="round" stroke-dasharray="'+['none','9 4','3 4'][i]+'"/>';
   });
   series.forEach((ys,i)=>ys.forEach((v,j)=>{
    const shape=['<circle r="6"/>','<rect x="-5" y="-5" width="10" height="10"/>','<path d="M0 -7 L7 6 H-7Z"/>'][i];
    ink+='<g transform="translate('+x(sizes[j])+' '+y(v)+')" fill="'+colors[i]+'" stroke="var(--bg)" stroke-width="1.4"><title>'+names[i]+' · '+sizes[j].toLocaleString('en-US')+' · '+v.toFixed(2)+'×</title>'+shape+'</g>'
   }));
   svg.innerHTML=ink;
   svg.setAttribute('aria-label',task+' speedup by input size at '+edit+' edits including startup. Exact ratios appear in the table below.');
   host.querySelectorAll('tbody tr').forEach((tr,j)=>{
    const time=c=>median(paired[j].map(r=>r[c][edit]))/1e6;
    ['fresh',...clients].forEach((c,i)=>{
     tr.cells[i+1].innerHTML=time(c).toFixed(2)+' ms<small>'+(i?series[i-1][j].toFixed(2)+'×':'1.00×')+'</small>'
    })
   });
  }
  slider.oninput=draw;
  host.querySelectorAll('button').forEach(button=>button.onclick=()=>{slider.value=button.value;draw()});
  window.addEventListener('resize',draw);
  draw();
 }
 fetch('scale.json').then(r=>r.json()).then(data=>['filter','sum'].forEach(t=>setup(t,data))).catch(()=>{
  for(const h of document.querySelectorAll('.scale44'))h.querySelector('figcaption').textContent='Could not load the plot. The table gives full session times in milliseconds.'
 })
})();
