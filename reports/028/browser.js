import {plotTable} from '../027/plot.js'
const data=await (await fetch('browser.json')).json()
const tests=[
 ['reverse','List reversal','Fresh walks the input list and reverses each block into a new chunked list. Adapton converts the list into a tree and demands a level tree over its reversed stream. Both construct the chunk handles at startup. Each of 64 distinct slots is removed and immediately restored. Work counts items in reversed input leaves.'],
 ['sort','mergeSort-tree · Full demand (100%)','Fresh copies the keys into an array and calls Array.stable_sort. Adapton balances input forks, edits through direct leaf handles and keeps a separator at the old key when a boundary item moves. Both receive 128 cumulative replacements in distinct slots from Report 27. Work counts items emitted by merges.'],
 ['quad','Quadtree · uniform','The input covers a 16-bit square. Fresh gathers live objects from the source tree and partitions them from scratch. Adapton guards empty join calls and fuses the final join with publication. K controls input chunks and spatial marks. Work counts input leaf slots and excludes joins.'],
 ['cluster','Quadtree · eight clusters','Eight equal squares occupy an eighth of the plane. As in the uniform run, fresh gathers and repartitions all active points. Adapton publishes a guarded, fused index. Each spatial run removes and restores 64 distinct points. Work counts slots in processed input leaves.'],
 ...[1,8].flatMap(w=>['General','Bespoke'].map(kind=>['scope-'+kind.toLowerCase()+w,'Scope · '+kind+' · '+(w===1?'one name':'eight names'),'Fresh scans the same source chunks into an array environment. Adapton runs Loop over those chunks. '+(kind==='General'?'General projects reads from a trie and batches writes.':'Bespoke exports binding cells directly.')+' Eight initial definitions precede a random mix of bindings and uses. Each of 64 sampled shadowing bindings is removed and restored. Work counts source slots scanned.']))
]
for(const [id,title,detail] of tests){
 const el=document.createElement('section');el.id=id
 document.querySelector('main').append(el)
 document.getElementById('links').insertAdjacentHTML('beforeend','<a href="#'+id+'">'+title+'</a>')
 el.innerHTML='<h2><a href="#top">↑</a>'+title+'</h2><p>'+detail+'</p>'
 plotTable(el,title,data[id].map(r=>({...r,language:'JS'})),'<a href="browser.json">Data</a>')
}
if(location.hash)document.getElementById(location.hash.slice(1))?.scrollIntoView()
