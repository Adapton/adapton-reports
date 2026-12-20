import {settled,comparisons} from './settled.js';
// Fold events in array order. At equal meta-time the intermediate frames differ.
export async function movie(history,frames){
 const start=history.events.findIndex(e=>e.type==='addNode'&&e.nodeId[0]==='head'&&e.metaTime>frames[0].sites.get('demand').time);
 const events=history.events.slice(start);
 const edges=new Map(history.edges.map(({edgeId,edge})=>[edgeId,edge]));
 const current=new Set(frames[0].actions.flatMap(a=>a.ids));
 const state=new Map(frames[0].sites),dirty=new Set(),repair=new Set();
 const pair=new Map();
 for(const f of frames)for(const a of f.actions)if(a.ids.length===2)pair.set(...a.ids);
 const resultAt=new Map(history.nodes.filter(x=>x.node.result).map(x=>[x.node.result[0],x.nodeId[0]]));
 const scenes=[frames[0]];
 let signals=0,checks=0,aligned=0;
 for(const e of events){
  const id=e.edgeId,edge=edges.get(id),a=edge?.source[0],b=edge?.target[0],k=e.nodeId?.[0],v=state.get(k);
  const t=e.type;
  if(t==='addNode'&&v){
   // Superseded versions can still receive signals. Only the current
   // version owns the outgoing trace drawn at this logical site.
   for(const x of current)if(edges.get(x).source[0]===k)current.delete(x);
   state.set(k,v.thunk?{...v,time:null,items:'',kids:[],version:e.nodeId[2]}:frames[1].sites.get(k));
  }
  if((t==='addEdge'||t==='forceBegin')&&state.has(a))current.add(id);
  if(t==='removeEdge')current.delete(id);
  if(t==='edgeSignaled'){dirty.add(id);signals++}
  if(t==='edgeAligned'||t==='updateEdge')dirty.delete(id);
  if(t==='repairBegin'){repair.add(k);checks++}
  if(t==='repairEnd'){repair.delete(k);if(e.outcome==='aligned')aligned++}
  if(t==='forceEnd'&&resultAt.get(String(e.metaTime))===b)state.set(b,frames[1].sites.get(b));
  const actions=[],skip=new Set();
  for(const x of current){
   if(skip.has(x))continue;
   const r=edges.get(x),next=pair.get(x),signal=dirty.has(x);
   const both=current.has(next)&&signal===dirty.has(next);
   if(both)skip.add(next);
   actions.push({a:r.source[0],b:r.target[0],ids:both?[x,next]:[x],t:both?'putForce':r.action.type,signal})
  }
  const detail=edge?'#'+id+' '+a+' → '+b+' · '+edge.action.type:k;
  const caption=t+' · '+detail+(e.outcome?' · '+e.outcome:'')+
   (t==='edgeSignaled'&&a!=='Here'&&!current.has(id)?' · earlier version':'');
  scenes.push({sites:new Map(state),actions,repair:new Set(repair),signals,checks,aligned,caption,event:e,focus:[k,a,b].filter(Boolean)})
 }
 const final=scenes.at(-1);
 const ids=f=>f.actions.flatMap(e=>e.ids).sort().join();
 if(ids(final)!==ids(frames[1])||final.repair.size||final.actions.some(x=>x.signal)||
    [...final.sites].some(([k,v])=>v.time!==frames[1].sites.get(k).time||v.version!==frames[1].sites.get(k).version))throw Error('Replay diverged from final demand');
 final.answer=frames[1].answer;
 const versions=f=>new Map([...f.sites].map(([k,v])=>[k,v.version]));
 scenes.push(settled(history,start,history.events.length,final,versions(frames[0]),versions(frames[1]),(await comparisons('merge'))[0]));
 return scenes
}
