// Run with node capture.js path/to/dig/compiled.js > snapshots.txt
const fs=require('fs'),vm=require('vm');
const key='gs$938 = let$935, (let$939 = (spread$864)([g$867, dz$886, gs$938, gs$938, null, false]),';
const src=fs.readFileSync(process.argv[2],'utf8');
if(src.split(key).length!==2) throw Error('Expected the pinned Hazel build');
const ctx={performance,module:{},capture:(risk,gs,next)=>{
 const goals=new Set();
 for(;gs;gs=gs.t) goals.add(gs.h);
 const mask=g.cells.map((v,i)=>{
   if(risk(i))return '#';
   const support=v!==0&&g.rocks.some(b=>!b.falling&&b.wob<0&&b.c===i%14&&b.r===Math.floor(i/14)-1);
   return goals.has(i)?(support?'G':'g'):(support?'s':'.');
 });
 console.log(seed,t,g.py*14+g.px,next,mask.join(''));
}};
vm.runInNewContext(src.replace(key,key+' capture(i=>risky$807([g$867,dz$886,i%14,Math.floor(i/14)]),gs$938,let$939),'),ctx);
const h=ctx.module.exports,original=require(require('path').resolve(process.argv[2]));
let seed,t,g;
for(seed=12345;seed<12361;seed++){
 g=h.start(seed);
 for(t=0;t<1800&&!g.over&&g.level===0;t++){
  const c=h.robot(g);
  if(JSON.stringify(c)!==JSON.stringify(original.robot(g)))throw Error('instrumentation changed choice');
  g=h.step(g,c.dir,c.flash,c.blast);
 }
}
