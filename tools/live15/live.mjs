import { readFileSync } from "node:fs";
import { deepStrictEqual } from "node:assert";

function merge(a,b,k) {
  const n = Math.min(k,a.length+b.length);
  const result = new Array(n);
  let i=0, j=0;
  for (let h=0;h<n;h++)
    result[h]=j===b.length || (i<a.length && a[i]<=b[j]) ? a[i++] : b[j++];
  return result;
}
const {Engine}=await import(process.argv[2]);
const tc=process.argv[3]==='type',g=new Engine();
const xs=Array.from({length:8},(_,i)=>tc?0:10+i);
const cells=xs.map((x,i)=>g.cell('x'+i,[x]));
function build(i){
  if(i>=8)return cells[i-8];
  const a=build(2*i),b=build(2*i+1);
  const read=t=>i>=4?g.get(t):g.force(t);
  return g.thunk('t'+i,[a,b],()=>{
    const x=read(a),y=read(b);
    return tc?(x[0]===y[0]?x:[2]):merge(x,y,8);
  });
}
const root=build(1),ns=process.hrtime.bigint;
for(let i=0;i<=10000;i++){
  const p=((i-1)>>1)&7;
  if(i)xs[p]=i%2?1:tc?0:p+10;
  const start=ns();
  if(i)g.put(cells[p],[xs[p]]);
  const out=g.force(root),elapsed=Number(ns()-start);
  deepStrictEqual(out,tc?[xs.includes(1)?2:0]:xs.slice().sort((a,b)=>a-b));
  if(i)console.log('T',elapsed);
  if([0,1,10,100,1000,10000].includes(i)){
    global.gc();
    for(const set of g.incoming.values()) for(const e of set) if(e.source[0]==="Here")throw Error("Here edge");
    console.log('C',i,g.nodes.size,[...g.incoming.values()].reduce((n,s)=>n+s.size,0),0,process.memoryUsage().heapUsed,-1,-1);
  }
}
