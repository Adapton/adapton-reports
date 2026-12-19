// Independently change risky in the compiled Hazel robot. Replay the original trajectory.
const fs=require('fs'),vm=require('vm'),assert=require('assert');
const src=fs.readFileSync(process.argv[2],'utf8'),base=require(require('path').resolve(process.argv[2]));
const log=fs.readFileSync("bfs.txt","utf8").split('\n');
const changed=new Map(log.filter(x=>/^\d+ /.test(x)).map(x=>[+x.split(' ')[0],+x.split('/').pop()]));
const rows=fs.readFileSync('snapshots.txt','utf8').trim().split('\n');
const ctx={performance,module:{},guard:(c,r)=>g.cells[r*14+c]!==0&&g.rocks.some(b=>!b.falling&&b.wob<0&&b.c===c&&b.r===r-1),record:x=>next=x};
const key='risky$807 = def$801,';
assert(src.includes(key));
vm.runInNewContext(src.replace(key,'risky$807 = args=>def$801(args)||guard(args[2],args[3]),').replace('x$940 = let$939,','x$940 = record(let$939),'),ctx);
let g,i=0,next,changes=0;
for(let seed=12345;seed<12361;seed++){
 g=base.start(seed);
 for(let t=0;t<1800&&!g.over&&g.level===0;t++){
  const a=base.robot(g);
  if(rows[i]?.startsWith(seed+' '+t+' ')){
   next=undefined;const b=ctx.module.exports.robot(g);
   const target=changed.get(i)??+rows[i].split(' ')[3];
   assert.strictEqual(next,target,'row '+i);
   if(a.dir!==b.dir||a.flash!==b.flash||a.blast!==b.blast){
    changes++;console.log(i,seed,t,a.dir,b.dir);
   }
   i++;
  }
  g=base.step(g,a.dir,a.flash,a.blast);
 }
}
assert.strictEqual(i,rows.length);
console.log(i,'checked',changes,'changed choices');
