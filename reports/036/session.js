(() => {
  'use strict';
  const data=window.standing36, $=id=>document.getElementById(id+'36');
  const controls=['program','runtime','period'].map($);
  const fmt=n=>n==null?'—':n.toLocaleString('en-US');
  const ms=n=>(n/1000).toFixed(3);
  const pct=(a,b)=>100*(a/b-1);
  const sign=x=>(x>0?'+':'')+x.toFixed(2)+'%';
  const med=x=>[...x].sort((a,b)=>a-b)[1];
  const key=()=>controls.map(el=>el.value).join('-');
  const set=k=>k.split('-').forEach((v,i)=>controls[i].value=v);
  const rival=()=>controls[1].value==='rust'?'Rust Incremental':'JSI';
  const current=()=>data[key()];
  const limit=()=>Number($('range').value);
  const otherLead=d=>{
    const first=d.b.findIndex((y,i)=>y<d.a[i]);
    let i=d.a.length;
    while(i>0 && d.b[i-1]<d.a[i-1]) i--;
    return [first<0?null:first,i===d.a.length?null:i];
  };
  const shade=(x,y)=>100*x>105*y?'miss36':100*x<95*y?'fast36':'band36';
  const pick=(x,y)=>'<td class="'+shade(x,y)+'">'+sign(pct(x,y))+'</td>';
  for(const [k,d] of Object.entries(data)){
    const [p,r,f]=k.split('-'), row=document.createElement('tr');
    const label=Array.from(controls[0].options).find(o=>o.value===p).text;
    const [a,b]=d.repair[2].map(med);
    row.innerHTML='<td><a href="#crossovers" aria-label="'+label+' '+r+' every '+f+' edits">'+label+'</a></td><td>'+(r==='native'?'OCaml':r==='rust'?'Rust':'Chrome')+
      '</td><td>'+f+'</td><td>'+fmt(d.lead[0])+'</td><td>'+fmt(d.lead[1])+'</td>'+
      pick(d.a[3200],d.b[3200])+pick(a,b);
    row.querySelector('a').onclick=()=>{set(k);$('range').value='3200';draw(true)};
    $('all').querySelector('tbody').appendChild(row);
  }
  function chart(svg,gap) {
    const d=current(),n=limit(), W=Math.max(280,Math.round(svg.getBoundingClientRect().width)), H=W<520?240:275;
    const L=55,R=W-14,B=H-33,T=15;
    const xs=d.a.slice(0,n+1).map((a,i)=>gap?pct(a,d.b[i]):a/1000);
    const ys=d.b.slice(0,n+1).map(b=>b/1000);
    const lo=gap?Math.min(-6,Math.floor(Math.min(...xs)/5)*5):0;
    const hi=gap?Math.max(6,Math.ceil(Math.max(...xs)/5)*5):Math.ceil(Math.max(xs[n],ys[n])*1.04);
    const X=i=>L+i*(R-L)/n,Y=x=>B-(x-lo)/(hi-lo)*(B-T);
    const line=(x,y,u,v,c='var(--line)',extra='')=>'<line x1="'+x+'" y1="'+y+'" x2="'+u+'" y2="'+v+'" stroke="'+c+'" '+extra+'/>';
    const label=(x,y,s,anchor='end')=>'<text font-size="12" fill="var(--mute)" x="'+x+'" y="'+y+'" text-anchor="'+anchor+'">'+s+'</text>';
    let html=gap?'<rect x="'+L+'" y="'+Y(5)+'" width="'+(R-L)+'" height="'+(Y(-5)-Y(5))+'" fill="var(--green)" opacity=".12"/>':'';
    const ticks=gap?[lo,-5,0,5,hi].filter((v,i)=>i>0&&i<4||Math.abs(v)>6 && Math.abs(Y(v)-Y(Math.sign(v)*5))>15):[0,1,2,3,4].map(i=>hi*i/4);
    for(const t of ticks) {
      const c=gap?(t===0?'var(--ink)':Math.abs(t)===5?'var(--green)':'var(--line)'):'var(--line)';
      html+=line(L,Y(t),R,Y(t),c,gap&&t!==0?'stroke-dasharray="4 4"':'')+label(L-7,Y(t)+4,gap?t+'%':Number(t.toFixed(1)));
    }
    const div=W<510?2:4;
    for(let i=0;i<=div;i++) {
      const v=n*i/div;
      html+=label(X(v),B+21,fmt(v),i===div?'end':i?'middle':'start');
    }
    const path=(values,color,dash)=>'<path stroke="'+color+'" stroke-width="2.2" fill="none" '+dash+' d="M'+
      values.map((v,i)=>X(i).toFixed(2)+' '+Y(v).toFixed(2)).join('L')+'"/>';
    html+=path(xs,'var(--green)','');
    if(!gap) html+=path(ys,'var(--violet)','stroke-dasharray="7 4"');
    html+='<g class="cursor"></g>';
    svg.setAttribute('viewBox','0 0 '+W+' '+H);
    svg.innerHTML=html;
    svg.onpointermove=event=>{
      if(event.pointerType==='touch')return;
      $('cursor').value=Math.round((event.clientX-svg.getBoundingClientRect().left-L)*n/(R-L));
      inspect();
    };
    return i=>{
      const dot=(y,c)=>'<circle cx="'+X(i)+'" cy="'+Y(y)+'" r="4" fill="'+c+'"/>';
      svg.querySelector('.cursor').innerHTML=line(X(i),T,X(i),B,'var(--mute)')+dot(xs[i],'var(--green)')+(gap?'':dot(ys[i],'var(--violet)'));
    };
  }
  let markers=[];
  function inspect(){
    const i=+$('cursor').value, {a,b}=current();
    $('value').textContent='Edit '+fmt(i)+'  ·  Standing '+ms(a[i])+' ms  ·  '+rival()+' '+ms(b[i])+' ms  ·  '+sign(pct(a[i],b[i]));
    markers.forEach(mark=>mark(i));
  }
  function draw(reset){
    const d=current(),peer=otherLead(d);
    $('legend').textContent=rival()+' · dashed';
    $('legend').href=controls[1].value==='rust'?'#rust36':'#peer36';
    $('baseline').textContent=rival();
    $('cursor').max=limit();
    if(reset)$('cursor').value=limit();
    markers=[chart($('times'),false),chart($('gap'),true)];
    inspect();
    const pairs=d.repair.map(vals=>vals.map(med));
    const delta=d.final[0].map((x,i)=>sign(pct(x,d.final[1][i])));
    $('outcome').innerHTML='<h4>Through edit 3,200 · full session</h4><p>First / sustained lead &nbsp; <b>Standing</b> '+
      d.lead.map(fmt).join(' / ')+' &nbsp; <b>'+rival()+'</b> '+peer.map(fmt).join(' / ')+
      '</p><p>First / sustained inside ±5% &nbsp; <b>'+d.band.map(fmt).join(' / ')+
      '</b> &nbsp; Within the +5% ceiling from edit &nbsp; <b>'+fmt(d.ceiling)+'</b></p>'+
      '<div class="scroll"><table><thead><tr><th>Interval</th><th>Standing (ms)</th><th>'+rival()+' (ms)</th><th>Gap</th></tr></thead><tbody>'+
      [[d.a[0],d.b[0]],...pairs,[d.a[3200],d.b[3200]]].map(([a,b],i)=>'<tr><td>'+
      ['Opening','Edits 1–128','129–1,152','1,153–3,200','Whole session'][i]+'</td><td>'+ms(a)+'</td><td>'+ms(b)+'</td>'+pick(a,b)+'</tr>').join('')+
      '</tbody></table></div><p>Full-session gaps by seed (17, 42, 73) &nbsp; '+delta.join(' · ')+
      '. Median individual repair in microseconds (Standing / '+rival()+') &nbsp; '+d.single.map(x=>med(x).toFixed(1)).join(' / ')+
      '. A zero reflects timer resolution. Interval medians need not sum to the median total.</p>';
  }
  set(location.hash==='#rustplots'?'scope-rust-9':'scope-native-9');
  document.getElementById('rustlink').onclick=()=>{set('scope-rust-9');draw(true)};
  for(const el of [...controls,$('range')])el.onchange=()=>draw(true);
  $('cursor').oninput=inspect;
  window.addEventListener('resize',()=>draw(false));
  draw(true);
})();