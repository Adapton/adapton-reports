(async function(){
  const root=document.getElementById('matrix-scale')
  const el=id=>root.querySelector('#mx-'+id)
  const [kind,size,side,charge,k,edit,metric]=['kind','size','side','charge','k','edit','metric'].map(el)
  const fmt=x=>x.toLocaleString('en-US'),ms=x=>(x/1000).toFixed(3)
  const chip=c=>c===null?'—':'<span class="cross '+(c<=1?'c1':c<=5?'c5':c<=10?'c10':c<=20?'c20':'')+'">'+c+'</span>'
  const speed=x=>'<span class="cross '+(x<.7?'slow':x<.95?'c20':x<2?'':x<5?'c10':x<10?'c5':'c1')+'">'+x.toFixed(2)+'×</span>'
  let rows,controls
  try{
    rows=(await Promise.all(['dense','sparse'].map(async type=>{
      const r=await fetch('polish/'+type+'-scale.json')
      if(!r.ok)throw Error(r.status)
      return r.json()
    }))).flat()
    controls=await (await fetch('polish/sparse-control.json')).json()
  }catch(e){el('value').textContent='Could not load the sweep. The data files are linked below.';return}
  const list=(s,values,wanted)=>{
    s.replaceChildren(...values.map(v=>new Option(v,v)))
    if(values.includes(+wanted))s.value=wanted
  }
  function setup(){
    const sizes=[...new Set(rows.filter(r=>r.dist===kind.value).map(r=>r.n))]
    list(size,sizes,sizes.at(-1))
    refresh(true)
  }
  let base,chosen
  function refresh(reset){
    const group=rows.filter(r=>r.dist===kind.value&&r.side===side.value&&r.n===+size.value)
    base=group.find(r=>r.client==='fresh')
    const extra=controls.find(r=>kind.value==='sparse'&&r.side===side.value&&r.n===+size.value)
    el('control').hidden=!extra
    if(!extra&&charge.value==='control')charge.value='us'
    base.control=extra?.us
    const options=group.filter(r=>r.client==='inc')
    const best=options.reduce((a,b)=>a.speed>b.speed?a:b)
    list(k,options.map(r=>r.k),reset?best.k:k.value)
    chosen=options.find(r=>r.k===+k.value)
    const keys=['K','Strips','Longest','Prep ms','Startup','Cross','By seed','Per edit','At 32',...(extra?['Touched cross','Touched at 32']:[]),'Signals','Reruns','Gets','Tiles','Multiply-adds']
    el('grid').innerHTML='<thead><tr>'+keys.map(t=>'<th>'+t+'</th>').join('')+'</tr></thead><tbody>'+options.map(r=>{
      const [signals,reruns,,gets,tiles,ops]=r.peaks
      const cut=extra?r.us.findLastIndex((v,i)=>v>=extra.us[i])+1:0
      const cells=['<button aria-pressed="'+(chosen===r)+'" title="Nominal width '+(2**r.k)+'" data-k="'+r.k+'">K'+r.k+'</button>',r.strips,r.longest,ms(r.prep),(r.startup.toFixed(2)+'×'),chip(r.cross),r.seeds.map(chip).join(' '),speed(r.perEdit),speed(r.speed),...(extra?[chip(cut>32?null:cut),speed(extra.us[32]/r.us[32])]:[]),fmt(signals),fmt(reruns),fmt(gets),fmt(tiles),fmt(ops)]
      return '<tr'+(chosen===r?' class="picked"':'')+'>'+cells.map((x,i)=>'<td data-label="'+keys[i]+'">'+x+'</td>').join('')+'</tr>'
    }).join('')+'</tbody>'
    el('details').textContent='K'+chosen.k+' · nominal width '+2**chosen.k+' · observed mean '+(chosen.n/chosen.strips).toFixed(1)+' · longest '+chosen.longest+' · median preparation time, fresh '+ms(base.prep)+' ms and Adapton '+ms(chosen.prep)+' ms.'
    draw()
  }
  function draw(){
    const key=charge.value
    const [a,b]=[base[key],chosen[key==="control"?"us":key]]
    const at=+edit.value,x=i=>77+i*19,cut=b.findLastIndex((v,i)=>v>=a[i])+1
    const cap=Math.max(a[32],b[32])*1.045
    const y=v=>178-158*v/cap
    let s='<g font-size="13" fill="currentColor">'
    for(let i=0;i<=4;i++){
      const v=i*cap/4
      s+='<path d="M77 '+y(v)+'h608" stroke="var(--line)"/><text x="69" text-anchor="end" y="'+(y(v)+4)+'">'+Number((v/1000).toPrecision(3))+'</text><text x="'+x(i*8)+'" text-anchor="middle" y="199">'+i*8+'</text>'
    }
    for(const [v,c] of [[a,'violet'],[b,'a']]){
      s+='<polyline stroke="var(--'+c+')" stroke-width="3" fill="none" points="'+v.map((t,i)=>x(i)+','+y(t)).join(' ')+'"/>'
    }
    if(cut<=32)s+='<circle fill="var(--warn)" cx="'+x(cut)+'" cy="'+y(b[cut])+'" r="5"/>'
    el('plot').innerHTML=s+'<path stroke="currentColor" opacity=".6" d="M'+x(at)+' 10v168"/></g>'
    el('value').textContent='Edit '+at+' · fresh '+ms(a[at])+' ms · Adapton '+ms(b[at])+' ms · '+(a[at]/b[at]).toFixed(2)+'× cumulative · startup '+(b[0]/a[0]).toFixed(2)+'× · '+(cut>32?'no crossing':'crossing at '+cut)
    const values=chosen.counts.map(seq=>seq.map(c=>c[+metric.value]))
    const peak=Math.max(...values.flatMap(v=>v.slice(1)),1)
    const colors=['a','violet','warn']
    el('cost').innerHTML='<g fill="currentColor" font-size="13"><text x="69" y="17" text-anchor="end">'+fmt(peak)+'</text><text x="69" y="95" text-anchor="end">0</text><path stroke="var(--line)" d="M77 12H685 M77 92H685"/>'+values.map((v,j)=>v.slice(1).map((z,i)=>'<rect x="'+(x(i+1)+j*5-7)+'" y="'+(92-80*z/peak)+'" width="4.5" height="'+80*z/peak+'" fill="var(--'+colors[j]+')"/>').join('')).join('')+'<path stroke="currentColor" opacity=".6" d="M'+x(at)+' 4v92"/>'+[1,8,16,24,32].map(i=>'<text x="'+x(i)+'" y="110" text-anchor="middle">'+i+'</text>').join('')+'</g>'
    el('counts').textContent=(at===0?'Initial answer':('Edit '+at+' · '+(at%2?'remove':'restore')))+' · '+metric.selectedOptions[0].text+' · '+values.map(v=>fmt(v[at])).join(' / ')
  }
  kind.onchange=setup
  side.onchange=size.onchange=()=>refresh(true)
  k.onchange=()=>refresh(false)
  edit.oninput=metric.onchange=charge.onchange=draw
  el('grid').onclick=e=>{const btn=e.target.closest('button');if(btn){k.value=btn.dataset.k;refresh(false)}}
  for(const svg of [el('plot'),el('cost')])svg.onpointermove=e=>{
    if(e.pointerType!=='mouse')return
    const x=new DOMPoint(e.clientX,e.clientY).matrixTransform(svg.getScreenCTM().inverse()).x
    const i=Math.max(0,Math.min(32,Math.round((x-77)/19)))
    if(+edit.value!==i){edit.value=i;draw()}
  }
  setup()
})()
