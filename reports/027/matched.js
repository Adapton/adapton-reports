const get=id=>document.getElementById(id)
const [runs,counts,forks,control,ml,rs]=await Promise.all(['compare','matched','aligned','aligned-time','ml-events','rs-events'].map(x=>fetch('ports/'+x+'.json').then(r=>r.json())))
const ms=n=>(n/1e6).toFixed(3),ratio=n=>n.toFixed(2)+'×'
const tr=values=>'<tr>'+values.map(x=>'<td>'+x+'</td>').join('')+'</tr>'
const crossing=c=>c==null?'—':c
const setting=get('setting')
for(const r of runs)setting.add(new Option(r.n/1000+'K · K'+r.k))
function show(){
 const run=runs[setting.selectedIndex],same=r=>r.n===run.n&&r.k===run.k
 const clients=[['OCaml',run.ml,run.mlFresh],['Rust',run.rs,run.rsFresh],['Rust · share output',run.shared,run.rsFresh]]
 get('times').innerHTML=clients.map(([name,c,f])=>tr([name,ms(c.start),ms(f.start),ratio(c.start/f.start),ms(f.median),ms(c.median),ratio(c.perEdit),crossing(c.first),crossing(c.cross),ratio(c.speed)])).join('')
 get('outcome').textContent=run.n===10000?'Neither Rust version holds a lead through edit 128. '+(run.k===8?'Sharing briefly moves ahead at edit 80.':'Both medians exceed fresh sort time.'):'The original Rust port first leads at edit '+run.rs.first+' and stays ahead from edit '+run.rs.cross+'. Sharing holds the lead from edit '+run.shared.cross+'.'
 const collect=(arr,key)=>arr.filter(same).flatMap(r=>r[key].slice(1))
 const a=collect(counts,'ml'),b=collect(counts,'rs'),c=collect(forks,'aligned')
 get('counts').innerHTML=[['OCaml',a],['Rust',b],['Rust · fork calls',c]].map(([name,v])=>tr([name,...v[0].map((_,j)=>{
  const z=v.map(r=>r[j]).sort((x,y)=>x-y),i=z.length/2
  return ((z[i-1]+z[i])/2).toLocaleString('en-US')+' / '+z.at(-1).toLocaleString('en-US')
 })])).join('')
 const match=j=>a.filter((r,i)=>r[j]===b[i][j]).length
 get('agree').textContent='Of 384 replacements, the original ports agree on signals for '+match(0)+', misses for '+match(2)+' and merged item counts for '+match(4)+'.'
 const {rs:base,aligned}=control.find(same)
 get('forkcost').textContent='Separate fork trial · Median Rust repair '+ms(base.median)+' → '+ms(aligned.median)+' ms. Sustained crossing '+crossing(base.cross)+' → '+crossing(aligned.cross)+'. Cumulative speedup at edit 128 changes from '+ratio(base.speed)+' to '+ratio(aligned.speed)+'. Compare within this trial because the control varies between runs.'
}
setting.onchange=show;show()
const edit=get('edit'),fixed=counts.find(r=>r.n===50000&&r.k===9&&r.seed===12345)
function history(){
 const i=+edit.value,[p,v]=fixed.edits[i]
 get('which').textContent='Edit '+i+' · slot '+p+' (zero-based) → '+v.toLocaleString('en-US')
 const clients=[['OCaml',ml,'ml'],['Rust',rs,'rs']]
 get('historyRows').innerHTML=clients.map(([name,log,k])=>tr([name,...log.counts[i],fixed[k][i][4].toLocaleString('en-US')])).join('')
 get('names').innerHTML=clients.map(([name,log])=>'<div><b>'+name+'</b><ol>'+log.repairs[i].map(code=>'<li class="'+(code>0?'rerun':'')+'">'+log.names[Math.abs(code)-1]+' · '+(code>0?'rerun':'aligned')+'</li>').join('')+'</ol></div>').join('')
}
document.querySelectorAll('[data-step]').forEach(b=>b.onclick=()=>{edit.value=b.dataset.step;history()})
edit.oninput=history;history()
