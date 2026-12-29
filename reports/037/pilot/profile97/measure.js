 const timings=[];let seq=1000,checksum=0;
 const batch=200;
 function measure(mode){
   const p={submit:0,check:0,query:0},split=mode==='split';
   handle.instrument(split?p:null);
   const t=clock();
   for(let j=0;j<batch;j++){
     seq++;
     if(mode==='deep'||mode==='shallow'){
       checksum+=handle.isolated([0,num(seq),rhs[focus][2]],mode==='shallow');continue
     }
     const snap=edit(seq),q=split?clock():0;
     const entry=snap.expr(id);
     if(entry[1][1][1][1][1]!==seq||!resolve(snap,tail,'focus'))throw Error('point');
     checksum+=snap.copied();
     if(split)p.query+=clock()-q
   }
   const total=(clock()-t)/batch;
   handle.instrument(null);
   return split?{total,submit:p.submit/batch,checker:p.check/batch,query:p.query/batch,residual:total-(p.submit+p.check+p.query)/batch}:total
 }
 const modes=['point','split','deep','shallow'];
 for(let round=0;round<=8;round++){
   const r={};
   for(let j=0;j<4;j++){const m=modes[(round+j)%4];r[m]=measure(m)}
   if(round)timings.push(r)
 }
 verify(first,12);verify(later,123);
 return {n,startup,copies,audit,batch,timings,checksum,seq}
}
