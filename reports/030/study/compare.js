(()=>{
const cases=DATASET, el=id=>document.getElementById('tour-'+id), menu=el('case'),fresh=el('fresh'),cross=el('cross'),range=el('range'),svg=el('svg'),focus=el('focus');
for(const [i,d] of cases.entries())menu.add(new Option(d.label+' · '+d.metric,i));
function reset(){
 const d=cases[menu.value],names=Object.keys(d.lines).filter(n=>n.startsWith('Adapton'));
 focus.replaceChildren(...names.map(n=>new Option(n,n)));
 focus.disabled=names.length===1;
 fresh.disabled=!d.lines.Fresh;
 range.max=Object.values(d.lines)[0].length-1;range.value=range.max;
 el('source').href=d.file;
 draw()
}
function draw(){
 const d=cases[menu.value],i=+range.value,end=+range.max,a=d.lines[focus.value];
 const pairs=Object.entries(d.lines).filter(([n])=>fresh.checked||n!=='Fresh');
 const max=Math.max(...pairs.map(([,y])=>y[end]))*1.04;
 const width=Math.max(310,svg.clientWidth),height=280,x=k=>56+(width-73)*k/end,y=v=>238-207*v/max;
 svg.setAttribute('viewBox','0 0 '+width+' '+height);
 let s='<text x="8" y="16">'+(d.metric==='ms'?'Cumulative time (ms)':'Cumulative allocation (MB)')+'</text>';
 for(let j=0;j<=4;j++){
  const t=max*j/4,k=end*j/4;
  s+='<path stroke="var(--line)" d="M56 '+y(t)+'H'+(width-17)+'"/><text x="50" text-anchor="end" y="'+(y(t)+4)+'">'+Number(t.toPrecision(3))+'</text><text text-anchor="middle" x="'+x(k)+'" y="255">'+k+'</text>'
 }
 s+='<text text-anchor="middle" x="'+x(end/2)+'" y="277">Edits so far</text><path stroke="currentColor" opacity=".45" d="M'+x(i)+' 28V238"/>';
 let rows='',marks='';
 for(const [n,b] of pairs){
  const others=Object.keys(d.lines).filter(k=>k!=='Fresh'&&k!==focus.value);
  const color=n==='Fresh'?'f':n===focus.value?'a':['b','o','ink'][others.indexOf(n)];
  const ink='var(--'+color+')', dash=({a:'none',b:'8 3',f:'2 4',o:'9 3 2 3',ink:'5 4'})[color];
  s+='<polyline fill="none" stroke="'+ink+'" stroke-width="2.5" stroke-dasharray="'+dash+'" points="'+b.map((v,k)=>x(k)+','+y(v)).join(' ')+'"/><circle fill="'+ink+'" cx="'+x(i)+'" cy="'+y(b[i])+'" r="4"/>';
  let first=a.findIndex((v,k)=>v<b[k]),last=a.findLastIndex((v,k)=>v>=b[k])+1;
  function step(k){return n===focus.value?'·':k<0||k>end?'none':'<button data-step="'+k+'">'+k+'</button>'}
  if(cross.checked&&n!==focus.value)for(const k of new Set([first,last]))if(k>=0&&k<=end)marks+='<circle cx="'+x(k)+'" cy="'+y(a[k])+'" r="6" fill="var(--bg)" stroke="'+ink+'" stroke-width="2"><title>'+focus.value+' vs '+n+' · edit '+k+'</title></circle>';
  rows+='<tr><th style="color:'+ink+'">'+n+'</th><td>'+b[0].toFixed(3)+'</td><td>'+b[i].toFixed(3)+'</td>'+(cross.checked?'<td>'+step(first)+'</td><td>'+step(last)+'</td>':'')+'</tr>'
 }
 svg.innerHTML=s+marks;
 el('table').innerHTML='<thead><tr><th>'+d.metric+'</th><th>Opening</th><th>Edit '+i+'</th>'+(cross.checked?'<th>First</th><th>Sustained</th>':'')+'</tr></thead><tbody>'+rows+'</tbody>';
 el('note').textContent=(fresh.disabled?'This job had no Fresh control. ':'')+(cross.checked?'Rings mark the first and sustained strict leads of '+focus.value+' over each row through edit '+end+'. Choose a number to inspect it.':'');
}
el('table').onclick=e=>{if(e.target.dataset.step){range.value=e.target.dataset.step;draw()}};
menu.onchange=reset;
for(const c of [focus,fresh,cross,range])c.oninput=draw;
for(const b of document.querySelectorAll('[data-tour]'))b.onclick=()=>{menu.value=b.dataset.tour;reset();el('case').scrollIntoView()};
window.addEventListener('resize',draw); reset();
function reveal(){let t=document.getElementById(location.hash.slice(1));if(t&&t.closest('#earlier-body')){el('archive').open=true;t.scrollIntoView()}}
window.addEventListener('hashchange',reveal);reveal()
})();
