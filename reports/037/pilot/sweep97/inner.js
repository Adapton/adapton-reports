// Restricted to the fixed single-helper arithmetic trace in sweep97/build.py.
// The enclosing checker still visits and finishes each let in both passes.
var inner97=null;
function init97(state){
 const passes=[[],[]],roots=[];let root;const size=globalThis.size97,focus=size>>1;
 let index,stats;
 const label=(pass,s)=>awU(state.prefix,"inner97-"+pass+"-"+s);
 function compute(pass,k){
   const slots=passes[pass];
   const slot=slots[k];
   const g=k?a$f(slots[k-1].out,aRc):slot.start;
   const term=a$f(slot.input,aRc);
   const cv=slot.run(g,0,0,slot.pattern,term,bD);
   stats.checked++;
   if(!slot.out)slot.out=bRd(label(pass,"out"+k),cv[1][6]);
   else if(!XD(slot.cv[1][6],cv[1][6])){
     bRe(slot.out,cv[1][6]);stats.changed++
   }
   slot.ctx=g;slot.term=term;
   slot.cv=cv;
   return 0
 }
 function tree(pass,lo,hi){
   const slots=passes[pass];
   if(hi-lo===1)return slots[lo].leaf;
   const mid=(lo+hi)>>1,l=tree(pass,lo,mid),r=tree(pass,mid,hi);
   return bRf(label(pass,"join"+mid),function(_){stats.joins++;aw0(l);aw0(r);return 0},0)
 }
 return {
  begin(){index=0;stats=state.stats.inner={checked:0,changed:0,joins:0,finished:0}},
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
    const cv=slot.cv;
    if(sites37&&(!XD(d,slot.pattern)||!XD(e,slot.term)||!XD(g,slot.ctx)))
      throw Error("inner97 invalid reuse at "+k+" step "+index+" pattern "+XD(d,slot.pattern)+" term "+XD(e,slot.term)+" ctx "+XD(g,slot.ctx));
    stats.finished++;
    return [0,cv[1],L(n5,function(id,value,acc){return mp([0,id,0],value,acc)},cv[2],i)]
  },
  end(){if(index!==2*size+1)throw Error("inner97 wrong size "+index);if(sites37)console.log("INNER97",JSON.stringify(stats))}
 }
}
