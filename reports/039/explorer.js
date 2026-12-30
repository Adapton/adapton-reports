;(() => {
  const report = Number('PAGE_NUMBER')
  const panel = document.querySelector('.grove')
  const [play, step, reset] = panel.querySelectorAll('button')
  const [stage, yaw] = panel.querySelectorAll('input')
  const svg = panel.querySelector('svg')
  const messages = {
    39: ['The two halves sum to 10 and 26. Their parent holds 36.',
         'Exchange the middle two branches. Their sums, 7 and 11, travel with them.',
         'The left parent now combines 3 and 11. Its answer changes to 14.',
         'The right parent combines 7 and 15. Its answer changes to 22.',
         'The total is still 36. Both paths needed attention even though the final sum stayed equal.'],
    40: ['One worker has built the full reduction tree.',
         'Change the second input from 2 to 9. Its sibling stays at 1.',
         'The first join reads the unchanged sibling and produces 10.',
         'Reuse 7 from the adjacent branch. The left half becomes 17.',
         'Reuse the right half’s 26. The answer is 43 after one changed input and three joins.'],
    41: ['The whole view reads 36. The left view reads the existing subtotal of 10.',
         'Change the last input from 8 to 3. Only the right side depends on it.',
         'The last pair now sums to 10. The left view keeps its cached 10.',
         'The right half becomes 21. Both views share the same graph.',
         'The whole view reads 31. Reading the left view again requires no new sums. Dependency checks can still cost time.'],
    42: ['Each input represents a block. Buffer four writes before asking for the answer.',
         'Write 9, then 6, then 4 into block B. Write 1 into G. The graph still sees the old values.',
         'Publish B and G once each. Four writes have produced two snapshots.',
         'Repair the two affected pairs. The two middle pairs retain their sums.',
         'The halves now hold 12 and 20. Their shared parent runs once and returns 32.']
  }
  function draw() {
    const t = +stage.value, a = +yaw.value * Math.PI / 180
    const turn = report === 39, views = report === 41, batch = report === 42
    const parent = Array.from({length:16}, (_,i)=>i>>1)
    if (turn && t) { parent[5]=3; parent[6]=2 }
    const values = [0,36,10,26,3,7,11,15,1,2,3,4,5,6,7,8]
    const sequence = turn ? [[],[5,6],[2],[3],[1]]
        : views ? [[],[15],[7],[3],[1]]
        : batch ? [[],[],[9,14],[4,7],[2,3,1]]
        : [[],[9],[4],[2],[1]]
    const marked = new Set(sequence.slice(1,t+1).flat())
    if (marked.has(9)) values[9]=batch?4:9
    if (marked.has(14)) values[14]=1
    if (marked.has(15)) values[15]=3
    for(let i=7;i>0;i--) if(marked.has(i))
      values[i]=values.reduce((sum,v,j)=>sum+(parent[j]===i?v:0),0)
    // Orthographic view of a stepped canopy. Rotate around its vertical axis.
    function project(x,depth,z) {
      return [380+x*Math.cos(a)+z*Math.sin(a),73+depth*91+0.22*(z*Math.cos(a)-x*Math.sin(a))]
    }
    const points=values.map((_,i)=>{
      if(!i) return null
      const d=Math.floor(Math.log2(i)), n=2**d
      return project(((i-n+.5)/n-.5)*720,d,(d-1.5)*20)
    })
    let markup=''
    function text(x,y,s,color='#ddfff4',size=23) {
      markup+='<text x="'+x+'" y="'+y+'" fill="'+color+'" text-anchor="middle" font-family="system-ui" font-size="'+size+'">'+s+'</text>'
    }
    for(let d=0;d<4;d++) {
      const w=340-70*(3-d), z=(d-1.5)*20
      const corners=[[-w,-50],[w,-50],[w,50],[-w,50]].map(([x,r])=>project(x,d,z+r))
      markup+='<polygon points="'+corners.join(' ')+'" fill="#44caae" fill-opacity=".055" stroke="#214653"/>'
    }
    for(let i=2;i<=15;i++){
      const hot=marked.has(i)
      markup+='<path d="M'+points[i]+' L'+points[parent[i]]+'" stroke="'+(hot?'#ff84ae':'#569b95')+'" stroke-width="'+(hot?5:2)+'"/>'
    }
    // Show the flow toward the next join without obscuring cached values.
    if (!matchMedia('(prefers-reduced-motion: reduce)').matches) {
      for (const i of sequence[t]) if (i>1) {
        markup+='<circle r="6" visibility="hidden" fill="#ffe192"><set attributeName="visibility" to="visible" dur="1.15s"/><animateMotion dur="1.15s" repeatCount="1" path="M'+points[i]+' L'+points[parent[i]]+'"/></circle>'
      }
    }
    for(let i=1;i<=15;i++){
      const [x,y]=points[i], active=sequence[t].includes(i)
      const color=active?'#ffda80':marked.has(i)?'#ff91b3':'#77dbc5'
      if(active) markup+='<circle cx="'+x+'" cy="'+y+'" r="30" stroke="#ffda80" stroke-width="2" fill="#ffda8020"/>'
      markup+='<circle cx="'+x+'" cy="'+y+'" r="23" stroke="'+color+'" stroke-width="3" fill="#092638"/>'
      text(x,y+8,values[i],color,24)
      if(batch && i>=8) text(x,y+49,String.fromCharCode(57+i),'#a6cdc9',19)
    }
    text(380,28,batch&&t===1?'B ← 9, 6, 4     G ← 1':views?'Whole view':'Stage '+t+' / 4','#ffdb87',21)
    if(views) text(points[2][0],points[2][1]-36,'Left view','#ffdb87',21)
    svg.innerHTML=markup
    panel.querySelector('[role=status]').textContent=messages[report][t]
  }
  let timer
  function stop(){clearInterval(timer);timer=null;play.textContent='Play'}
  function advance(){
    stage.value=(+stage.value+1)%5
    draw()
    if(+stage.value===4) stop()
  }
  play.onclick=()=>{
    if(timer) return stop()
    if(+stage.value===4) stage.value=0
    draw()
    play.textContent='Pause'
    timer=setInterval(advance,1800)
  }
  step.onclick=()=>{stop();advance()}
  reset.onclick=()=>{stop();stage.value=0;yaw.value=12;draw()}
  stage.oninput=()=>{stop();draw()}
  yaw.oninput=draw
  draw()
})()
