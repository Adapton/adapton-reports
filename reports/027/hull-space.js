// Reconstruct each checkpoint independently. A reused solve name may choose a
// different pivot, so the union of all recorded edges is not a recursion tree.
export function hullSpace(d,plane,state){
 const links=d.links[state],order=d.orders[state],pos=new Map(),pivots=new Map(),children=new Map()
 function place(k,ids,y){
  const avg=j=>ids.reduce((s,i)=>s+plane[i][j],0)/ids.length
  pos.set(k,[avg(0),y,avg(2)])
 }
 for(const id of d.checkpoints[state]){
  const [a,b,t]=d.edges[id]
  if(!a.startsWith('solve'))continue
  if(t==='force'&&b.startsWith('solve-')){
   if(!children.has(a))children.set(a,[])
   children.get(a).push(b)
  }
  if(a!=='solve'&&t==='put'&&b.startsWith('cons-'))pivots.set(a,+b.slice(5))
 }
 const dy=305/(Math.ceil(Math.log2(d.points.length))+2)
 function solve(k,depth){
  const ids=k==='solve'?[0,d.points.length-1]:pivots.has(k)?[pivots.get(k)]:k.split('-').slice(1).map(Number)
  place(k,ids,32+depth*dy)
  for(const c of children.get(k)||[])solve(c,depth+1)
 }
 solve('solve',0)
 const chunks=new Map()
 let chunk
 order.forEach((id,j)=>{
  const close=j===order.length-1,key=close?'0-close':String(id),name=close?'close':key
  place('cons-'+name,[id],close?413:371)
  place('tail-'+name,[id],close?431:389)
  if(d.nodes[key+'-oelement']!==undefined){
   chunk=[];chunks.set(key+'-oelement',chunk)
   place(j?key+'-more':'head',[id],close?452:420)
  }
  chunk.push(id)
 })
 place('end',[0],495)
 const cache=new Map()
 function tree(k){
  if(cache.has(k))return cache.get(k)
  let ids
  if(chunks.has(k)){
   ids=chunks.get(k);place(k,ids,475)
  }else if(k.startsWith('input-')){
   ids=links[k][0].split(',').map(Number)
   place(k,ids,-90);place(k.slice(6)+'-omit',ids,-46)
  }else{
   ids=links[k].flatMap(tree)
   const output=k.endsWith('-obinary'),ys=links[k].map(c=>pos.get(c)[1])
   place(k,ids,output?Math.max(...ys)+21:Math.min(...ys)-22)
   if(output)links[k].forEach((c,i)=>place(k.replace('obinary','orec'+(i+1)),cache.get(c),ys[i]+10))
  }
  cache.set(k,ids);return ids
 }
 for(const k of Object.keys(links))if(/^(input-|gap-)|-obinary$/.test(k))tree(k)
 place('demand',order,Math.max(...Array.from(pos.values(),p=>p[1]))+35)
 return {pos,pivots}
}
