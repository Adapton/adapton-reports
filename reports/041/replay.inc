<div id="views">
<div class="pick">
<label>Window <select><option value="moving">Moving</option><option value="fixed">Fixed</option></select></label>
<label>Read <select><option>1</option><option>5</option><option>10</option><option>25</option><option>50</option><option>100</option></select> of 100</label>
<label>Step <input type="range" min="0" max="32" value="2"></label>
<button type="button">Next edit</button>
</div>
<div class="panel">
<div class="trees" aria-hidden="true"></div>
<div><b>List · 1,024,000 bytes</b>
<p role="status"></p>
<div class="visits"></div>
</div>
</div>
</div>
<small>Recorded counting replay · Highlighted roots are visible. A gold outline marks the edited tree. Counts show work at this step, including setup at step 0. Both ports agree. A zero means no reductions ran. The runtime can still check dependencies.</small>
<script>
;(()=>{
 const rows=SELECTIVE_DATA
 const panel=document.querySelector('#views')
 const [schedule,share]=panel.querySelectorAll('select')
 const step=panel.querySelector('input')
 const names=['Demanded','Group (all)','Group (visible)','Region','Region on read']
 function draw(){
   const t=+step.value, k=+share.value, sample=rows[schedule.value][k][t]
   const [edit,start,...work]=sample
   const seen=i=>(i-start+100)%100<k
   const message=t===0?'Initial demand':('Edit '+t+' · tree '+edit+(seen(edit)?' is visible':' is hidden'))
   panel.querySelector('[role=status]').textContent=message+'. Read '+k+' starting at tree '+start+'.'
   panel.querySelector('.trees').innerHTML=Array.from({length:100},(_,i)=>
     '<span class="'+(seen(i)?'lit ':'')+(i===edit?'edit':'')+'">'+i+'</span>').join('')
   panel.querySelector('.visits').innerHTML='<b>Policy</b><b>Leaves</b><b>Joins</b>'+work.map((v,i)=>
     v?'<span>'+names[i]+'</span><span>'+v[0]+'</span><span>'+v[1]+'</span>':'').join('')
 }
 panel.querySelector('button').onclick=()=>{step.value=(+step.value+1)%33;draw()}
 for(const input of [schedule,share,step]) input.oninput=draw
 draw()
})()
</script>
