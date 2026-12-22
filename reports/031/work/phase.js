// Same-session curves from the clean rotations. The switch changes the
// display origin only. Each repair sequence retains its own opening cost.
(async () => {
 const get=id=>document.getElementById(id);
 const response=await fetch('work/resolved.jsonl');
 if(!response.ok) throw Error('No replay data');
 const rows=(await response.text()).trim().split('\n').map(line=>JSON.parse(line)).filter(x=>x[4]>=0);
 const methods=['adapton','plan','bound','peer','fresh'];
 const labels=['Adapton','Compiled plan','Bound slots','Incremental','Fresh'];
 const colors=['var(--ink)','var(--b)','var(--a)','var(--c)','var(--mute)'];
 const median=a=>a.sort((x,y)=>x-y)[Math.floor(a.length/2)];
 const fmt=x=>x.toFixed(x<10?3:2);
 function draw(){
   const n=Number(get('dim').value),side=get('side').value,repairOnly=get('repairs').checked;
   const curves=methods.slice(0,get('freshLine').checked?5:4).map(c=>{
     const bySeed=[12345,12346,12347].map(seed=>{
       const group=rows.filter(r=>r[0]===n&&r[1]===side&&r[2]===seed&&r[3]===c);
       if(group.length!==5) throw Error('Missing rotation');
       return Array.from({length:33},(_,j)=>median(group.map(r=>(r[5][j+2]-(repairOnly?r[5][2]:0))/1e6)));
     });
     return bySeed[0].map((_,j)=>median(bySeed.map(a=>a[j])));
   });
   const x=i=>83+i*21, top=Math.max(...curves.map(y=>y[32]))*1.04, y=v=>264-232*v/top;
   const idx=Number(get('atEdit').value);
   let svg='';
   for(let i=0;i<=4;i++){
     const v=top*i/4;
     svg+='<line x1="83" x2="755" y1="'+y(v)+'" y2="'+y(v)+'" stroke="var(--line)"/><text x="73" y="'+(y(v)+5)+'" text-anchor="end">'+fmt(v)+'</text>';
   }
   for(let i=0;i<=32;i+=4) svg+='<text x="'+x(i)+'" y="287" text-anchor="middle">'+i+'</text>';
   svg+='<text x="83" y="19">Cumulative ms</text><text x="420" y="311" text-anchor="middle">Edits</text>';
   svg+='<line x1="'+x(idx)+'" x2="'+x(idx)+'" y1="30" y2="265" stroke="var(--mute)" stroke-dasharray="3 4"/>';
   curves.forEach((a,i)=>{
     svg+='<polyline points="'+a.map((v,j)=>x(j)+','+y(v)).join(' ')+'" fill="none" stroke="'+colors[i]+'" stroke-width="2.8" stroke-dasharray="'+['none','8 4','none','3 3','10 5'][i]+'"/>';
     svg+='<circle cx="'+x(idx)+'" cy="'+y(a[idx])+'" r="4" fill="'+colors[i]+'"/>';
   });
   get('phasePlot').innerHTML=svg;
   get('atLabel').textContent='Edit '+idx;
   get('phaseKey').innerHTML=curves.map((a,i)=>'<span style="color:'+colors[i]+'">'+labels[i]+' <strong>'+fmt(a[idx])+' ms</strong></span>').join(' ');
 }
 for(const id of ['dim','side','repairs','freshLine','atEdit']) get(id).oninput=draw;
 draw();get('phaseFigure').hidden=false;
})().catch(()=>document.getElementById('phaseFigure').hidden=true);
