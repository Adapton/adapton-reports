const $=id=>document.getElementById(id), data=TRIAL_DATA,xs=CHECKPOINTS
const names={scan:'Scan',plain:'Plain tree',quad:'4-way',pack2:'16-way',pack3:'64-way',side:'Side trees',plainSide:'Plain + sides',plainReach:'Plain + reach',reach:'Reach tree',plainMin:'Plain + min ID',minID:'Reach + min ID',short:'Scan + early stop',plainGap:'Plain + gap',gap:'Reach + gap',plainCursor:'Plain + lazy buckets',cursor:'Tracked + lazy buckets',plainSet:'Plain · set only',setOnly:'Tracked · set only'}
const ms=Object.keys(names),colors=['#ce5068','#977141','#247dd2','#009783','#8b6bc5','#eb8a1a','#ac6592','#678b33','#008dad','#b15618','#665ddd','#a35587','#957211','#00a49f','#bc6e24','#5958bf','#31795a','#00898f']
const fmt=t=>t.toLocaleString('en-US',{maximumFractionDigits:3})
const shapes={point:'Point intersection',rect:'Rectangle intersection',object:'Scene disk intersection',one:'Nearest 1',eight:'Nearest 8',many:'Nearest 32',from:'Nearest 8 to scene disk'}
const patterns={far:'Distant moves',near:'In and out',seam:'Vertical seam',double:'Both seams',miss:'Disks missing origin',gap:'Minimum gap · disks',buckets:'Lazy buckets · disks',membership:'Bucket membership · disks',scale:'Scale · bucket membership'}
const opts=(id,d,initial)=>{for(const [k,v] of Object.entries(d))$(id).add(new Option(v,k,false,k===initial))}
opts('pattern',patterns,'scale');const crowded={corner:'Corner · intersection',top:'Corner · nearest 8',center:'Origin · intersection',ties:'Origin · nearest 8'}
const gapQueries={first:'Origin · nearest 1',ties:crowded.ties,step:'1 east · nearest 8',east:'8 east · nearest 8',top:crowded.top,center:crowded.center,corner:crowded.corner}
const buckets={first:gapQueries.first,ties:crowded.ties,dozens:'Origin · nearest 32',long:'Origin · nearest 128',step:gapQueries.step,east:gapQueries.east,top:crowded.top}
function label(k,m){
 return (k.includes('-membership-')||k.includes('-scale-'))?({cursor:'Tracked · list + set',plainCursor:'Plain · list + set'}[m]||names[m]):names[m]
}
const sizeTitles={10000:'10,000 · Small',50000:'50,000 · Medium-small',100000:'100,000 · Medium',1000000:'1,000,000 · Large'}
const queries={...shapes,...gapQueries,...buckets}
function menus(q){
 const base=$('baseline').value,stem=$('n').value+'-'+$('pattern').value+'-'
 const available=Object.fromEntries(Object.entries(queries).filter(([name])=>data[stem+name]))
 $('query').replaceChildren()
 opts('query',available,available[q]?q:available.ties?'ties':'eight')
 const sample=data[key()]
 $('baseline').replaceChildren()
 opts('baseline',Object.fromEntries(Object.keys(sample).map(m=>[m,label(key(),m)])),base)
}
const key=()=>[$('n').value,$('pattern').value,$('query').value].join('-')
menus('ties')
let pair=null
function scene(){
 const r=+$('radius').value
 for(const id of ['px','py']){$(id).min=r;$(id).max=16-r}
 const x=+$('px').value,y=+$('py').value
 const aux=$('aux').checked
 let a=0,b=0,u=16,v=16,way='1',axis='',depth=0
 let svg='<rect width="320" height="320" rx="4" fill="var(--bg)"/>'
 function line(x1,y1,x2,y2,c){
   return '<line x1="'+20*x1+'" y1="'+(320-y1*20)+'" x2="'+20*x2+'" y2="'+(320-y2*20)+'" stroke="'+c+'" stroke-width="1.7"/>'
 }
 while(depth<4){
   const i=(a+u)/2,j=(b+v)/2
   const sx=x-r>=i?1:x+r<=i?0:-1,sy=y-r>=j?1:y+r<=j?0:-1
   if(axis!=='y')svg+=line(i,b,i,v,axis?'var(--gold)':'var(--teal)')
   if(axis!=='x')svg+=line(a,j,u,j,axis?'var(--gold)':'var(--teal)')
   if(sx<0&&sy<0)break
   if(!axis&&(sx<0||sy<0)){
     if(!aux)break
     axis=sx<0?'y':'x'
     way+=' · '+axis+'/'
   }
   if(axis==='x'&&sx<0||axis==='y'&&sy<0)break
   if(axis!=='y'){if(sx)a=i;else u=i}
   if(axis!=='x'){if(sy)b=j;else v=j}
   way+=axis?(axis==='x'?sx:sy):sx+2*sy
   depth++
 }
 $('grid').innerHTML=svg+'<rect x="'+20*a+'" y="'+(320-20*v)+'" width="'+20*(u-a)+'" height="'+20*(v-b)+'" fill="var(--accent)" fill-opacity=".14" stroke="var(--accent)" stroke-width="2"/><circle cx="'+20*x+'" cy="'+(320-20*y)+'" r="'+20*r+'" fill="var(--rose)" fill-opacity=".65" stroke="var(--rose)" stroke-width="2"/>'
 $('grid').innerHTML+='<rect x="'+20*(x-r)+'" y="'+20*(16-y-r)+'" width="'+40*r+'" height="'+40*r+'" fill="none" stroke="var(--ink)" stroke-dasharray="4 4"/><circle cx="160" cy="160" r="2.7" fill="var(--ink)"/>'
 const d=Math.hypot(x-8,y-8),both=Math.max(Math.abs(x-8),Math.abs(y-8))<r
 $('gap').textContent=(both?'Crosses both axes. ':'')+(d>r?'Gap to origin = '+fmt(d-r)+' units.':d===r?'Touches the origin.':'Contains the origin.')
 $('where').textContent='Disk ('+(x-8)+', '+(y-8)+'), r = '+r+' · address '+way
 $('home').textContent='Home ['+(a-8)+', '+(u-8)+'] × ['+(b-8)+', '+(v-8)+']. '+(axis?'The side tree keeps splitting '+axis+'.':depth===0?'This disk stays at the root.':'Each digit selects a quadrant.')
}
$('miss-demo').onclick=()=>{$('radius').value=4;$('px').value=11;$('py').value=11;scene()}
for(const id of ['px','py','radius','aux'])$(id).oninput=scene
scene()
function compare(key,a,b,j){
 const t=data[key][a][0][j],other=data[key][b][0][j]
 return t===other?'tie with '+label(key,b):fmt(Math.max(t,other)/Math.min(t,other))+'× '+(t<other?'speedup':'slowdown')+' vs '+label(key,b)
}
function crossings(k,a,b){
 const out=[]
 let last=0,at=0
 xs.forEach((x,j)=>{
   const sign=Math.sign(data[k][a][0][j]-data[k][b][0][j])
   if(sign&&last&&sign!==last)out.push([xs[at],x,sign<0?a:b])
   if(sign){last=sign;at=j}
 })
 return out
}
function pick(k,which){
 const [n,p,q]=k.split('-')
 $('n').value=n;$('pattern').value=p;menus(q);pair=which
 render();$('explorer').scrollIntoView()
}
function render(){
 const k=key(),sample=data[k],group=pair||Object.keys(sample)
 $('all').disabled=!pair
 $('caption').textContent=patterns[$('pattern').value]+' · '+({...shapes,...gapQueries,...buckets})[$('query').value]+' · '+(sizeTitles[$('n').value]||fmt(+$('n').value)+' objects')
 const log=$('scale').checked, top=Math.max(...group.map(m=>sample[m][0].at(-1)))*1.05
 const X=j=>70+112*j,Y=t=>292-246*(log?Math.log1p(t)/Math.log1p(top):t/top)
 let svg='<text x="12" y="22">Cumulative CPU time (ms)</text>'
 for(let i=0;i<=4;i++){
   const t=log?Math.expm1(i*Math.log1p(top)/4):i*top/4
   svg+='<path d="M70 '+Y(t)+'H742" stroke="var(--line)"/><text x="62" y="'+(Y(t)+5)+'" text-anchor="end">'+(+t.toPrecision(3))+'</text>'
 }
 xs.forEach((x,j)=>svg+='<text x="'+X(j)+'" y="316" text-anchor="middle">'+x+'</text>')
 svg+='<text x="406" y="348" text-anchor="middle">Moves so far · sampled checkpoints</text>'
 const color=m=>colors[ms.indexOf(m)]
 for(const m of group)svg+='<polyline stroke="'+color(m)+'" fill="none" stroke-width="2.8" points="'+sample[m][0].map((t,j)=>X(j)+','+Y(t)).join(' ')+'"/>'
 for(const m of group)sample[m][0].forEach((t,j)=>svg+='<g tabindex="0" role="button" data-m="'+m+'" data-j="'+j+'" aria-label="'+label(k,m)+', '+xs[j]+' moves, '+fmt(t)+' ms"><circle cx="'+X(j)+'" cy="'+Y(t)+'" r="10" fill="transparent"/><circle cx="'+X(j)+'" cy="'+Y(t)+'" r="4.8" fill="'+color(m)+'" stroke="var(--paper)"/></g>')
 $('chart').innerHTML=svg
 $('legend').innerHTML=group.map(m=>'<span style="--c:'+color(m)+'"><button data-m="'+m+'" data-j="0">'+label(k,m)+'</button> <button data-m="'+m+'" data-j="6">'+fmt(sample[m][0][6])+' ms</button></span>').join('')
 function detail(m,j){
   $('detail').innerHTML='<b>'+label(k,m)+' · '+(j?xs[j]+' moves':'initial build and query')+' · '+fmt(sample[m][0][j])+' ms</b>'+group.filter(b=>b!==m).map(b=>'<div>'+compare(k,m,b,j)+'</div>').join('')
 }
 document.querySelectorAll('[data-m]').forEach(e=>e.onfocus=e.onclick=e.onpointerenter=()=>detail(e.dataset.m,+e.dataset.j))
 const winner=group.reduce((a,b)=>sample[a][0].at(-1)<=sample[b][0].at(-1)?a:b)
 detail(winner,6)
 $('vals').innerHTML=group.map(m=>{
   const [t,gets,lo,hi,edits]=sample[m]
   return '<tr><td style="border-left:4px solid '+color(m)+'">'+label(k,m)+(winner===m?' 🏆':'')+'</td><td>'+fmt(t[0])+'</td><td>'+fmt(edits)+'</td><td>'+fmt(t[6])+'</td><td>'+fmt(lo)+'–'+fmt(hi)+'</td><td>'+((!sample[m][1])?'—':fmt(gets))+'</td></tr>'
 }).join('')
 table()
}
function table(){
 const base=$('baseline').value, rows=[]
 for(const k of $('scope').checked?[key()]:Object.keys(data)){
   const [n,p,q]=k.split('-')
   if(!data[k][base])continue
   for(const other of Object.keys(data[k]))if(other!==base){
     const flips=crossings(k,base,other)
     if(!flips.length&&$('only').checked)continue
     const lead=data[k][base][0][6]-data[k][other][0][6]
     const result=flips.map(([a,b,m])=>a+'–'+b+' → '+label(k,m)).join(', ')||(lead===0?'Ends tied':label(k,lead<0?base:other)+' · no reversal')
     const tr=document.createElement('tr')
     tr.innerHTML='<td><button>'+label(k,other)+'</button></td><td>'+fmt(+n)+'</td><td>'+patterns[p]+'</td><td>'+(shapes[q]||gapQueries[q]||buckets[q])+'</td><td>'+result+'</td>'
     tr.onclick=()=>pick(k,[base,other])
     rows.push([flips[0]?.[1]??Infinity,tr])
   }
 }
 $('rows').replaceChildren(...rows.sort((a,b)=>a[0]-b[0]).map(r=>r[1]))
 $('count').textContent=rows.length+' comparisons against '+label(key(),base)+(rows.length?'':' · clear the reversal filter to see all')
}
function refresh(){
 menus($('query').value);pair=null;render()
}
$('pattern').onchange=()=>{
 const large=$('pattern').value==='scale'
 if(large!==(+$('n').value>=10000))$('n').value=large?'1000000':'4096'
 refresh()
}
$('query').onchange=refresh
$('n').onchange=()=>{
 if(+$('n').value>=10000)$('pattern').value='scale'
 else if($('pattern').value==='scale')$('pattern').value='membership'
 refresh()
}
for(const id of ['baseline','scope','only'])$(id).onchange=()=>{pair=null;render()}
$('scale').onchange=render
$('all').onclick=()=>{pair=null;render()}
document.querySelectorAll('[data-load]').forEach(b=>b.onclick=()=>pick(b.dataset.load,b.dataset.pair?.split(',')||null))
render()

const readCounts=READ_COUNTS
function showPrefix(){
 const i=$('read-probe').selectedIndex,j=$('read-k').selectedIndex
 const values=readCounts[i].map(seq=>seq[j])
 const high=Math.max(...values)
 $('read-bars').innerHTML=values.map((n,k)=>{
   const delta=n-(j?readCounts[i][k][j-1]:0)
   const prev=j?$('read-k').options[j-1].text:'0'
   return '<p><b>'+(k?'Lazy buckets':'Whole buckets')+' · '+fmt(n)+' reads</b> <small>(+'+fmt(delta)+' since prefix '+prev+')</small></p>'+
     '<div style="background:var(--line)"><div style="height:14px;background:'+(k?'var(--teal)':'var(--rose)')+';width:'+100*n/high+'%"></div></div>'
 }).join('')
}
$('read-probe').onchange=$('read-k').onchange=showPrefix
showPrefix()

const updateData=UPDATE_DATA
function updateCosts(){
 const d=updateData[$('editN').value+'-'+$('trace').value]
 $('visits').textContent=fmt(d.moves)+' bucket changes in 1,024 replacements · '+fmt(d.visits)+' list entries examined by the old version · '+(+$('editN').value>=10000?3:8)+' trials'
 $('editRows').innerHTML=['plainCursor','plainSet','cursor','setOnly'].map(m=>{
   const [ms,lo,hi,mb]=d[m],base={plainSet:'plainCursor',setOnly:'cursor'}[m]
   const diff=base?100*(ms/d[base][0]-1):0
   return '<tr><td>'+label('-membership-',m)+'</td><td>'+ms.toFixed(3)+'</td><td>'+lo.toFixed(2)+'–'+hi.toFixed(2)+'</td><td>'+mb.toFixed(2)+'</td><td>'+(base?Math.abs(diff).toFixed(1)+'% '+(diff<0?'less':'more'):'—')+'</td></tr>'
 }).join('')
}
$('editN').onchange=$('trace').onchange=updateCosts
updateCosts()
