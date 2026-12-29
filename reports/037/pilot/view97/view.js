globalThis.view97=function(n){
 const [settings,probes,node]=globalThis.__latest37;
 beP[1]=0;globalThis.__lane37=1;globalThis.__shared37=false;globalThis.__fast37=true;
 b0e(settings,probes,node);
 const base=lastItems37[1][2][1],ctx=base[3],focus=n>>1;
 const sample=base[2][1][2][1][1],reader=sample[1][3][1][3][1][3][1][2];
 const name=k=>k===focus?'focus':'u'+k;
 const num=k=>[4,[0,k]];
 const end=ak([15,name(n-1)]),rhs=[];
 let spine=end;
 for(let k=n-1;k>=0;k--){
   let expr=k===0||k===focus?num(1):[15,name(k-1)];
   if(k===focus+1){
     expr=reader[1].slice();
     for(let j=1;j<expr.length;j++)if(Array.isArray(expr[j])&&expr[j][1]?.[0]===15)
       expr[j]=ak([15,expr[j][1][1]==='focus'?'focus':name(focus-1)])
   }
   rhs[k]=ak(expr);
   spine=ak([16,ak([6,name(k)]),rhs[k],spine])
 }
 const pack=t=>[0,[16,base[2][1][1],[0,[32,t],base[2][1][2][2]],base[2][1][3]],base[2][2]];
 const input=pack(spine);
 const clock=()=>performance.now();
 const state={prefix:aRa('views97'),stats:{}};
 globalThis.size97=n;fm[1]=cS9(0);G2[1]=cS$(0);aaM[1]=[0];Nx[1]=0;
 activeReads37=()=>{};
 let start=clock();
 const handle=inner97=init97(state);
 handle.begin();
 const initial=c_B(settings,[0,probes],ctx,input);
 handle.end(initial);inner97=null;
 const id=X(rhs[focus]),tail=X(end);
 const edit=k=>{handle.begin();return handle.direct([0,num(k),rhs[focus][2]])};

 const uid=X(spine), scope=bi(tail,initial[4])[1][1][4];
 // Local binders in this generated helper are unique and have no nested scopes.
 const names=new Map();
 for(let p=scope[2],rank=scope[3];rank>ctx[3];p=p[2],rank--){
   const v=p[1][1];if(names.has(v[1]))throw Error('shadow');names.set(v[1],{v,rank})
 }
 const startup=clock()-start;
 const resolve=(view,site,key)=>{
   const saved=names.get(key),here=view.context(site);
   if(saved&&here[3]>=saved.rank)return saved.v;
   return Bg(here,key)?.[1]
 };
 function verify(snap,k){
   const prefix=[];let changed=spine;
   for(let j=0;j<focus;j++){prefix.push(changed);changed=changed[1][3]}
   const literal=[0,num(k),rhs[focus][2]];
   let part=[0,[16,changed[1][1],literal,changed[1][3]],changed[2]];
   while(prefix.length){const prev=prefix.pop();part=[0,[16,prev[1][1],prev[1][2],part],prev[2]]}
   const ref=c_B(settings,[0,probes],ctx,pack(part));
   const material=snap.all();
   const seen=new WeakMap();
   function eq(a,b,label){
     const stack=[[a,b]];
     while(stack.length){
       const [x,y]=stack.pop();
       if(x===y||(initial[12]&&ref[12]&&x===initial[12][1]&&y===ref[12][1]))continue;
       if(!Array.isArray(x)||!Array.isArray(y)){
         if(!XD(x,y))throw Error('mismatch '+label);continue
       }
       if(x.length!==y.length)throw Error('length '+label);
       if(seen.get(x)===y)continue;
       seen.set(x,y);for(let j=0;j<x.length;j++)stack.push([x[j],y[j]])
     }
   }
   eq(material.elab,ref[11],'whole elaboration');
   let count=0,total=0;
   L(n5,function(key,v,acc){
     total++;const val=bi(key,material.map);
     if(!val||val[1][0]!==v[0])throw Error('missing entry');
     if(v[0]===1&&key!==ref[1]){
       count++;
       const actual=snap.expr(key);
       for(const j of [1,2,4,6])eq(actual[1][j],v[1][j],'expr '+j);
       eq(snap.context(key),v[1][4],'scope');
       if(val[1]!==actual)throw Error('inconsistent map')
     }
     return acc
   },ref[4],0);
   if(total!==L(n5,function(key,v,count){return count+1},material.map,0))throw Error('extra entries');
   for(const site of [id,tail,uid,X(rhs[focus+1])]){
     for(const key of ['focus','u0','absent',name(n-1)]){
       const exp=bi(site,ref[4])[1][1];
       eq(resolve(snap,site,key),Bg(exp[4],key)?.[1],'lookup')
     }
   }
   for(const j of [5,6,7])eq(initial[j],ref[j],'diagnostics or exports');
   if(count!==2*n+4)throw Error('unexpected expression count '+count);
   return {count,total,entries:material.entries,fullCopies:snap.copied()}
 }
 const first=edit(12),later=edit(123);
 const point=first.expr(id),copies=first.copied();
 const audit=verify(first,12);
 verify(later,123);
 if(first.expr(id)!==point)throw Error('unstable snapshot');
 const timings=[];
 let seq=1000,checksum=0;
 const demand=(mode,batch)=>{
   let out;const t=clock();
   for(let j=0;j<batch;j++){
     const snap=edit(++seq);
     const entry=snap.expr(id);
     if(entry[1][1][1][1][1]!==seq)throw Error('wrong digit');
     if(mode==='point')out=resolve(snap,tail,'focus');
     if(mode==='linear')out=Bg(snap.context(tail),'focus')[1];
     if(mode==='parent')out=snap.expr(uid);
     if(mode==='material')out=snap.all();
     if(!out)throw Error('empty answer');
     checksum+=snap.copied()
   }
   return (clock()-t)/batch
 };
 const modes=['point','linear','parent','material'];
 for(let round=0;round<=8;round++){
   const sample={};
   for(let j=0;j<4;j++){
     const mode=modes[(round+j)%4];
     sample[mode]=demand(mode,mode==='material'?Math.max(2,Math.floor(1000/n)):mode==='parent'?Math.max(5,Math.floor(2000/n)):100)
   }
   if(round)timings.push(sample)
 }
 if(first.expr(id)!==point||later.expr(id)[1][1][1][1][1]!==123)throw Error('history lost');
 return {n,startup,copies,audit,timings,checksum,seq}
}
