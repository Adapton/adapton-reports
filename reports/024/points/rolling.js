const host=document.querySelector('#roll'),$=q=>host.querySelector(q);
const [curves,ledger]=await Promise.all([fetch('points/rolling.json').then(r=>r.json()),fetch('points/rolling-actions.csv').then(r=>r.text())]);
const states=[],strips=[],points=[];
function frame(label){
 states.push({label,strips:[...strips],points:[...points]});
}
for(const row of ledger.trim().split('\n')){
 const [seed,step,op,key,a,b,w]=row.split(',');
 if(seed!=='12345')continue;
 if(+step===1)frame('Initial world');
 if(op==='open')strips.push({axis:key,t:+a,w:+w});
 if(op==='close')strips.splice(strips.findIndex(g=>g.axis===key&&g.t===+a),1);
 if(op==='add')points.push({id:key,x:+a,y:+b,w:+w,axis:strips.find(g=>(g.axis==='x'?+a:+b)===g.t-1).axis});
 if(op==='remove')points.splice(points.findIndex(p=>p.id===key),1);
 if(+step)frame((op==='open'||op==='close')?op+' '+key+' strip at '+a+' (width '+w+')':op+' point '+key);
}
const slider=$('input'),max=384;
function render(){
 const i=+slider.value,{label,strips,points}=states[i];
 const curve=curves[$('select').value],a=curve.absolute_coord,r=curve.relative_coord;
 const x=n=>54+n*535/max,y=u=>226-u/80000*209;
 const line=(c,color)=>'<polyline fill="none" stroke="'+color+'" stroke-width="3" points="'+c.map((v,j)=>x(j)+','+y(v)).join(' ')+'"/><circle cx="'+x(i)+'" cy="'+y(c[i])+'" r="5" fill="'+color+'"/>';
 $('#cost').innerHTML=[0,20,40,60,80].map(v=>'<path d="M54 '+y(v*1000)+'H589" stroke="currentColor" opacity=".22"/><text x="45" y="'+(y(v*1000)+5)+'" text-anchor="end">'+v+'</text>').join('')+
 [0,96,192,288,384].map(v=>'<text x="'+x(v)+'" y="250" text-anchor="middle">'+v+'</text>').join('')+
 '<path d="M'+x(i)+' 17V226" stroke="currentColor" opacity=".5"/>'+line(a,'var(--abs)')+line(r,'var(--link)');
 const loc=(axis,t)=>strips.reduce((v,g)=>v+(g.axis===axis&&g.t<=t?g.w:0),t);
 const sx=240/loc('x',65536),sy=240/loc('y',65536);
 $('#world').innerHTML=strips.map(g=>{
   const t=loc(g.axis,g.t-1)+1;
   return '<rect fill="var(--link)" opacity=".5" '+(g.axis==='x'?'x="'+sx*t+'" width="'+g.w*sx+'" height="240"':'y="'+sy*t+'" height="'+sy*g.w+'" width="240"')+'/>'
 }).join('')+points.map(p=>{
   const pos=k=>loc(k,p[k])+(k===p.axis?p.w:0);
   return '<circle cx="'+sx*pos('x')+'" cy="'+sy*pos('y')+'" r="4" stroke="currentColor" fill="var(--abs)"><title>Point '+p.id+'</title></circle>'
 }).join('');
 $('#what').textContent='Action '+i+' / 384 · '+label+' · '+strips.length+' strips · '+points.length+' temporary points';
 $('#ms').textContent='Absolute '+(a[i]/1000).toFixed(2)+' ms · Relative '+(r[i]/1000).toFixed(2)+' ms · Ratio '+(a[i]/r[i]).toFixed(2)+'×';
}
slider.oninput=$('select').onchange=render;
for(const b of host.querySelectorAll('button'))b.onclick=()=>{slider.value=b.dataset.to??(+slider.value+Number(b.dataset.by));render()};
render();
