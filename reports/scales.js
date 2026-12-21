import {navigation} from './dcg-controls.js'
for(const [id,selector,key,n] of [['prototype','#world','hull',24],['ms','#msScene','sort',23],['replay','.stage > svg','reverse',24],['points','.pt-canvas > svg','quad',24]]){
 const host=document.getElementById(id)
 if(!host||host.tagName==='OUTPUT')continue
 const bar=document.createElement('div')
 bar.style.cssText='display:flex;align-items:center;gap:10px;flex-wrap:wrap;margin:14px 0;color:inherit'
 const title={sort:'mergeSort',hull:'QuickHull',reverse:'Reversal',quad:'Quadtree'}[key]
 bar.innerHTML='<strong>'+title+'</strong> <label>Input size <select aria-label="'+title+' input size">'+[1,2,4,8].map(x=>'<option value="'+x+'">'+n*x+' · '+x+'×</option>').join('')+'</select></label>'
 const controls=document.createElement('span')
 bar.append(controls)
 const area=document.createElement('div')
 host.before(bar,area)
 host.style.scrollMarginTop='80px'
 function attach(){
  const surface=host.querySelector(selector)
  if(!surface)return false
  navigation(surface,controls,id==='prototype'?(x,y)=>surface.dispatchEvent(new CustomEvent('translateCamera',{detail:[x,y]})):null)
  return true
 }
 if(!attach()){
  const obs=new MutationObserver(()=>{if(attach())obs.disconnect()})
  obs.observe(host,{childList:true,subtree:true})
 }
 const pick=bar.querySelector('select')
 let resize
 pick.onchange=()=>{
  const x=+pick.value
  resize?.disconnect();area.replaceChildren()
  host.style.display=x===1?'':'none';controls.hidden=x!==1
  if(x===1)return
  const frame=document.createElement('iframe')
  frame.title=title+' · '+x*n+' inputs'
  frame.style.cssText='width:100%;height:1000px;border:0;display:block'
  frame.onload=()=>{
   resize=new ResizeObserver(()=>frame.style.height=Math.ceil(frame.contentDocument.body.getBoundingClientRect().height+5)+'px')
   resize.observe(frame.contentDocument.body)
  }
  frame.src='../027/gallery.html?scale='+x+'&scene='+key
  area.append(frame)
 }
}
