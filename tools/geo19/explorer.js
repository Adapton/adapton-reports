const $=id=>document.getElementById(id),data=TRIAL_DATA
const names={scan:'Scan',rebuild:'Rebuild',direct:'Explicit maintenance',derived:'Adapton · edits',reuse:'Adapton · edits + query',trace:'Adapton · build trace'}
const sharedStart=m=>m==='direct'||m==='rebuild'
const colors={scan:'#cf5269',rebuild:'#bf851c',direct:'#088876',derived:'#4485db',reuse:'#b15dc1',trace:'#dd6532'}
const edits={insert:'Insert at front',remove:'Remove at front',replace:'Random replacement',hot:'Move onto probe and away',swap:'Swap first and last'}
const sizes={10000:'10,000 · Small',50000:'50,000 · Medium-small',100000:'100,000 · Medium',1000000:'1,000,000 · Large'}
const fmt=t=>t.toLocaleString('en-US',{maximumFractionDigits:3})
function options(id,items,initial){
 for(const [key,value] of Object.entries(items))$(id).add(new Option(value,key,false,key===initial))
}
options('n',sizes,'1000000')
options('edit',edits,'insert')
options('baseline',names,'rebuild')
const key=()=>[$('n').value,$('edit').value,$('k').value].join('-')
let pair=null
function load(s,methods){
 const [n,e,k]=s.split('-')
 $('n').value=n;$('edit').value=e;$('k').value=k
 pair=methods
 if(pair)$('baseline').value=pair[0]
 draw();$('explorer').scrollIntoView()
}
const phase=()=>Number($('after').checked)
function work(){
 const i=+$('step').value, history=data[key()].reuse[5]
 const [blocks,old,now,writes,gets,repairs,reads,reused]=history[i]
 const build=data[key()].trace[5], [steps,inserts,merges]=build[i]
 const count=build[0][0], kept=count-steps
 $('traceBar').style.setProperty('--kept',100*kept/count+'%')
 $('traceInfo').textContent=fmt(kept)+' chunks reused · '+fmt(steps)+' of '+fmt(count)+' rebuilt · '+fmt(merges)+' internal merges · '+fmt(inserts)+' rectangle insertions'
 const total=history.reduce((n,r)=>n+r[7],0)
 $('reuseInfo').textContent='Adapton · edits + query reused '+total+' of 32 answers. At edit '+i+(reused?' it reused the answer without reading any buckets.':' it reran the search and read '+reads+' bucket cells.')
 $('strip').innerHTML=history.slice(1).map((r,j)=>'<button class="'+(r[7]?'saved':'ran')+'" aria-pressed="'+(i===j+1)+'" title="Edit '+(j+1)+' · '+(r[7]?'reused':'searched')+'" aria-label="Edit '+(j+1)+' · '+(r[7]?'reused':'searched')+'">'+(j+1)+'</button>').join('')
 $('strip').querySelectorAll('button').forEach((b,j)=>b.onclick=()=>{$('step').value=j+1;work();$('strip').children[j].focus({preventScroll:true})})
 $('at').textContent='Edit '+i
 $('counts').innerHTML=[[gets,'Cell reads'],[repairs,'Thunks reevaluated'],[blocks,'Blocks compared'],[old+' → '+now,'Old → new entries'],[writes,'Spatial changes']].map(([v,s])=>'<div><b>'+v+'</b>'+s+'</div>').join('')
}
function draw(){
 const group=data[key()],methods=pair||Object.keys(names)
 $('all').disabled=!pair
 $('caption').textContent=sizes[$('n').value]+' · '+edits[$('edit').value]+' · nearest '+$('k').value+(phase()?' · excluding setup':' · including setup')
 const log=$('log').checked
 const scale=t=>log?Math.log1p(t):t
 const top=scale(Math.max(...methods.map(m=>group[m][phase()][32]))*1.08)
 const X=i=>68+21*i,Y=t=>285-242*scale(t)/top
 let svg='<text x="12" y="20">Cumulative CPU time (ms)</text>'
 for(let i=0;i<=4;i++){
  const a=top*i/4,t=log?Math.expm1(a):a,y=Y(t)
  svg+='<path d="M68 '+y+'H740" stroke="var(--line)"/><text x="60" y="'+(y+5)+'" text-anchor="end">'+(+t.toPrecision(3))+'</text>'
 }
 for(let i=0;i<=32;i+=4)svg+='<text x="'+X(i)+'" y="310" text-anchor="middle">'+i+'</text>'
 svg+='<text x="404" y="340" text-anchor="middle">Edits so far</text>'
 for(const m of methods){
  const points=group[m][phase()].map((v,i)=>X(i)+','+Y(v)).join(' ')
  svg+='<polyline fill="none" stroke="'+colors[m]+'" stroke-width="2.6" points="'+points+'"/>'
 }
 for(const m of methods)group[m][phase()].forEach((v,i)=>{
  svg+='<g data-m="'+m+'" data-i="'+i+'" role="button" tabindex="0" aria-label="'+names[m]+', '+i+' edits, '+fmt(v)+' milliseconds"><circle cx="'+X(i)+'" cy="'+Y(v)+'" r="9" fill="transparent"/><circle cx="'+X(i)+'" cy="'+Y(v)+'" r="'+(i===0||i===32?5:3)+'" fill="'+colors[m]+'" stroke="var(--paper)"/></g>'
 })
 $('chart').innerHTML=svg
 $('legend').innerHTML=methods.map(m=>'<span style="--c:'+colors[m]+'"><button data-m="'+m+'" data-i="0">'+names[m]+'</button> <button data-m="'+m+'" data-i="32">'+fmt(group[m][phase()][32])+' ms</button></span>').join('')
 function detail(m,i){
   const t=group[m][phase()][i]
   $('detail').innerHTML='<b>'+names[m]+' · '+(i?'after '+i+' edits':phase()?'setup excluded':sharedStart(m)?'shared build and first query':'setup and first query')+' · '+fmt(t)+' ms</b>'+methods.filter(b=>b!==m).map(b=>{
    const v=group[b][phase()][i]
    return '<div>'+(t===v?'Tie with ':fmt(Math.max(v,t)/Math.min(v,t))+'× '+(t<v?'speedup':'slowdown')+' vs ')+names[b]+'</div>'
   }).join('')
 }
 document.querySelectorAll('[data-m]').forEach(el=>el.onfocus=el.onclick=el.onpointerenter=()=>detail(el.dataset.m,+el.dataset.i))
 const win=methods.reduce((a,b)=>group[a][phase()][32]<=group[b][phase()][32]?a:b)
 detail(win,32)
 $('vals').innerHTML=methods.map(m=>{
   const [times,_,lo,hi,after]=group[m]
   return '<tr><td style="border-left:5px solid '+colors[m]+'">'+names[m]+(m===win?' 🏆':'')+'</td><td>'+fmt(times[0])+(sharedStart(m)?' <a href="#shared-start" aria-label="Shared initial cost">*</a>':'')+'</td><td>'+fmt(after)+'</td><td>'+fmt(times[32])+'</td><td>'+fmt(lo)+'–'+fmt(hi)+'</td></tr>'
 }).join('')
 work();table()
}
function table(){
 const a=$('baseline').value,rows=[]
 for(const s of $('scope').checked?[key()]:Object.keys(data)){
  const [n,e,k]=s.split('-'),g=data[s]
  for(const b of Object.keys(names))if(a!==b){
   let last=0,at=0,first=Infinity
   const changes=[]
   g[a][phase()].forEach((t,i)=>{
     const sign=Math.sign(t-g[b][phase()][i])
     if(sign&&last&&sign!==last){
       first=Math.min(first,i)
       changes.push(at+'–'+i+' → '+names[sign<0?a:b])
     }
     if(sign){last=sign;at=i}
   })
   if(!changes.length&&$('only').checked)continue
   const tr=document.createElement('tr')
   tr.innerHTML='<td><button>'+names[b]+'</button></td><td>'+fmt(+n)+'</td><td>'+edits[e]+'</td><td>'+k+'</td><td>'+(changes.join(', ')||(last===0?'Tied throughout':(g[a][phase()][0]===g[b][phase()][0]?'Tied at 0 · ':'No reversal · ')+names[last<0?a:b]+' leads'))+'</td>'
   tr.onclick=()=>load(s,[a,b]);rows.push([first,tr])
  }
 }
 $('rows').replaceChildren(...rows.sort((a,b)=>a[0]-b[0]).map(r=>r[1]))
 $('count').textContent=rows.length+' comparisons'
}
for(const id of ['n','edit','k','baseline'])$(id).onchange=()=>{pair=null;draw()}
$('step').oninput=work
$('log').onchange=$('after').onchange=draw
$('scope').onchange=$('only').onchange=table
$('all').onclick=()=>{pair=null;draw()}
document.querySelectorAll('[data-load]').forEach(el=>el.onclick=()=>{$('step').value=el.dataset.step||1;$('after').checked=el.hasAttribute('data-after');load(el.dataset.load,el.dataset.pair?.split(',')||null)})
draw()
