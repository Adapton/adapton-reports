 // Compare the helper's actual expression entries with the history-cleared result.
 // The hollow outer let owns a generated hole, so omit that one artificial root.
 if(win.use97){
   const active=item[1][2][1],ref=lastItems37[1][2][1];
   let count=0;
   L(n5,function(id,value,acc){
     if(value[0]!==1||r(H,id,active[1]))return acc;
     const other=bi(id,ref[4]);
     if(!other||other[1][0]!==1)throw Error("missing expression");
     const live=value[1],want=other[1][1];
     for(const field of [1,2,4,6]){
       if(!XD(live[field],want[field])){
         console.log("INNER97 stale",actions.length,count,field,live[1][1][0]);
         if(field===1&&live[1][1][0]===4)console.log("INNER97 literal",JSON.stringify([live[field],want[field]]).slice(0,500));
         throw Error("stale inner expression field "+field)
       }
     }
     count++;return acc
   },active[4],0);
   rec.innerExpressions=count;
 }
