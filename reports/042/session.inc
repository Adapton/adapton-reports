<h2 id="sessions">When does buffering repay startup?</h2>
<p><strong>With repeated writes to one block, a longer session paid for buffering in both ports.</strong> When every write touched a different block, the two policies finished close together. Keeping coalescing optional lets the editor choose based on locality and session length.</p>
<p>The editor issues 256 writes per batch. Region publishes every write. The API first validates the batch, then publishes one snapshot per touched block. Both stabilize once. Hand buffers the same writes using the existing editor input. Fresh scans the entire updated input.</p>
<p>Choose a session length and compare all three widths. The highlighted API time is the lowest median at that checkpoint. The last two columns show the first batch where the API takes a strict lead that lasts through batch 1,024, even if you select a shorter session. A dash means no sustained lead.</p>
TOTAL_METRIC
<div id="sessions-panel">
<div class="options">
<label>Port <select><option value="rs">Rust</option><option value="ml">OCaml</option></select></label>
<label>Blocks touched <select><option>1</option><option>16</option><option>128</option><option>256</option></select></label>
<label>Batches <select><option>0</option><option>1</option><option>2</option><option>4</option><option>8</option><option selected>16</option><option>32</option><option>64</option><option>128</option><option>256</option><option>512</option><option>1024</option></select></label>
</div>
<p role="status"></p>
<div class="session-rows"></div>
</div>
<script>
;(()=>{
 const data=SESSION_DATA
 const host=document.getElementById('sessions-panel')
 const [port,blocks,batches]=host.querySelectorAll('select')
 function show(){
   const items=Object.entries(data[port.value][blocks.value])
   const t=batches.value
   const best=Math.min(...items.map(([,r])=>r.samples[t][0]))
   const widths=items.filter(([,r])=>r.samples[t][0]===best).map(([w])=>w)
   const ms=n=>(n/1e6).toFixed(3)
   host.querySelector('[role=status]').textContent='Lowest API total after '+t+' batches including setup · '+widths.join(', ')+' bytes · '+ms(best)+' ms'
   const headings=['Width','API ms','Region ms','Hand ms','Gain · wins','Lead over Fresh','Lead over Region']
   host.querySelector('.session-rows').innerHTML='<table><thead><tr>'+headings.map(h=>'<th>'+h+'</th>').join('')+'</tr></thead><tbody>'+
    items.map(([w,row])=>{
      const [api,region,hand,gain,wins]=row.samples[t]
      const cells=[w+' B',ms(api),ms(region),ms(hand),gain.toFixed(3)+'× · '+wins+'/5',row.fresh,row.region]
      return '<tr>'+cells.map((cell,i)=>'<td data-label="'+headings[i]+'" class="'+(api===best&&i===1?'best':'')+'">'+cell+'</td>').join('')+'</tr>'
    }).join('')+'</tbody></table>'
 }
 for(const el of [port,blocks,batches]) el.onchange=show
 show()
})()
</script>
<small>Recorded prefixes of five matched histories. Gain is the median of five time ratios. The time columns are separate medians. Dividing those columns can give a different result. Wins count strict API leads over Region at the selected prefix.</small>
<p><strong>Two ways to choose a width.</strong> With all writes in one block, 4,096 bytes minimized total API time through batch 16 in both ports. By batch 1,024 the best tested width fell to 256 bytes in Rust and 1,024 in OCaml. For the earliest sustained lead over Fresh, 4,096 reached batch 1 in both ports and Rust also tied at 1,024. Compare the other layouts in the explorer.</p>
<p><strong>Two ways to measure a lead.</strong> At width 1,024 with one touched block, the API’s median cumulative time stayed below Region’s from batch 15 in Rust and 122 in OCaml. Compare each history with its own control instead and require at least three wins at every remaining prefix. The sustained majority starts at 37 and 130 respectively. At batch 1,024 all five histories favored the API in each port. With 256 touched blocks the median paired gain at that width was 0.991× in Rust and 1.002× in OCaml.</p>
<p><strong>A bigger ratio can hide a slower editor.</strong> In OCaml with one touched block, 4,096-byte blocks gave a 16.86× median gain at batch 1,024. The median API total was 19.875 ms. At width 1,024 the gain was only 1.98×, yet the API finished in 11.145 ms. Publishing every write at the wider setting was particularly expensive. These timings do not isolate the runtime cause.</p>
<p><strong>What does the private copy cost?</strong> Add a timed copy of the entire input to the hand-buffered loop without changing any later steps. At width 1,024 the copy increased startup in 18 of 20 pairs per port. The median paired increase was 0.358 ms in Rust and 0.381 ms in OCaml. This control includes allocation effects. It cannot explain the entire gap between two different editors. The API still owns its input and validates each batch. A useful next experiment would compare safe ownership transfer in Rust with an OCaml editor that privately copies blocks only on first write.</p>
<p><b>Protocol.</b> We keep 1,048,576 list bytes, one whole-result demand per batch and the same ordered assignments across widths. Pick one position in each of 1, 16, 128 or 256 different 4 KiB buckets. Cycle through the positions, changing values relative to batch start. This keeps the touched count fixed for every width. The sweep isolates repeated writes to selected addresses. It does not cover arbitrary runs of adjacent bytes.</p>
<p>Apply 512 forward batches and undo them in reverse. The checkpoints are nested prefixes of these new histories. Setup includes the first demand. Every subsequent time includes the writes, publications, stabilization and result. Each process must agree with the positional fingerprint oracle at every prefix. The oracle checks the forward endpoint by a full scan. Both ports used the performance profile on AC and CPU 2. Load varied. Read close results alongside the paired ranges and win counts.</p>
SESSION_FIGURES
<p><a href="SESSION_rs/session.md">Rust tables and ranges</a> · <a href="SESSION_ml/session.md">OCaml tables and ranges</a> · <a href="SESSION_rs/session.py">Generator and oracle</a> · <a href="SESSION_rs/session.csv.gz">Rust samples</a> · <a href="SESSION_ml/session.csv.gz">OCaml samples</a>.</p>
