// A small trace of min(min(Ada, Bo), min(Cy, Di)). Times in seconds.
(() => {
  const el = id => document.getElementById(id)
  const names = ['Fastest', 'Heat A', 'Heat B', 'Ada', 'Bo', 'Cy', 'Di']
  const x = [240,120,360,60,180,300,420]
  const y = [40,148,148,257,257,257,257]
  let step = 0, timer
  function draw() {
    const edit = Number(el('edit').value)
    const changed = edit < 12
    const times = [step >= 4 ? edit : 14,12,10,15]
    const a = step < 7 ? 12 : Math.min(times[0],times[1])
    const values = [step < 8 ? 10 : Math.min(a,10),a,10,...times]
    const frames = [
      ['Before demand','The cells hold finish times. The calculations have no saved answers yet. Ask for the fastest time.'],
      ['Build · Force the root','Fastest asks Heat A for its answer. The downward arrow records who asked whom.'],
      ['Build · Read the cells','Heat A reads Ada and Bo. It saves 12 seconds and records both reads. Fastest remembers the 12 it received.'],
      ['Build · Cache the answer','Heat B returns 10. Fastest compares 12 with 10 and saves 10. Now correct Ada’s time.'],
      ['Signal · Edit the cell','Ada’s time changes. Her cell finds its reader, Heat A, and marks the read. Heat A still holds its old answer.'],
      ['Signal · Reach the root','Fastest asked Heat A for a result, so that edge receives the signal too. No comparison has run. Heat B stays clean.'],
      ['Repair · Check the trace','Ask for Fastest again. It checks the marked call to Heat A first. Heat A compares its saved read of 14 with the new time.'],
      ['Repair · Rerun Heat A','The read changed. Heat A replaces its old reads and computes '+a+'. Fastest compares this result with the 12 it saw before.'],
      ['Repair · '+(changed?'Rerun the root':'Reuse the root'),changed?
        'Heat A’s answer changed. Fastest runs again, reuses Heat B’s 10 and returns 8. Try the smaller correction to see repair stop earlier.':
        'Heat A still returns 12. The other call is clean, so Fastest keeps 10 without running its comparison again.']
    ]
    const visible = [0,1,3,6][Math.min(step,3)]
    // Caller and dependency indices, in evaluation order.
    const arcs = [[0,1],[1,3],[1,4],[0,2],[2,5],[2,6]]
    el('edges').innerHTML = arcs.slice(0,visible).map(([p,c])=>{
      const dirty = (c===3 && step>=4 && step<7) || (c===1 && step>=5 && step<8)
      const up = dirty && step<6
      const u = up ? c : p, v = up ? p : c, sign=up?-1:1
      return '<path class="'+(dirty?'marked':'')+'" d="M'+x[u]+' '+(y[u]+sign*29)+' L'+x[v]+' '+(y[v]-sign*32)+'"/>'
    }).join('')
    el('nodes').innerHTML = names.map((name,i)=>{
      const empty = step < [3,2,3,0,0,0,0][i]
      const pending = i===1 && step>=4 && step<7 || i===0 && step>=5 && step<8
      const redone = i===1 && step>=7 || i===0 && step===8 && changed
      const cls = pending || i===3 && step>=4 ? 'warn' : redone?'done':i>=3?'cell':''
      const w = i>=3?100:138
      return '<g transform="translate('+x[i]+' '+y[i]+')" class="'+cls+'"><rect x="'+(-w/2)+'" y="-28" width="'+w+'" height="56" rx="'+(i>=3?5:26)+'"/><text y="-6">'+name+'</text><text y="17">'+(empty?'—':(pending?'old ':'')+values[i]+' s')+'</text></g>'
    }).join('')
    const [phase,description]=frames[step]
    el('phase').textContent=phase
    el('event').textContent=description
    el('traceDesc').textContent=description
    el('back').disabled=step===0
    el('forward').textContent=['Build the graph','Read times','Finish build','Edit Ada','Signal caller','Ask again','Repair Heat A','Check root','Replay'][step]+' →'
    if(step===8) pause()
  }
  function pause(){clearInterval(timer);timer=null;el('play').textContent='Play'}
  function move(n){pause();step=n;draw()}
  el('back').onclick=()=>move(Math.max(0,step-1))
  el('forward').onclick=()=>move((step+1)%9)
  el('start').onclick=()=>move(0)
  el('edit').onchange=()=>move(3)
  el('play').onclick=()=>{
    if(timer) return pause()
    if(step===8) step=0
    step++;draw()
    if(step<8){
      el('play').textContent='Pause'
      timer=setInterval(()=>{step++;draw()},5200)
    }
  }
  draw()
  el('walk').hidden=false
  el('hint').hidden=false
})()
