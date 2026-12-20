// Precomputed block means from the repeated-leaf study. No interpolation of counters.
const runs=await fetch(new URL('repeat.json',import.meta.url)).then(r=>r.json());
const el=id=>document.getElementById('rep'+id);
const labels=['Moving cut','Sticky log','Sticky map'];
const colors=['var(--dim)','var(--link)','var(--repeatOrange)'];
const svg=el('Chart');
const format=n=>n.toLocaleString('en-US',{maximumFractionDigits:3});
const x=i=>85+i*710/31;
function draw(){
 const key=el('K').value+'-'+el('Trace').value+'-',metric=el('Metric').value;
 const lines=['plain','log','map'].map(v=>runs[key+v][metric]);
 const peak=Math.max(...lines.flat()),unit=10**Math.floor(Math.log10(peak));
 const cap=Math.ceil(peak*4/unit)*unit/4,y=v=>234-195*v/cap;
 const i=+el('Step').value-1;
 let markup='<g font-size="15" fill="currentColor"><text x="10" y="20">'+el('Metric').selectedOptions[0].text+' per edit</text>';
 for(let j=0;j<=4;j++){
  const v=cap*j/4;
  markup+='<path d="M85 '+y(v)+' H795" stroke="currentColor" opacity=".18"/><text x="76" text-anchor="end" y="'+(y(v)+5)+'">'+format(v)+'</text>';
 }
 for(const j of [1,4,8,12,16,20,24,28,32])markup+='<text x="'+x(j-1)+'" y="254" text-anchor="middle">'+j+'</text>';
 markup+='<text x="440" y="278" text-anchor="middle">Block of 356 edits</text></g>';
 lines.forEach((vs,j)=>{
  markup+='<polyline fill="none" stroke="'+colors[j]+'" stroke-width="'+[4,3.4,2.6][j]+'" stroke-dasharray="'+['9 6','none','3 5'][j]+'" points="'+vs.map((n,k)=>x(k)+','+y(n)).join(' ')+'"/>';
 });
 markup+='<path d="M'+x(i)+' 35V234" stroke="currentColor" opacity=".45"/>';
 lines.forEach((vs,j)=>markup+='<circle cx="'+x(i)+'" cy="'+y(vs[i])+'" r="'+(7-j*2)+'" fill="'+colors[j]+'"/>');
 svg.innerHTML=markup;
 el('Value').innerHTML='Edits '+format(356*i+1)+'–'+format(356*(i+1))+' · '+labels.map((l,j)=>'<b style="color:'+colors[j]+'">'+l+' '+format(lines[j][i])+'</b>').join(' · ');
}
for(const id of ['K','Trace','Metric','Step'])el(id).oninput=draw;
svg.onpointermove=e=>{
 const p=new DOMPoint(e.clientX,e.clientY).matrixTransform(svg.getScreenCTM().inverse());
 el('Step').value=1+Math.round((p.x-85)*31/710);draw()
};
draw()
