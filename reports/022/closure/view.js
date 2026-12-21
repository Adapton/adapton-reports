(async () => {
  const el = id => document.getElementById('tc-'+id)
  const fmt = x => x.toLocaleString('en-US')
  const speed = x => '<span class="cross '+(x<.7?'slow':x<.95?'c20':x<2?'':x<5?'c10':x<10?'c5':'c1')+'">'+x.toFixed(2)+'×</span>'
  const chip = x => x===null?'—':'<span class="cross '+(x<=1?'c1':x<=5?'c5':x<=10?'c10':x<=20?'c20':'')+'">'+x+'</span>'
  const ms = x => (x/1000).toFixed(3)
  const name = {head:'Chain · head',tail:'Chain · tail',shortcut:'Diamond · shortcut',arm:'Diamond · arm',rings:'16-node rings',ring:'One ring',spare:'Spare bridge',bridge:'Only bridge'}
  let data
  try {
    data=(await Promise.all([1024,4096].map(async n=>{
      const r=await fetch('closure/'+n+'.json')
      if(!r.ok) throw Error(r.status)
      return r.json()
    }))).flat()
  } catch {
    el('status').textContent='The sweep could not load. See the linked JSON below.'
    return
  }
  let shape='shortcut',chosen,base
  const headers=['Graph and edit','K','Chunks','Longest','Startup','Cross','By seed','Per edit','At 32','Signals','Reruns','Rows solved','Pairs changed']
  function update(){
    const n=+el('size').value, k=+el('level').value
    const rows=data.filter(r=>r.n===n && r.k && (!k || r.k===k))
    if(!rows.some(r=>r.shape===shape))shape='shortcut'
    if(!rows.includes(chosen) || chosen.shape!==shape)chosen=rows.find(r=>r.shape===shape&&r.k===6)||rows.find(r=>r.shape===shape)
    el('grid').innerHTML='<thead><tr>'+headers.map(h=>'<th>'+h+'</th>').join('')+'</tr></thead><tbody>'+rows.map((r,i)=>{
      const button='<button data-row="'+i+'" aria-pressed="'+(r===chosen)+'">'+name[r.shape]+'</button>'
      const fields=[button,'K'+r.k,r.blocks,fmt(r.longest),r.startup.toFixed(2)+'×',chip(r.cross),r.seeds.map(chip).join(' '),speed(r.perEdit),speed(r.speed),...[0,1,5,6].map(j=>fmt(r.peaks[j]))]
      return '<tr>'+fields.map((v,j)=>'<td data-label="'+headers[j]+'">'+v+'</td>').join('')+'</tr>'
    }).join('')+'</tbody>'
    el('grid').onclick=e=>{
      const b=e.target.closest('button')
      if(!b)return
      chosen=rows[b.dataset.row];shape=chosen.shape
      el('grid').querySelectorAll('button').forEach(x=>x.setAttribute('aria-pressed',String(x===b)))
      draw()
    }
    draw()
  }
  function draw(){
    const r=chosen, i=+el('edit').value, j=+el('metric').value
    base=data.find(v=>v.shape===r.shape&&v.n===r.n&&!v.k)
    el('status').textContent=name[shape]+' · '+fmt(r.n)+' vertices · K'+r.k+' · '+(r.cross===null?'no sustained crossing':'crossing at edit '+r.cross)+' · median per edit '+fmt(base.editUs)+' µs fresh ÷ '+fmt(r.editUs)+' µs repair = '+r.perEdit.toFixed(2)+'×'
    const x=t=>84+t*19,cap=Math.max(base.us[32],r.us[32])*1.04,y=t=>178-t*160/cap
    let p='<g fill="currentColor" font-size="13">'
    for(let t=0;t<=4;t++){
      const v=t*cap/4
      p+='<path d="M84 '+y(v)+'h608" stroke="var(--line)"/><text x="76" y="'+(y(v)+4)+'" text-anchor="end">'+Number((v/1000).toPrecision(3))+'</text><text text-anchor="middle" x="'+x(t*8)+'" y="197">'+t*8+'</text>'
    }
    for(const [c,a] of [['violet',base.us],['a',r.us]])p+='<polyline points="'+a.map((v,t)=>x(t)+','+y(v)).join(' ')+'" fill="none" stroke="var(--'+c+')" stroke-width="3"/>'
    if(r.cross!==null)p+='<circle cx="'+x(r.cross)+'" cy="'+y(r.us[r.cross])+'" r="5" fill="var(--warn)"/>'
    el('plot').innerHTML=p+'<path d="M'+x(i)+' 12v166" stroke="currentColor" opacity=".55"/></g>'
    el('value').textContent='Edit '+i+' · fresh '+ms(base.us[i])+' ms · Adapton '+ms(r.us[i])+' ms · '+(base.us[i]/r.us[i]).toFixed(2)+'× cumulative'
    const peak=r.peaks[j],colors=['a','violet','warn']
    let bars='<g fill="currentColor" font-size="13"><text x="76" text-anchor="end" y="16">'+fmt(peak)+'</text><text x="76" y="96" text-anchor="end">0</text><path d="M84 12h608M84 92h608" stroke="var(--line)"/>'
    r.counts.forEach((seq,s)=>seq.slice(1).forEach((z,t)=>{
      const h=80*z[j]/(peak||1)
      bars+='<rect x="'+(x(t+1)-7+5*s)+'" y="'+(92-h)+'" width="4.5" height="'+h+'" fill="var(--'+colors[s]+')"/>'
    }))
    el('bars').innerHTML=bars+[1,8,16,24,32].map(t=>'<text x="'+x(t)+'" text-anchor="middle" y="110">'+t+'</text>').join('')+'<path d="M'+x(i)+' 6v86" stroke="currentColor" opacity=".55"/></g>'
    const label=t=>t===0?'Initial answer':(t%2?'Remove':'Restore')
    el('read').textContent=label(i)+' · '+r.counts.map((a,s)=>(i?r.edges[s][Math.floor((i-1)/2)].join(' → ')+' = ':'')+fmt(a[i][j])).join('   /   ')
    const s=r.counts.findIndex(seq=>seq.slice(1).some(v=>v[j]===peak))
    const t=r.counts[s].findIndex((v,t)=>t>0&&v[j]===peak)
    el('peak').textContent=peak?'First peak in seed order · '+fmt(peak)+' · seed '+(12345+s)+' · edit '+t+' · '+label(t)+' '+r.edges[s][Math.floor((t-1)/2)].join(' → '):'Zero on every repair'
    el('peak').disabled=!peak
    el('peak').onclick=()=>{el('edit').value=t;draw()}
  }
  el('size').onchange=el('level').onchange=update
  el('metric').onchange=el('edit').oninput=draw
  for(const svg of [el('plot'),el('bars')])svg.onpointermove=e=>{
    if(e.pointerType!=='mouse')return
    const x=new DOMPoint(e.clientX,e.clientY).matrixTransform(svg.getScreenCTM().inverse()).x
    const i=Math.max(0,Math.min(32,Math.round((x-84)/19)))
    if(+el('edit').value!==i){el('edit').value=i;draw()}
  }
  update()
})()
