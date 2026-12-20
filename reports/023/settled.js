// Presentation-only frame, derived after the outer force returns.
export async function comparisons(name){
 const response=await fetch(name+'-values.txt');
 if(!response.ok)throw Error('Missing value comparisons');
 return (await response.text()).trimEnd().split('\n').map(row=>new Set(row.split(' ')))
}
export function settled(history,start,end,final,before,after,changed){
 const stack=[],checks=new Set(),visited=new Set(),dirty=new Set(),clean=new Set();
 const edges=new Map(history.edges.map(x=>[x.edgeId,x.edge]));
 const old=new Set(history.events.slice(0,start).map(e=>e.edgeId));
 for(const e of history.events.slice(start,end)){
  const id=e.edgeId,r=edges.get(id),k=e.nodeId?.[0];
  if(k)visited.add(k);
  if(r){
   visited.add(r.source[0]);
   if(e.type!=='removeEdge')visited.add(r.target[0])
  }
  if(e.type==='forceBegin')stack.push(id);
  if(e.type==='forceEnd'&&stack.pop()!==id)throw Error('Mismatched force');
  if(e.type==='repairBegin')checks.add(k);
  if(e.type==='repairEnd'&&!checks.delete(k))throw Error('Unmatched repair');
  if(e.type==='edgeSignaled')dirty.add(id);
  if((e.type==='edgeAligned'||e.type==='updateEdge')&&dirty.delete(id))clean.add(id);
 }
 if(stack.length||checks.size||final.repair.size)throw Error('Unfinished edit');
 const diff=new Map(),reach=new Map(),edgeDiff=new Map();
 for(const k of new Set([...before.keys(),...after.keys()])){
  if(!before.has(k))reach.set(k,'reattached');
  else if(!after.has(k))reach.set(k,'detached');
  if(visited.has(k)||changed.has(k))diff.set(k,changed.has(k)?'changed':'same')
 }
 for(const a of final.actions)for(const id of a.ids||[a[3]]){
  if(!old.has(id))edgeDiff.set(id,'new');
  else if(clean.has(id))edgeDiff.set(id,'cleaned')
 }
 const count=(map,v)=>[...map.values()].filter(x=>x===v).length;
 const summary=(after.size-[...after.keys()].filter(k=>diff.has(k)).length)+' untouched · '+
  [...after.keys()].filter(k=>diff.get(k)==='same').length+' same · '+
  [...after.keys()].filter(k=>diff.get(k)==='changed').length+' changed · '+
  count(edgeDiff,'cleaned')+' cleaned edges · '+count(edgeDiff,'new')+' new edges';
 return {...final,diff,reach,edgeDiff,summary,focus:[],event:null,e:{},caption:'Stack empty · no active repairs'}
}
