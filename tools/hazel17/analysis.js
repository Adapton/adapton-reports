(() => {
  const heap = PROBE_SAMPLES, rename = RENAME_SAMPLES, stable = STABLE_SAMPLES
  const el = id => document.getElementById(id)
  const num = n => n.toLocaleString('en-US')
  const label = m => m==='stable' ? 'Stable IDs' : m==='direct' ? 'Bespoke' : 'General K0 '+m
  function bars(id,rows,metric,unit) {
    const methods=Object.keys(rows)
    const max = Math.max(...methods.map(m=>metric(rows[m]))) || 1
    el(id).innerHTML = methods.map(m=>{
      const v=metric(rows[m])
      return '<div class="bbar"><span>'+label(m)+'</span><div><i style="width:'+(100*v/max)+'%;background:var(--'+(m==='stable'?'old':m==='direct'?'teal':'accent')+')"></i></div><b>'+v.toFixed(v<1 && unit==='ms'?3:2)+' '+unit+'</b></div>'
    }).join('')
  }
  function table(id, rows, cells) {
    const methods=Object.keys(rows)
    el(id).innerHTML=methods.map(m=>'<tr><th scope="row">'+label(m)+'</th>'+cells(rows[m]).map(v=>'<td>'+v+'</td>').join('')+'</tr>').join('')
  }
  function drawHeap(){
    const rows=heap[['probeN','probeStage','probeV'].map(id=>el(id).value).join('-')]
    bars('heapBars',rows,r=>r[2]/1048576,'MiB')
    table('heapRows',rows,([nodes,edges,bytes,gets,puts,checks,ms])=>[nodes,edges,gets,puts,checks].map(num).concat(ms.toFixed(3)))
    el('heapText').textContent='Bespoke retains '+(100*(1-rows.direct[2]/rows.B1[2])).toFixed(1)+'% less heap than general B1 and '+(100*(1-rows.direct[2]/rows.B5[2])).toFixed(1)+'% less than B5.'
  }
  function drawRenames(){
    const followup=el('renameStudy').value==='stable'
    const methods=followup?['B5','direct','stable']:['B1','B5','direct']
    const samples=(followup?stable:rename)[['renameN','renameMode','renameEnd'].map(id=>el(id).value).join('-')]
    const rows=Object.fromEntries(methods.map(m=>[m,samples[m]]))
    bars('timeBars',rows,r=>r[3],'ms')
    table('renameRows',rows,([nodes,edges,bytes,ms,lo,hi])=>[num(nodes),num(edges),num(Math.round(bytes/1024)),lo.toFixed(2)+'–'+hi.toFixed(2)])
    const fastest=methods.reduce((a,b)=>rows[a][3]<rows[b][3]?a:b)
    const smallest=methods.reduce((a,b)=>rows[a][2]<rows[b][2]?a:b)
    el('renameText').textContent=label(fastest)+' has the lowest median time. '+label(smallest)+' retains the least heap.'
  }
  function checkpoints(){
    const end=el('renameEnd'), old=end.value
    const stops=[100,1000,10000,50000]
    if(el('renameN').value==='4') stops.push(200000)
    end.replaceChildren(...stops.map(n=>new Option(num(n),n)))
    end.value=stops.includes(+old)?old:stops[stops.length-1]
    drawRenames()
  }
  for(const id of ['probeN','probeStage','probeV']) el(id).addEventListener('change',drawHeap)
  for(const id of ['renameMode','renameEnd','renameStudy']) el(id).addEventListener('change',drawRenames)
  el('renameN').addEventListener('change',checkpoints)
  const scale=SCALE_SAMPLES
  const editCount=el('budget')
  function drawScale(){
    const mode=el('location5k').value
    const end=+editCount.value
    const rows=scale[mode][end]
    const ordered=Object.fromEntries(['B1','B5','direct','stable'].map(m=>[m,rows[m]]))
    const heap=el('metric5k').value==='heap'
    bars('scaleBars',ordered,r=>heap?r[1]/1048576:r[0],heap?'MiB':'ms')
    const ms=v=>v.toFixed(v<1?3:2)
    const mib=v=>(v/1048576).toFixed(2)
    table('scaleRows',ordered,([time,bytes,delta,nodes,edges,lo,hi])=>[
      ms(time),ms(lo)+'–'+ms(hi),mib(bytes),num(Math.round(delta/1024)),num(nodes),num(edges)])
    el('scaleWork').hidden=mode!=='spread'
    if(mode==='spread') table('scaleCounts',ordered,r=>r.slice(7).map(num))
    const lighter=rows.B5[1]<rows.direct[1]
    const faster=rows.B5[0]<rows.direct[0]
    const contrast=a=>a?'General B5':'Bespoke'
    const ratio=(a,b)=>num(+(Math.max(a,b)/Math.min(a,b)).toFixed(2))
    el('scaleText').textContent=(end===0?'After setup, ':
      contrast(faster)+' was '+ratio(rows.direct[0],rows.B5[0])+'× faster over '+num(end)+(end===1?' rename. ':' renames. '))+
      contrast(lighter)+' retained '+mib(Math.abs(rows.B5[1]-rows.direct[1]))+' MiB less than '+contrast(!lighter)+'.'
  }
  function setScale(n){
    const stops=Object.keys(scale[el('location5k').value]).map(Number)
    editCount.replaceChildren(...stops.map(k=>new Option(k?num(k):'After setup',k)))
    editCount.value=stops.includes(n)?n:100
    if(+editCount.value===0) el('metric5k').value='heap'
    el('metric5k').disabled=+editCount.value===0
    drawScale()
  }
  el('location5k').onchange=()=>setScale(+editCount.value)
  editCount.onchange=()=>setScale(+editCount.value)
  el('metric5k').onchange=drawScale
  for(const button of document.querySelectorAll('[data-scale]')){
    button.onclick=()=>{
      const [mode,n,metric]=button.dataset.scale.split(' ')
      el('location5k').value=mode
      el('metric5k').value=metric
      setScale(+n)
      el('scaleFigure').scrollIntoView({block:'center'})
      editCount.focus({preventScroll:true})
    }
  }
  setScale(100)
  function showStable(){
    el('renameStudy').value='stable'
    el('renameN').value='4'
    el('renameMode').value='fresh'
    el('renameEnd').selectedIndex=-1
    checkpoints()
  }
  el('showStable').onclick=()=>{
    showStable()
    el('turnover').scrollIntoView({block:'center'})
    el('renameStudy').focus({preventScroll:true})
  }
  drawHeap()
  if(location.hash==='#stable-ids') showStable()
  else checkpoints()
})()
