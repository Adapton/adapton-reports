// Numeric axes start linear. A log axis keeps zero in a separate, labeled slot.
const axes44 = (() => {
  function axis(low, high, log, firstPositive, zeroSpace = .10) {
    if (!log) return v => (v-low)/(high-low);
    const start = low === 0 ? firstPositive : low;
    const offset = low === 0 ? zeroSpace : 0;
    return v => v === 0 ? 0 : offset + (1-offset)*Math.log(v/start)/Math.log(high/start);
  }

  function edits(first,last,log) {
    const pos=axis(first,last,log,1);
    const ticks=log ? [0,1,4,16,64,256,1024,last].filter(v=>v>=first && (v<=last/3 || v===last))
                    : [first,last/4,last/2,3*last/4,last];
    function nearest(fraction) {
      const t=Math.max(0,Math.min(1,fraction));
      if(!log)return Math.round(first+t*(last-first));
      if(!first && t<.05)return 0;
      const v=last**(first?t:Math.max(0,(t-.1)/.9));
      const a=Math.floor(v),b=Math.ceil(v);
      return t-pos(a)<pos(b)-t?a:b;
    }
    return {pos,ticks,nearest};
  }

  function range(values,log,speed=false) {
    const min=Math.min(...values),max=Math.max(...values);
    if(log){
      const lo=Math.floor(Math.log2(speed?Math.min(.5,min):min));
      const hi=Math.max(lo+1,Math.ceil(Math.log2(speed?Math.max(2,max):max)));
      const step=Math.ceil((hi-lo)/6);
      const ticks=[];
      for(let e=lo;e<=hi;e++)if(e%step===0)ticks.push(2**e);
      return {pos:axis(2**lo,2**hi,true),ticks};
    }
    const target=Math.max(max*1.04,speed?1.1:0)/5;
    const unit=10**Math.floor(Math.log10(target));
    const step=[1,2,2.5,5,10].find(v=>v*unit>=target)*unit;
    const high=Math.ceil(5*target/step)*step;
    const pos=axis(0,high,false);
    const ticks=Array.from({length:Math.round(high/step)+1},(_,i)=>i*step);
    if(!speed)return {pos,ticks};
    // Reserve room for the equality label even when the series is far above it.
    const labels=ticks.filter(v=>v===0 || Math.abs(pos(v)-pos(1))>.08);
    return {pos,ticks:[...labels,1].sort((a,b)=>a-b)};
  }

  function label(v) {
    if(v>0 && v<.25 && Number.isInteger(1/v))return '1/'+(1/v);
    return String(+v.toPrecision(4));
  }

  function controls(id,redraw) {
    const x=document.getElementById(id+'XLog'),y=document.getElementById(id+'YLog');
    const note=document.getElementById(id+'ScaleNote');
    function update(){
      const logX=x.checked,logY=!!y?.checked;
      const notes=[];
      if(logX && ['fplot','chart','trace106'].includes(id) && (id!=='chart'||document.getElementById('metric').value==='total'))
        notes.push('The separate 0 tick marks the start. The log scale begins at edit 1.');
      if(logY && id==='trace106')notes.push('Zero calls sit below the log scale.');
      if(id==='regionBreakdown')notes.push(logX?'Each dot shows a separate duration in ms. A missing dot means no new leaf.':'Bar lengths add up to session time.');
      note.textContent=notes.join(' ');
      note.hidden=!notes.length;
      return {logX,logY};
    }
    x.onchange=redraw;
    if(y)y.onchange=redraw;
    return update;
  }
  return {axis,edits,range,label,controls};
})();

(() => {
  const chart=document.getElementById('trace106');
  const options=axes44.controls('trace106',draw);
  const events=[[58,8],[93,175],[222,176]];
  function draw(){
    const {logX,logY}=options();
    const edits=axes44.edits(0,512,logX);
    const x=i=>50+512*edits.pos(i);
    const pos=axes44.axis(0,logY?256:200,logY,1,.18);
    const y=v=>170-120*pos(v);
    let svg='<g font-size="16" fill="var(--muted)"><text x="50" y="18">Recursive balance calls · CEAL/mrope K10</text>';
    for(const v of logY?[0,1,4,16,64,256]:[0,100,200]){
      svg+='<path d="M50 '+y(v)+'H562" stroke="var(--'+(v?'line':'ink')+')" stroke-dasharray="4 4"/><text text-anchor="end" x="40" y="'+(y(v)+5)+'">'+v+'</text>';
    }
    for(const i of edits.ticks)svg+='<text text-anchor="middle" x="'+x(i)+'" y="193">'+i+'</text>';
    svg+='<text text-anchor="middle" x="306" y="217">Completed edits</text>';
    for(const [i,v] of events){
      svg+='<g fill="var(--c)"><title>Edit '+i+' · '+v+' calls</title><path stroke="var(--c)" stroke-width="3" d="M'+x(i)+' 170V'+y(v)+'"/><circle cx="'+x(i)+'" cy="'+y(v)+'" r="5"/><text text-anchor="middle" x="'+x(i)+'" y="'+(y(v)-12)+'">'+v+'</text></g>';
    }
    chart.innerHTML=svg+'</g>';
  }
  draw();
})();
