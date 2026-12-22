const get=id=>document.getElementById(id), select=get('case'), pos=get('pos'), plot=get('plot');
const styles={fresh:['Fresh','f','2 4'],general:['General','a','none'],bespoke:['Bespoke','o','9 3'],peer:['','b','8 3 2 3'],adapton:['Adapton','a','none']};
for (const r of rows) select.add(new Option(r.label,r.key));
select.value='original-100000-8';
function draw(){
 const r=rows[select.selectedIndex], end=+get('end').value, i=+pos.value;
 const f=r.curves.fresh, top=Math.max(...Object.values(r.curves).map(a=>a[end]))*1.05;
 const X=t=>54+390*t/end, Y=v=>218-189*v/top;
 let svg='<text x="4" y="14">ms</text>';
 for(let j=0;j<=4;j++){
   const v=top*j/4,y=Y(v);
   svg+='<path d="M54 '+y+'H444" stroke="var(--line)"/><text x="49" y="'+(y+4)+'" text-anchor="end">'+v.toFixed(top<2?2:1)+'</text><text x="'+X(end*j/4)+'" y="234" text-anchor="middle">'+end*j/4+'</text>';
 }
 svg+='<text x="249" y="255" text-anchor="middle">Edits</text><path d="M'+X(i)+' 23V218" stroke="var(--muted)"/>';
 get('label').textContent=i?'Through edit '+i:'Setup and initial demand';
 get('times').innerHTML=Object.entries(r.curves).map(([k,a])=>{
   const [name,color,dash]=styles[k];
   const points=a.slice(0,end+1).map((v,t)=>X(t)+','+Y(v)).join(' ');
   svg+='<polyline stroke-width="2.4" fill="none" stroke="var(--'+color+')" stroke-dasharray="'+dash+'" points="'+points+'"/><circle fill="var(--'+color+')" cx="'+X(i)+'" cy="'+Y(a[i])+'" r="4"/>';
   const lead=1+a.findLastIndex((x,t)=>x>=f[t]);
   return '<tr><td class="'+color+'"><b>'+(name||r.peer)+'</b></td><td>'+a[i].toFixed(3)+'</td><td>'+(a===f?'—':(f[i]/a[i]).toFixed(2)+'×')+'</td><td>'+(lead>128?'—':lead)+'</td><td>'+r.repairs[k].toFixed(1)+'</td></tr>';
 }).join('');
 plot.innerHTML=svg;
 get('axis').textContent=r.label+' · '+(r.peer==='Salsa'?'elapsed time':'CPU time');
 for(const b of document.querySelectorAll('[data-case]')) b.closest('tr')?.classList.toggle('selected',b.dataset.case===r.key);
}
get('end').onchange=()=>{pos.max=get('end').value;pos.value=pos.max;draw()};
select.onchange=pos.oninput=draw;
plot.onpointermove=e=>{const r=plot.getBoundingClientRect();pos.value=Math.round(((e.clientX-r.left)*460/r.width-54)*pos.max/390);draw()};
for(const b of document.querySelectorAll('[data-case]')) b.onclick=()=>{
 select.value=b.dataset.case; get('end').value=128;get('end').onchange();get('explorer').scrollIntoView()
};
draw();
