const panel=document.querySelector('#cut-chart'),plot=panel.querySelector('svg'),detail=panel.querySelector('output');
const data=await fetch('points/cut-pairs.json').then(r=>r.json());
const x=n=>90+n*.063,y=r=>216-45*Math.log2(r);
function render(){
 const rows=data[panel.querySelector('select').value];
 let html='';
 for(const r of [.25,.5,1,2,4,8,16]){
  const top=y(r);
  html+='<path d="M90 '+top+'H720" stroke="currentColor" opacity="'+(r===1?.8:.17)+'"/><text x="78" y="'+(top+5)+'" text-anchor="end">'+r+'×</text>';
 }
 for(let n=0;n<=10000;n+=2500){
  html+='<text x="'+x(n)+'" y="331" text-anchor="middle">'+n.toLocaleString('en-US')+'</text>';
 }
 html+='<text x="406" y="360" text-anchor="middle">Points moved by the cut</text>';
 rows.forEach(([s,j,a,p,w,b,m,u,v],i)=>{
  html+='<circle cx="'+x(m)+'" cy="'+y(u/v)+'" r="4.7" opacity=".78" fill="'+(u>v?'var(--link)':'var(--alt)')+'" data-i="'+i+'"/>';
 });
 plot.innerHTML=html;
 const range=panel.querySelector('input');
 function inspect(i){
  const [s,j,a,p,w,b,m,u,v]=rows[i];
  plot.querySelector('.picked')?.classList.remove('picked');
  const dot=plot.querySelector('[data-i="'+i+'"]');dot.classList.add('picked');plot.append(dot);
  range.value=i;
  detail.textContent='Seed '+s+' · pair '+(j+1)+' · '+a+' = '+p+' · width '+w+' · '+b+' straddling bucket'+(b===1?'':'s')+' · '+m+' points moved. Absolute '+u+' µs, relative '+v+' µs. Ratio '+(u/v).toFixed(2)+'×.';
 }
 range.oninput=()=>inspect(+range.value);
 plot.onpointerover=plot.onclick=e=>{if(e.target.dataset.i!==undefined)inspect(+e.target.dataset.i)};
 inspect(+range.value)
}
panel.querySelector('select').onchange=render;render();
