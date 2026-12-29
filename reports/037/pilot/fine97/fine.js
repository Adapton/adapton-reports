// Restricted to the fixed single-helper arithmetic trace in sweep97/build.py.
// Only type repairs and startup finish every let in both checker passes.
var inner97=null;
function init97(state){
 const passes=[[],[]],roots=[];let root;const size=globalThis.size97,focus=size>>1;
 let index,stats;
 const label=(pass,s)=>awU(state.prefix,"inner97-"+pass+"-"+s);
 const producers=[new Map(),new Map()];
 function compute(pass,k){
   const slots=passes[pass],slot=slots[k];
   const g=k?slots[k-1].cv[1][6]:slot.start;
   const term=a$f(slot.input,aRc);
   const outer=activeReads37;
   activeReads37=function(n){
     const origin=producers[pass].get(n);
     if(origin&&origin.k<k){a$f(origin.cell,aRc);stats.reads++}
     else outer(n)
   };
   let cv;
   try{cv=slot.run(g,0,0,slot.pattern,term,bD)}finally{activeReads37=outer}
   stats.checked++;
   const binding=cv[1][6][2][1];
   if(binding[0]!==0||cv[1][6][3]!==g[3]+1)throw Error("expected one variable");
   const key=binding[1][1];
   if(!slot.out){
     if(producers[pass].has(key))throw Error("shadowed name");
     slot.out=bRd(label(pass,"out"+k),binding);
     producers[pass].set(key,{k,cell:slot.out})
   }else if(!XD(slot.cv[1][6][2][1],binding)){
     bRe(slot.out,binding);stats.changed++
   }
   slot.ctx=g;slot.term=term;slot.cv=cv;
   return 0
 }
 // Only used when the enclosing checker has to finish a changed type.
 // Reconnect cached binding-local context tails to the current prefix.
 function rebase(slot,g){
   const cache=new Map([[slot.ctx,g],[slot.ctx[2],g[2]]]);
   function replace(x){
     if(!Array.isArray(x))return x;
     if(cache.has(x))return cache.get(x);
     let out=x;
     cache.set(x,x);
     for(let j=1;j<x.length;j++){
       const next=replace(x[j]);
       if(next!==x[j]){if(out===x)out=x.slice();out[j]=next}
     }
     cache.set(x,out);return out
   }
   const old=slot.cv;
   slot.cv=[0,replace(old[1]),L(n5,function(id,v,a){return mp([0,id,0],replace(v),a)},old[2],bD)];
   slot.ctx=g;stats.rebased++
 }
 function tree(pass,lo,hi){
   const slots=passes[pass];
   if(hi-lo===1)return slots[lo].leaf;
   const mid=(lo+hi)>>1,l=tree(pass,lo,mid),r=tree(pass,mid,hi);
   return bRf(label(pass,"join"+mid),function(_){stats.joins++;aw0(l);aw0(r);return 0},0)
 }
 // Build an index of the immutable array paths that share the edited literal.
 // Each new snapshot gets its own changed ancestors. Unchanged siblings share.
 function prepare(it){
   const needle=passes[1][focus].term;
   const memo=new WeakMap();
   const leaf={};
   function index(x){
     if(!Array.isArray(x))return null;
     if(memo.has(x))return memo.get(x);
     memo.set(x,null);
     if(x===needle || (x.length===3&&Array.isArray(x[1])&&x[1][0]===4&&XD(x[2],needle[2])&&XD(x[1],needle[1]))){memo.set(x,leaf);return leaf;}
     const edits=[];
     for(let j=1;j<x.length;j++){
       const sub=index(x[j]);if(sub)edits.push([j,sub])
     }
     const plan=edits.length?{x,edits}:null;
     memo.set(x,plan);
     return plan
   }
   const elab=index(it[11]),updates=[];
   L(n5,function(id,v,_){const p=index(v);if(p)updates.push([id,p]);return 0},it[4],0);
   if(!elab||!updates.length)throw Error("no indexed literal "+!!elab+" "+updates.length);
   return (old,node,term)=>{
     const cache=new Map([[leaf,term]]);
     function apply(p){
       if(cache.has(p))return cache.get(p);
       const out=p.x.slice();cache.set(p,out);
       for(const [j,child] of p.edits)out[j]=apply(child);
       return out
     }
     const result=old.slice();
     result[2]=node;result[11]=apply(elab);
     for(const [id,p] of updates)result[4]=mp([0,id,0],apply(p),result[4]);
     stats.copied=cache.size-1;stats.entries=updates.length;
     return result
   }
 }
 let update;
 return {
  repair(old,node,ctx){
    if(!update||ctx!==old[3])return null;
    let t=node[1][2][1][1];
    for(let k=0;k<focus;k++)t=t[1][3];
    const x=t[1][2],v=passes[1][focus].term;
    if(X(x)!==X(v)||x[1][0]!==4||x[1][1][0]!==0||v[1][1][0]!==0)return null;
    bRe(passes[0][focus].input,x);bRe(passes[1][focus].input,x);aw0(root);
    if(stats.changed)throw Error("digit changed context");
    const result=update(old,node,x);
    if(sites37)console.log("INNER97 digit",JSON.stringify(stats));
    return result
  },
  begin(){index=0;stats=state.stats.inner={reads:0,rebased:0,checked:0,changed:0,joins:0,finished:0}},
  binding(g,d,e,i,u,es){
    if(index++===0)return es(g,0,0,d,e,i);
    const k=(index-2)%size,pass=index>size+1?1:0,slots=passes[pass],name=s=>label(pass,s);
    if(index>2*size+1)throw Error("inner97 unsupported layout");
    let slot=slots[k];
    if(!slot){
      slot=slots[k]={pattern:d,start:g,run:es,input:bRd(name("input"+k),e)};
      slot.leaf=bRf(name("binding"+k),function(pos){return compute(pass,pos)},k);
      aw0(slot.leaf);
      if(k===size-1){
        roots[pass]=tree(pass,0,size);
        if(pass===1){
          root=bRf(name("both"),function(_){aw0(roots[0]);aw0(roots[1]);return 0},0);
          aw0(root)
        }
      }
    }else if(k===focus&&pass===0){
      bRe(slot.input,e);
      bRe(passes[1][k].input,e);
      aw0(root)
    }
    if(k>focus&&g!==slot.ctx)rebase(slot,g);
    const cv=slot.cv;
    if(sites37&&(!XD(d,slot.pattern)||!XD(e,slot.term)||!XD(g,slot.ctx)))
      throw Error("inner97 invalid reuse at "+k+" step "+index+" pattern "+XD(d,slot.pattern)+" term "+XD(e,slot.term)+" ctx "+XD(g,slot.ctx));
    stats.finished++;
    return [0,cv[1],L(n5,function(id,value,acc){return mp([0,id,0],value,acc)},cv[2],i)]
  },
  end(it){if(!update)update=prepare(it);if(index!==2*size+1)throw Error("inner97 wrong size "+index);if(sites37)console.log("INNER97",JSON.stringify(stats))}
 }
}
