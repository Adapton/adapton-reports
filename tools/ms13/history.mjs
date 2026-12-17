import {readFileSync} from 'node:fs';
import {pathToFileURL} from 'node:url';
import {createHash} from 'node:crypto';
import assert from 'node:assert/strict';
const {Engine} = await import(pathToFileURL(process.argv[2]+'/dist/index.js'));
const [before,after] = JSON.parse(readFileSync(0,'utf8')).map(src=>{
  const code = src.slice(src.indexOf('function merge('),src.indexOf('function plain('))
    .replace('new Engine()', 'new Engine({history:true})')
    .replace('return rows;', 'return [rows,g.history()];');
  return Function('Engine', '"use strict";'+code+';return run;')(Engine);
});
const hash = x=>createHash('sha256').update(JSON.stringify(x)).digest('hex');
for(const n of [4096,8192,16384,32768]) for(let seed=11;seed<=15;seed++){
  let state=seed;
  const xs=Array.from({length:n/256},()=>Array.from({length:256},()=>state=state*48271%2147483647));
  const edits=Array.from({length:16},(_,i)=>{
    const p=(11+37*i)%xs.length;
    return [p,[-i-1,...xs[p].slice(1)]];
  });
  for(const cap of [256,Math.floor(n/10),n]){
    const [rows,h]=before(xs,edits,cap), [other,changed]=after(xs,edits,cap);
    assert.equal(rows.length,17);
    assert.deepStrictEqual(rows,other);
    assert.deepStrictEqual(h,changed);
    assert.deepStrictEqual(new Set(h.edges.map(e=>e.edge.status)),new Set(['aligned','signaled']));
    const counts = ['events','nodes','edges'].map(k=>h[k].length);
    assert.ok(counts.every(n=>n>0));
    console.log(JSON.stringify(['ts',n,seed,cap,rows.length,...counts,hash(h),hash(changed)]));
  }
}
