const raw=DATA_HERE;
const $=id=>document.getElementById(id);
const ports={
 mo:['Motoko','WASI heap in a single invocation, including uncollected allocations. The second line removes obsolete readers immediately.'],
 ml:['OCaml','Live heap words after major collection, converted to bytes. Allocation comes from the OCaml GC.'],
 rs:['Rust','Outstanding requested bytes in the instrumented system allocator. Reallocation counts the full new request.'],
 lean:['Lean 4*','Process resident memory on Linux. Experimental evaluator with derivations and caller edges disabled.'],
 py:['Python','Live traced blocks after collection in a separate pass. Memray counts Python allocator requests. Automatic collection time comes from GC callbacks.'],
 ts:['TypeScript','V8 used heap after explicit collection. Includes Node.js and driver objects.'],
 ex:['Elixir','Engine records and ETS table in machine words converted to bytes. Shared storage is counted within the records term.'],
 fum:['Fumola*','Peak resident memory of a separate process per prefix, including startup. Experimental collector roots replace caller edges.'],
 hs:['Haskell','Live bytes after major collection, with allocation and GC elapsed time from the GHC runtime.'],
 jl:['Julia','Reachable size of the engine via summarysize after collection. Allocation and GC counters are process-wide.'],
 rkt:['Racket','Runtime memory after collection. Cumulative allocation and GC milliseconds cover the whole runtime.'],
 scala:['Scala','JVM heap used after a collection request. Allocation is for the benchmark thread and GC time sums collector milliseconds.'],
 swift:['Swift','Process resident memory on Linux, including Swift runtime and driver.']
};
const {port,work,pattern,metric,chart}=Object.fromEntries(['port','work','pattern','metric','chart'].map(k=>[k,$(k)]));
const metrics={
  dead:['Obsolete readers','records',3],mem:['Memory','bytes',4],alloc:['Allocated per edit','bytes/edit',5],
  gc:['GC time per edit','µs/edit',6],mean:['Mean time per join','µs/join',7],
  median:['Median edit + repair','µs',8],p95:['p95 edit + repair','µs',9],p99:['p99 edit + repair','µs',10],max:['Slowest edit + repair','µs',11],
  nodes:['Live nodes','nodes',1],edges:['Live dependencies','edges',2]
};
for (const [k,[name]] of Object.entries(ports))port.add(new Option(name,k));
for (const [k,[name]] of Object.entries(metrics))metric.add(new Option(name,k));
const fmt=n=>n==null?'—':n.toLocaleString('en-US',{maximumFractionDigits:3});
function memory(n){
  if(n===0)return "0 B";
  const i=Math.min(3,Math.floor(Math.log10(n)/3));
  return fmt(n/1000**i)+' '+['B','kB','MB','GB'][i];
}
const series=k=>raw[k+'-'+work.value];
function get(s,i,j){
  const r=s[i],x=r[j];
  if(x<0||(!i&&j>=5))return null;
  const count=i?r[0]-s[i-1][0]:0;
  if(j===5||j===6)return (x-s[i-1][j])/count/(j===6?1000:1);
  if(j===7)return x/count/3000;
  return j>=8?x/1000:x;
}
const colors=['var(--old)','var(--teal)'];
let active=5,preferred='dead';
function render(){
  const key=port.value,mo=key==='mo';
  pattern.disabled=!mo;
  if(!mo)pattern.value='';
  const run=key+pattern.value;
  const keys=mo?[run,'clean'+pattern.value]:[run];
  const ns=mo?['Original','Immediate removal']:[ports[key][0]];
  const sets=keys.map(series);
  for(const o of metric.options)o.disabled=get(sets[0],5,metrics[o.value][2])==null;
  metric.value=get(sets[0],5,metrics[preferred][2])==null?'mem':preferred;
  const [name,unit,j]=metrics[metric.value];
  if(j>=5&&!active)active=5;
  const indices=j<5?[0,1,2,3,4,5]:[1,2,3,4,5];
  const val=(k,i)=>get(sets[k],i,j);
  const high=Math.max(...sets.flatMap((s,k)=>indices.map(i=>val(k,i))))||1;
  const ticks=j<=3?Math.min(high,4):4;
  const magnitude=10**Math.floor(Math.log10(high/ticks));
  const step=Math.ceil(high/ticks/magnitude)*magnitude;
  const peak=ticks*(j<=3?Math.ceil(step):step);
  const width=Math.min(850,Math.max(340,chart.clientWidth));
  const left=width<480?77:113,right=width-34;
  chart.setAttribute("viewBox","0 0 "+width+" 335");
  const spacing=(right-left)/(indices.length-1);
  const x=i=>left+(i-indices[0])*spacing;
  const y=n=>264-213*n/peak;
  const label=n=>j===4?memory(n):fmt(n);

  let html='<text x="12" y="21">'+name+' ('+unit+')</text>';
  for(let t=0;t<=ticks;t++){
    const v=peak*t/ticks;
    html+='<path stroke="var(--line)" d="M'+left+' '+y(v)+' H'+right+'"/><text x="'+(left-9)+'" y="'+(y(v)+5)+'" text-anchor="end">'+label(v)+'</text>';
  }
  html+='<path id="cursor" stroke="var(--muted)" stroke-dasharray="3 4" d="M0 39V266"/>';
  for(const [k,s] of sets.entries()){
    const pts=indices.map(i=>x(i)+','+y(val(k,i))).join(' ');
    html+='<polyline fill="none" stroke="'+colors[k]+'" stroke-width="'+(k?3:4)+'" '+(k?'stroke-dasharray="9 5"':'')+' points="'+pts+'"/>';
  }
  function describe(i){
    const n=sets[0][i][0],lo=i?sets[0][i-1][0]+1:0;
    const at=j<5?'Edit '+fmt(n):lo===n?'Edit '+fmt(n):'Edits '+fmt(lo)+'–'+fmt(n);
    return at+' · '+sets.map((s,k)=>ns[k]+' '+fmt(val(k,i))+' '+unit).join(' · ');
  }
  for(const i of indices){
    html+='<g tabindex="0" role="button" aria-label="'+describe(i)+'" data-i="'+i+'"><rect fill="transparent" x="'+(x(i)-spacing/2)+'" y="34" width="'+spacing+'" height="264"/>';
    sets.forEach((s,k)=>html+='<circle cx="'+x(i)+'" cy="'+y(val(k,i))+'" r="'+(k?4:7)+'" fill="'+colors[k]+'" stroke="var(--paper)" stroke-width="1.5"/>');
    html+='<text text-anchor="middle" x="'+x(i)+'" y="293">'+fmt(sets[0][i][0])+'</text></g>';
  }
  chart.innerHTML=html+'<text x="'+(left+right)/2+'" y="325" text-anchor="middle">Edits completed</text>';
  function show(i){
    active=i;
    $('cursor').setAttribute('transform','translate('+x(i)+' 0)');
    $('detail').textContent=describe(i);
  }
  for(const g of chart.querySelectorAll('g')){
    const select=()=>show(+g.dataset.i);
    g.onpointerenter=g.onfocus=g.onclick=select;
    g.onkeydown=e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();select()}};
  }
  show(active);
  $('legend').innerHTML=ns.map((n,k)=>'<span style="--c:'+colors[k]+'">'+n+'</span>').join('')+(sets.length>1&&indices.every(i=>val(0,i)===val(1,i))?'Both series coincide.':'');
  $('scope').textContent=ports[key][1]+(preferred!==metric.value?' The requested counter is unavailable here. Showing memory.':'');
  const body=$('runs');
  body.replaceChildren();
  for(const [id,[title]] of Object.entries(ports)){
    for(const suffix of id==='mo'?['fixed','']:['']){
      for(const variant of id==='mo'?['mo','clean']:[id]){
        const s=series(variant+suffix),r=s[5],tr=body.insertRow();
        const button=document.createElement('button');
        button.textContent=title+(id==='mo'?' · '+(suffix?'one':'rotate')+' · '+(variant==='mo'?'original':'patched'):'');
        tr.insertCell().append(button);
        if(keys.includes(variant+suffix))tr.className='active';
        for(const v of [fmt(r[1]),fmt(r[2]),fmt(r[3]),memory(r[4]),fmt(get(s,5,5)),fmt(get(s,5,8)),fmt(get(s,5,10))])tr.insertCell().textContent=v;
        tr.onclick=()=>{
          port.value=id;pattern.value=suffix;active=5;render();
          $('explorer').scrollIntoView();port.focus({preventScroll:true});
        };
      }
    }
  }
}
for(const s of [port,metric,work,pattern])s.onchange=()=>{if(s===metric)preferred=metric.value;active=5;render()};
render();

window.addEventListener("resize",render);

function explainReaders(){
  const n=Number($('reader-n').value);
  $('reader-total').textContent=fmt(3*n)+' on the three siblings + 3 on the edited path = '+fmt(3*n+3)+' obsolete readers.';
}
$('reader-n').onchange=explainReaders;
explainReaders();
$('reader-plot').onclick=()=>{
  port.value='mo';work.value='sort';pattern.value='fixed';preferred='dead';
  const n=Number($('reader-n').value);
  active=series('mofixed').findIndex(r=>r[0]===n);
  render();
  $('explorer').scrollIntoView();
  chart.querySelector('g[data-i="'+active+'"]').focus({preventScroll:true});
};
