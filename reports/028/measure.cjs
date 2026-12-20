// OUT contains the wrapped js_of_ocaml programs. CHROME points at Chromium.
const {chromium}=require('playwright'),fs=require('fs'),assert=require('assert');
const tests=['reverse','sort','quad','cluster','scope-general1','scope-bespoke1','scope-general8','scope-bespoke8'];
(async()=>{
const b=await chromium.launch({executablePath:process.env.CHROME,args:['--no-sandbox']});
try{
const p=await b.newPage();
await p.route('http://localhost/**',r=>r.fulfill({status:200,contentType:'text/html',body:'<title>Benchmark</title>',headers:{'Cross-Origin-Opener-Policy':'same-origin','Cross-Origin-Embedder-Policy':'require-corp'}}))
await p.goto('http://localhost/');
assert(await p.evaluate(()=>crossOriginIsolated));
console.log(b.version())
for(const group of ['reverse','scope','sort','quad']){
 await p.addScriptTag({path:process.env.OUT+'/'+group+'.js'})
 await p.evaluate(g=>globalThis[g]=trial,group)
}
async function run(test,n,k,seed,c,mode){
 const g=test.startsWith('scope')?'scope':test==='cluster'?'quad':test
 const args=g==='sort'?['',mode,c==='fresh'?'fresh':'anchor',seed,'random',1,k,n]:['',mode,n,k,seed,c==='fresh'?c:g==='scope'?test.slice(6,-1):'inc',g==='scope'?test.slice(-1):test]
 const result=await p.evaluate(([g,args])=>{globalThis.benchArgs=args;globalThis.out=[];globalThis[g](globalThis);return out},[g,args.map(String)])
 assert.equal(result.length,mode==='time'?129:mode==='count'?774:0)
 return result
}
const smoke=process.argv[2]==='smoke'
for(const n of smoke?[10000]:[Number(process.argv[2])]){
 for(const test of (process.argv.length>3?process.argv.slice(3):tests)){
  if(!smoke&&!process.env.SINGLE&&fs.existsSync(process.env.OUT+"/"+test+n+".assigned"))continue
  const seeds=test.startsWith('scope')?[17,42,73]:[12345,12346,12347]
  for(const c of ['fresh','inc'])await run(test,10000,9,seeds[0],c,'time')
  const rows=[]
  for(const k of smoke?[9]:[7,8,9,10]){
   const row={test,n,k,seeds,times:[],counts:[]}
   for(const seed of smoke?seeds.slice(0,1):seeds)for(let rep=0;rep<(smoke?1:3);rep++){
    const pair={}
    for(const c of (seed+rep)%2?['fresh','inc']:['inc','fresh'])pair[c]=await run(test,n,k,seed,c,'time')
    row.times.push(pair)
   }
   console.log(test,n,k,Math.round(row.times[0].fresh[128]),Math.round(row.times[0].inc[128]))
   rows.push(row)
  }
  for(const row of rows)for(const seed of smoke?seeds.slice(0,1):seeds){
   row.counts.push(await run(test,n,row.k,seed,'inc','count'))
  }
  for(const row of rows){
   await run(test,n,row.k,seeds[0],'inc','check')
   if(test!=='sort')await run(test,n,row.k,seeds[0],'fresh','check')
  }
  if(!smoke)fs.writeFileSync(process.env.OUT+'/'+test+n+'.json',JSON.stringify(rows))
 }
}
}finally{await b.close()}
})()
