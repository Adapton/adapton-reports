// Input-tree illustration. H through A use Symbol::nat(1) through Symbol::nat(8).
// Exact packed levels read with adapton_rs::Symbol::level at 1a076d4.
(()=>{
 const letters='ABCDEFGH', levels=[12480,20481,266305,286788,262212,1581569,274496,291008];
 const sorted=levels.slice(1).sort((a,b)=>a-b);
 const rank=i=>sorted.indexOf(levels[i])+1;
 const el=id=>document.getElementById(id);
 const x=i=>30+48*i;
 // Each gap is named by the leaf on its right. The first maximum wins ties.
 function tree(lo,hi,mode){
  if(lo===hi)return {lo,hi,x:x(lo),h:0};
  let cut=hi;
  if(mode==='level'){
   cut=lo+1;
   for(let j=cut+1;j<=hi;j++)if(levels[j]>levels[cut])cut=j
  }else if(mode==='balanced')cut=lo+Math.floor((hi-lo+1)/2);
  const left=tree(lo,cut-1,mode),right=tree(cut,hi,mode);
  return {lo,hi,left,right,h:1+Math.max(left.h,right.h),x:x(cut)-24,number:mode==='level'?rank(cut):hi-lo+1}
 }
 function paint(id,roots,start,phase){
  const isLevel=id==='levelSketch',color=isLevel?'var(--b)':'var(--a)';
  const y=n=>264-34*n.h;
  const text=(a,b,t,c,size=15)=>'<text x="'+a+'" y="'+b+'" fill="'+c+'" font-size="'+size+'" font-weight="650" text-anchor="middle">'+t+'</text>';
  let edges='',nodes='',guide='',description=[];
  function draw(n){
   const a=n.x,b=y(n);
   if(!n.h){
    const fresh=n.lo===start;
    nodes+='<rect x="'+(a-17)+'" y="248" width="34" height="32" rx="7" stroke="'+(fresh?'var(--c)':color)+'" stroke-width="2" fill="'+(fresh?'var(--c)':'var(--bg)')+'"/>'+text(a,270,letters[n.lo],fresh?'var(--bg)':'var(--ink)',18);
    return letters[n.lo]
   }
   for(const child of [n.left,n.right]){
    edges+='<path d="M'+a+' '+b+' L'+child.x+' '+y(child)+'" stroke="'+color+'" stroke-width="2" fill="none"/>';
   }
   nodes+='<circle cx="'+a+'" cy="'+b+'" r="13" fill="'+color+'"/>'+text(a,b+5,n.number,'var(--bg)');
   return '('+draw(n.left)+' '+draw(n.right)+')'
  }
  if(!isLevel&&phase>=9){
   guide='<path d="M198 52V289" stroke="var(--c)" stroke-dasharray="4 5" stroke-width="2"/>'+text(198,35,'4 + 4','var(--c)',16);
  }
  if(isLevel&&start<5){
   guide='<path d="M246 58V289" stroke="var(--c)" stroke-dasharray="4 5" stroke-width="2"/>'+text(246,40,'split before F','var(--c)',16);
  }
  for(const root of roots)description.push(draw(root));
  if(isLevel){
   for(let i=start+1;i<8;i++)nodes+=text(x(i)-24,307,rank(i),color);
  }else{
   nodes+=text(198,308,phase===9?'Two halves · depth 3 each':'Depth '+roots[0].h+'   /   limit '+2*Math.ceil(Math.log2(8-start)),'var(--muted)',16)
  }
  const svg=el(id);
  svg.innerHTML=guide+edges+nodes;
  svg.setAttribute('aria-label',(isLevel?'Adapton/levelTree':'CEAL/mrope and Adapton/mrope')+' grouping, parentheses enclose children. '+description.join(' and '));
 }
 const slider=el('treeStep');
 function render(){
  const phase=+slider.value, start=Math.max(0,8-phase);
  const rope=phase===9?[tree(0,3,'spine'),tree(4,7,'spine')]:[tree(start,7,phase===10?'balanced':'spine')];
  paint('ropeSketch',rope,start,phase);
  paint('levelSketch',[tree(start,7,'level')],start,phase);
  el('treePhase').textContent=phase===1?'Start with H':phase===9?'Split after D':phase===10?'Rejoin the halves':'Prepend '+letters[start];
  el('treeNote').textContent=phase===1?'Both trees start with a single leaf.':phase===9?'Each half has four leaves and depth three. The repair uses a tighter bound of two, so it splits each half again. The level tree is already complete.':phase===10?'The mrope joins pairs, then halves, then the whole tree. Its root separates D from E. The highest gap in the level tree still separates E from F.':phase===8?'Adding A takes the mrope to depth seven, above its limit of six. The level tree adds the lowest-ranked gap before B. Its F–H subtree stays together.':phase===7?'The mrope reaches depth six, exactly its limit. The level tree places B beside C. Advance one step to add A.':phase===4?'E introduces the highest-ranked gap, before F. The level tree keeps F–H together on the right.':'The mrope extends its left edge. The level tree splits at the highest available gap in each group.';
  el('treeBack').disabled=phase===1;el('treeNext').disabled=phase===10;
 }
 el('treeBack').onclick=()=>{slider.stepDown();render()};
 el('treeNext').onclick=()=>{slider.stepUp();render()};
 slider.oninput=render;render()
})();
