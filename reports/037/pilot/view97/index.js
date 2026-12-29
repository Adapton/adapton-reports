   const elab=index(it[11]),updates=new Map();
   L(n5,function(id,v,_){const p=index(v);if(p)updates.set(id,p);return 0},it[4],0);
   if(!elab||!updates.has(X(needle)))throw Error("incomplete literal index");
   const lookup=id=>bi(id,it[4])[1];
   return term=>{
     const cache=new Map([[leaf,term]]);
     function apply(p){
       if(cache.has(p))return cache.get(p);
       const out=p.x.slice();cache.set(p,out);
       for(const [j,child] of p.edits)out[j]=apply(child);
       return out
     }
     return {
       expr(id){const p=updates.get(id);return p?apply(p):lookup(id)},
       context(id){return lookup(id)[1][4]},
       copied(){return cache.size-1},
       all(){
         let map=it[4];
         for(const [id,p] of updates)map=mp([0,id,0],apply(p),map);
         return {map,elab:apply(elab),entries:updates.size}
       }
     }
   }
 }
