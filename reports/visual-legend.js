// Attach outside the redraw surface. New players can opt in with data-dcg-legend.
(()=>{
const icon=shape=>'<svg aria-hidden="true" viewBox="0 0 44 26">'+shape+'</svg>';
const square=c=>'<rect x="15" y="6" width="14" height="14" fill="'+c+'"/>';
const dot=(r,c)=>'<circle cx="22" cy="13" r="'+r+'" fill="'+c+'"/>';
const ring=c=>dot(6,'#5aafd8')+'<circle cx="22" cy="13" r="10" fill="none" stroke="'+c+'" stroke-width="2"/>';
const stroke=(c,dash='',width=2)=>'<path d="M3 13H40" fill="none" stroke="'+c+'" stroke-width="'+width+'" stroke-dasharray="'+dash+'"/>';
const group=(name,rows)=>'<div class="vl-group"><strong>'+name+'</strong>'+rows.map(([shape,label])=>'<div>'+icon(shape)+'<span>'+label+'</span></div>').join('')+'</div>';
function contents(mode){
 const simple=['reverse','astar'].includes(mode), old=['phase','fragment'].includes(mode),
 k2=mode==='graph', pivot=mode==='pivot', hull=mode==='hull'||pivot||k2, scope=mode.startsWith('scope');
 function arrow(c,kind='',dash=''){
  const pair=kind==='pair', put=kind==='put';
  const tip=(x,hollow,color=c)=>'<path d="M'+x+' 13l-8 -4v8Z" stroke="'+color+'" fill="'+(hollow?'#142938':color)+'"/>';
  return stroke(c,dash,pair?5:2)+(pair?stroke('#16b995','',2)+tip(29,false,'#16b995'):put&&!simple?tip(29,false):'')+tip(40,pair||(simple?put:kind==='force'))
 }
 const section=(name,rows)=>group(name,rows.filter(Boolean));
 const signal=[arrow('#f06ecb'),'Signaled edge'];
 if(mode.startsWith('gallery-')){
  const quad=mode==='gallery-quad';
  return section('Sites and structure',[[square('#83c85a'),'Cell'],[dot(7,'#5aafd8'),'Thunk'],[stroke('#90d889'),'Child link'],[stroke('#96abbb','3 3'),'Membership or guide'],
    (quad||mode==='gallery-hull')&&[dot(5,'#ffc26a'),'Point'],quad&&[dot(4,'#ffc26a')+'<path d="M22 2l11 11-11 11-11-11Z" fill="none" stroke="white"/>','Spatial mark']])+
   section('Recorded actions',[[arrow('#35c5e8'),'Get'],mode==='gallery-general'&&[arrow('#dcadff'),'Projected get'],[arrow('#22bc99','put'),'Put'],[arrow('#35c5e8','force'),'Force'],[arrow('#35c5e8','pair'),'putForce']])+
   section('Replay',[signal,[ring('#ffbd67'),'Repairing'],[ring('#8affec'),'Current action'],[ring('white'),'Selected']])+
   section('Settled',[[dot(6,'#587688'),'Untouched'],[ring('#cf9aff'),'Visited, same value'],[ring('#ff9865'),'Changed value'],['<text x="8" y="18" fill="#ffce75">+ / −</text>','Entered / left graph'],[stroke('#5edaff','4 3'),'Cleaned edge'],[stroke('#8be78e'),'New edge']])
 }
 const nodes=section('Nodes',[
 [square('#83c85a'),'Cell · stored value'],[dot(7,'#5aafd8'),'Thunk · cached computation'],
 hull&&[dot(5,'#ffc46c'),'Input point'], mode==='sticky'&&[ring('#ff92cf'),'Sticky separator · *']
 ]);
 const actions=section('DCG actions',[
 [arrow(simple?'#c9d4eb':'#32c8ef'),'get · read a cell'],
 mode==='scopeGeneral'&&[arrow('#dcadff'),'Projected get · child or key'],
 mode!=='phase'&&[arrow('#16b995','put'),'put · name a cell or thunk'],
 mode!=='phase'&&[arrow('#32c8ef','force'),'force · demand a thunk'],
 !scope&&!k2&&mode!=='fragment'&&[arrow('#32c8ef','pair'),'putForce · put then force']
 ]);
 if(old)return nodes+actions+section('Edit',[signal]);
 let links=[];
 if(hull)links=k2?[[stroke('#f3bf68'),'Point guide']]:[[stroke('#ffcc78'),'Hull boundary'],[stroke('#adc4eb'),'Input chunk membership'],[stroke('#84dc93'),'Tree child'],[stroke('#b1cfeb'),'List pointer'],[stroke('#7bc8ed','','4'),'Output chunk bracket']];
 else if(mode==='astar')links=[[square('#dc8641'),'Boulder · ●'],[square('#344552'),'Wall'],[square('#36776f'),'Open tile · G gnome · ◆ gem'],[stroke('#ffcf82','4 4'),'Projected tile read']];
 else if(scope)links=[[stroke('#ffd181','4 3'),'Use → resolved binder'],[stroke('#ff9070','4 3'),'Type error · Bool used as Int'],[stroke('#88acc4'),'Source location guide']];
 else if(simple)links=[[stroke('#a1ec89','5 3'),'Tree child']];
 else links=[[stroke('#91de9e'),'Tree child'],[stroke('#8ac7ff','4 3'),'Stream tail']];
 const replay=section('Selection and replay',[
 [ring('white'),'Selected site'],!simple&&!scope&&!k2&&[ring('#ffbf55'),hull?'Pivot path':'Tracked occurrence'],
 !pivot&&signal,!pivot&&[ring('#e6b775'),'Thunk under repair'],
 !pivot&&!k2&&[ring('#8affec'),'Current site'],!pivot&&!k2&&[arrow('#8affec'),'Current action'],
 mode==='hull'&&[ring('#f06ecb'),'Point omitted']
 ]);
 const end=section('Settled frame',simple?[
 [square('#678293'),'Untouched'],[dot(7,'#64f1da'),'Visited · same value'],[dot(7,'#ffb768'),'Changed value'],
 [arrow('#62f6de'),'Cleaned edge'],[arrow('#ffba67'),'New edge']
 ]:[[dot(7,'#5aafd8'),'No ring · untouched'],[ring('#cf9aff'),'Visited · same value'],[ring('#ff9865'),'Changed value'],
 [arrow('#5edaff','','5 3'),'Cleaned edge'],[arrow('#8be78e'),'New edge'],mode==='hull'&&['<text x="9" y="19" fill="white">+ −</text>','Reattached / detached']]);
 return nodes+actions+section(scope?'Source plane':'Structure',links)+replay+(k2||pivot?'':end)
}
function mount(el,mode){
 if(!el)return;
 if(mode==='phase'||mode==='fragment')el.style.paddingTop='56px';
 if(getComputedStyle(el).position==='static')el.style.position='relative';
 const host=document.createElement('div');
 host.style.cssText='position:absolute;inset:0;pointer-events:none;z-index:5';
 el.append(host);
 const shadow=host.attachShadow({mode:'open'});
 shadow.innerHTML=`<style>
 button,section{pointer-events:auto;position:absolute;left:12px;color:#edfcff;font:13px/1.45 system-ui,sans-serif;text-align:left;box-sizing:border-box}
 button{cursor:pointer;top:10px;border-radius:24px;padding:6px 14px;background:#163543;border:1px solid #59818e;color:#dbfff8;font-weight:600;box-shadow:0 2px 8px #06152150}
 button:hover,button[aria-expanded=true]{background:#88ebd5;color:#102431}
 section{top:51px;max-height:calc(100% - 59px);width:min(285px,100% - 24px);overflow:auto;overscroll-behavior:contain;background:#0e222ef7;border:1px solid #537583;border-radius:12px;box-shadow:0 6px 20px #06152166;padding:12px 14px}
 strong{display:block;color:#95edda;font-size:14px;margin:0 0 5px}
 .vl-group+.vl-group{border-top:1px solid #31505d;margin-top:8px;padding-top:8px}
 .vl-group div{display:flex;align-items:center;gap:9px}
 svg{width:44px;height:22px;flex:none}
 </style><button type="button" aria-controls="visual" aria-expanded="false">Show visual legend</button><section id="visual" aria-label="Visual legend" tabindex="0" hidden></section>`;
 const chip=shadow.querySelector('button'),panel=shadow.querySelector('section');
 function refresh(){
  panel.innerHTML=contents(el.dataset.dcgLegend|| (mode==='quick'?document.querySelector('#graphMode[aria-pressed=true]')?'graph':document.querySelector('#movieMode[aria-pressed=true]')?'hull':'pivot':mode))
 }
 if(el.dataset.dcgLegend)new MutationObserver(refresh).observe(el,{attributes:true,attributeFilter:['data-dcg-legend']});
 if(mode==='quick')new MutationObserver(refresh).observe(document.querySelector('#outbar'),{attributes:true,subtree:true,attributeFilter:['aria-pressed']});
 refresh();
 chip.onclick=()=>{
   panel.hidden=!panel.hidden;
   chip.setAttribute('aria-expanded',String(!panel.hidden));
   chip.textContent=panel.hidden?'Show visual legend':'Hide visual legend'
 };
 el.addEventListener('keydown',e=>{if(e.key==='Escape'&&!panel.hidden){chip.click();chip.focus()}})
}
const q=s=>document.querySelector(s);
mount(q('#view:has(#world)'),'quick');
mount(q('#msPlot'),document.body.textContent.includes('separator at key 11')?'sticky':'merge');
mount(q('#replay .stage'),q('#replay')?.dataset.mode);
mount(q('#dcg:has(#phases)'),'phase');
document.querySelectorAll('.fragment[data-method]').forEach(el=>mount(el,'fragment'));
document.querySelectorAll('[data-dcg-legend]').forEach(el=>mount(el,el.dataset.dcgLegend));
})();
