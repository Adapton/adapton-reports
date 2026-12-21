// Capture the drag before the existing orbit handler. Keep pointer-up hit testing.
export function navigation(surface,bar,redraw){
 const svg=surface instanceof SVGSVGElement, base=svg&&surface.getAttribute('viewBox')?.split(/ +/).map(Number)
 const group=document.createElement('span')
 group.style.cssText='display:inline-flex;gap:4px;align-items:center'
 group.innerHTML='<button type="button" aria-pressed="true" title="Drag to rotate">Orbit</button><button type="button" aria-pressed="false" title="Drag to pan. Shift-drag or middle-drag works in either mode.">Pan</button><button type="button" title="Reset translation">Center</button>'
 bar.append(group)
 const [orbit,pan,center]=group.children
 let active=false,drag,x=0,y=0
 function select(on){
  active=on
  orbit.setAttribute('aria-pressed',!on);pan.setAttribute('aria-pressed',on)
  surface.style.cursor=on?'move':'grab'
 }
 orbit.onclick=()=>select(false);pan.onclick=()=>select(true)
 const move=(dx,dy)=>{
  x=dx;y=dy
  if(redraw)redraw(x,y)
  else if(base||x||y){
   const [a,b,w,h]=base||[0,0,surface.clientWidth,surface.clientHeight]
   const m=surface.getScreenCTM()
   if(m&&w&&h)surface.setAttribute('viewBox',[a-x/m.a,b-y/m.d,w,h].join(' '))
  }else surface.removeAttribute('viewBox')
 }
 center.onclick=()=>move(0,0)
 surface.addEventListener('pointerdown',e=>{
  if(e.button===1)e.preventDefault()
  if(active||e.shiftKey||e.button===1)drag=[e.pointerId,e.clientX,e.clientY,x,y]
 },true)
 surface.addEventListener('pointermove',e=>{
  if(drag?.[0]!==e.pointerId)return
  e.stopImmediatePropagation()
  const dx=e.clientX-drag[1],dy=e.clientY-drag[2]
  if(Math.hypot(dx,dy)>4)move(drag[3]+dx,drag[4]+dy)
 },true)
 for(const t of ['pointercancel','pointerup','lostpointercapture'])surface.addEventListener(t,()=>drag=null,true)
 if(svg&&!base&&!redraw)new ResizeObserver(()=>{if(surface.clientWidth&&surface.clientHeight)move(x,y)}).observe(surface)
 return (a=0,b=0)=>{x=a;y=b}
}

export function scopeControls(host,onSize,onPair){
 host.insertAdjacentHTML('beforeend','<label>Program <select id="lines">'+[9,18,36,72].map(n=>'<option value="'+n+'">'+n+' lines · '+n/9+'×</option>').join('')+'</select></label> <label>Pair <select id="pair"></select></label> <button id="cycle" type="button">Play all pairs</button>')
 const lines=host.querySelector('#lines'),pair=host.querySelector('#pair')
 lines.onchange=()=>onSize(+lines.value)
 pair.onchange=()=>onPair(+pair.value)
 return (n,edits,i)=>{
  lines.value=n
  pair.replaceChildren(...edits.map((line,j)=>new Option((j+1)+' / '+edits.length+' · L'+line+' · '+({3:'rebind',6:'fix error',8:'expose error'})[line%9],j)))
  pair.value=i
 }
}
