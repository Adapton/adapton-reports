// Both renderers use Y for height and X/Z for the input plane.
export function liftControl(parent,render){
 const panel=document.createElement('div')
 panel.style.cssText='display:flex;align-items:center;gap:8px;flex-wrap:wrap;margin:8px 0'
 panel.innerHTML='<label for="spread">Lift computation</label><output>100%</output><input style="flex:1 1 100px;min-width:70px" id="spread" type="range" min="0" max="100" value="100"><button type="button">Lift</button>'
 parent.append(panel)
 const [out,input,button]=panel.querySelectorAll('output,input,button')
 let raf
 function update(value){
  input.value=value
  out.textContent=input.value+'%'
  render(+input.value/100)
 }
 input.oninput=()=>{cancelAnimationFrame(raf);update(input.value)}
 button.onclick=()=>{
  cancelAnimationFrame(raf)
  const start=performance.now()
  function tick(now){
   const t=Math.max(0,Math.min(1,(now-start)/2100))
   update(Math.round(100*t*t*(3-2*t)))
   if(t<1)raf=requestAnimationFrame(tick)
  }
  tick(start)
 }
 return panel
}
