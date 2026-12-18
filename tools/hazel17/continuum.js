(() => {
  const data = CONTINUUM_DATA
  const el = id => document.getElementById('c'+id)
  const study=el('study'), size=el('size'), shape=el('shape'), metric=el('metric')
  const workloads={
    wide:{chain:'Chain · 1 edit', spread:'Scattered · 10 edits'},
    env:{spread:'Scattered · 100 edits', prefix:'Shared prefix · 10 edits', suffix:'Append _new · 10 edits',shadow:'Shadow · 1 edit',chain:'Chain · 1 edit'},
    route:{spread:'Scattered · 100 edits',dense:'Dense · 100 edits',fan:'Fan · 100 edits'}
  }
  const labels={full8:'D8 · all counts',root8:'D8 · root only',full12:'D12 · all counts',root12:'D12 · root only',
    byte:'Byte',radix:'Compressed',wglobal:'Program',wlocal:'Local','p-1':'Direct'}
  function label(key){
    if(labels[key])return labels[key]
    const w=Number(key.slice(1))
    if(key[0]==='p')return 'p = '+w
    return w===1?'1 bit · binary':w+' bits'
  }
  function fmt(row,i){
    const v=row.at(i)
    return (i===1||i===3?v/2**20:v).toLocaleString('en-US',{maximumFractionDigits:3})
  }
  function display(){
    const wide=study.value==='wide', i=Number(metric.value)
    const rows=Object.entries(data[(wide?'wide-'+size.value:study.value)+'-'+shape.value])
    const values=rows.map(([,r])=>r[i]), best=Math.min(...values), max=Math.max(...values)
    const depth={100:6,1000:9,5000:12}[size.value]
    const notes={chain:'Change the first value. Each subsequent definition reads its predecessor.',
      spread:'Rename unused definitions at scattered sites.',prefix:'Replace x with z and a new index after Editor.Statics.Shared.',
      suffix:'Append _new to the existing spelling.',shadow:'Rename x1879 to x0 and give it a new value.',
      dense:'Each site after the first reads x⌊i/2⌋. Scattered renames can leave uses unbound.',
      fan:'All later sites read x0. The renames leave x0 alone.'}
    el('desc').textContent=(wide?'D'+depth+' · widths clipped to remaining bits. ':'')+notes[shape.value]
    el('bars').innerHTML=rows.map(([k,r])=>`<div class="cbar ${r[i]===best?'cbest':''}"><span>${label(k)}</span><span class="ctrack"><i style="width:${max?100*r[i]/max:0}%"></i></span><span>${fmt(r,i)}</span></div>`).join('')
    const cols=['Setup ms','Initial MiB','Repair ms','Final MiB','Steps','Analyses','Gets','Puts']
    if(study.value==='route')cols.push('Redirects')
    el('values').innerHTML='<thead><tr><th>Method</th>'+cols.map(c=>'<th>'+c+'</th>').join('')+'<th>Repair range · ms</th></tr></thead><tbody>'+
      rows.map(([k,r])=>'<tr><th scope="row">'+label(k)+'</th>'+cols.map((_,j)=>'<td>'+fmt(r,j)+'</td>').join('')+'<td>'+fmt(r,-2)+'–'+fmt(r,-1)+'</td></tr>').join('')+'</tbody>'
  }
  function reset(work){
    size.disabled=study.value!=='wide'
    if(size.disabled)size.value='5000'
    shape.replaceChildren(...Object.entries(workloads[study.value]).map(([k,v])=>new Option(v,k)))
    if(work)shape.value=work
    display()
  }
  study.onchange=()=>reset()
  size.onchange=shape.onchange=metric.onchange=display
  document.querySelectorAll('[data-c]').forEach(b=>b.onclick=()=>{
    const parts=b.dataset.c.split('-')
    study.value=parts[0]
    size.value='5000'
    metric.value='2'
    reset(parts.at(-1))
    study.focus({preventScroll:true})
    el('plot').scrollIntoView({block:'center'})
  })
  reset()
})()
