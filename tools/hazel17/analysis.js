(() => {
  const heap = PROBE_SAMPLES, rename = RENAME_SAMPLES, stable = STABLE_SAMPLES
  const el = id => document.getElementById(id)
  const num = n => n.toLocaleString('en-US')
  const label = m => m==='stable' ? 'Stable IDs' : m==='direct' ? 'Bespoke' : 'General K0 '+m
  function bars(id,rows,metric,unit) {
    const methods=Object.keys(rows)
    const max = Math.max(...methods.map(m=>metric(rows[m])))
    el(id).innerHTML = methods.map(m=>{
      const v=metric(rows[m])
      return '<div class="bbar"><span>'+label(m)+'</span><div><i style="width:'+(100*v/max)+'%;background:var(--'+(m==='stable'?'old':m==='direct'?'teal':'accent')+')"></i></div><b>'+v.toFixed(2)+' '+unit+'</b></div>'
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
