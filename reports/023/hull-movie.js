import {settled,comparisons} from './settled.js';
// Follow both edits in one pass. A detached thunk may be forced again later.
export async function hullMovie(history,graphs){
 const base=graphs[185],edges=new Map(history.edges.map(x=>[x.edgeId,x.edge]));
 const live=new Set(base.actions.map(x=>x[3])),dirty=new Set(),repair=new Set();
 const versions=new Map(Object.entries(base.sites).map(([k,v])=>[k,v[1]]));
 let signals=0,checks=0,aligned=0,point=true,link=true,chunk=true;
 const scenes=[];
 function snapshot(e={}){
  const rows=new Map();
  for(const id of live){
   const r=edges.get(id),a=r.source[0];
   if(!rows.has(a))rows.set(a,[]);
   rows.get(a).push([a,r.target[0],r.action.type,id]);
  }
  const reached=new Set(),actions=[];
  function visit(a){
   if(reached.has(a))return;
   reached.add(a);
   for(const row of rows.get(a)||[]){actions.push(row);visit(row[1])}
  }
  visit('demand');
  const edge=edges.get(e.edgeId),a=edge?.source[0],b=edge?.target[0],k=e.nodeId?.[0];
  const focus=[k,a,b].filter(Boolean);
  const detail=edge?'#'+e.edgeId+' '+a+' → '+b+' · '+edge.action.type:k;
  const caption=e.type?'t'+e.metaTime+' · '+e.type+' · '+detail+(e.outcome?' · '+e.outcome:''):'t'+base.time+' · Initial demand complete';
  scenes.push({actions,reached,dirty:new Set(dirty),repair:new Set(repair),versions:new Map(versions),signals,checks,aligned,point,link,chunk,focus,caption,e});
 }
 snapshot();
 for(const [i,e]of history.events.slice(base.event).entries()){
  if(i===graphs[292].event-base.event)signals=checks=aligned=0;
  const id=e.edgeId,t=e.type,k=e.nodeId?.[0],edge=edges.get(id);
  if(t==='addNode'){
   versions.set(k,e.nodeId[2]);
   for(const x of live)if(edges.get(x).source[0]===k)live.delete(x);
   const restored=i>=graphs[292].event-base.event;
   if(k==='3-omit')point=restored;
   if(k==='tail-20')link=restored;
   if(k==='17-oelement')chunk=restored;
  }
  if((t==='addEdge'||t==='forceBegin')&&edge.source[0]!=='Here')live.add(id);
  if(t==='removeEdge')live.delete(id);
  if(t==='edgeSignaled'){signals++;dirty.add(id)}
  if(t==='edgeAligned'||t==='updateEdge')dirty.delete(id);
  if(t==='repairBegin'){checks++;repair.add(k)}
  if(t==='repairEnd'){repair.delete(k);if(e.outcome==='aligned')aligned++}
  snapshot(e)
 }
 for(const f of Object.values(graphs)){
  const s=scenes[f.event-base.event];
  const ids=v=>v.actions.map(a=>a[3]).sort().join();
  if(ids(f)!==ids(s)||s.repair.size||Object.entries(f.sites).some(([k,v])=>s.versions.get(k)!==v[1]))
   throw Error('Recursive replay diverged at '+f.event)
 }
 const changes=await comparisons('expanded');
 const checkpointVersions=g=>new Map(Object.entries(g.sites).map(([k,v])=>[k,v[1]]));
 for(const [before,after]of [[graphs[292],graphs[399]],[base,graphs[292]]]){
  const i=after.event-base.event;
  scenes.splice(i+1,0,settled(history,before.event,after.event,scenes[i],checkpointVersions(before),checkpointVersions(after),changes[before===base?0:1]));
 }
 return scenes
}
