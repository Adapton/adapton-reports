import {json} from 'node:stream/consumers'
import {hrtime} from 'node:process'
import assert from 'node:assert/strict'
const {Engine} = await import(process.env.TS_ENGINE!)
const clock = hrtime.bigint
const {defs, edits, hashes, levels, k, d} = await json(process.stdin) as any
type Expr = number | string | [string,Expr,Expr,Expr?]
type Lookup = (x:string) => number | undefined

function check(e:Expr, lookup:Lookup):[number,number] {
  if(typeof e==='number') return [Number(!Number.isInteger(e)),0]
  if(typeof e==='string'){
    const t=lookup(e)
    return t===undefined?[3,1]:[t,0]
  }
  const [t,x]=check(e[1],lookup), [u,y]=check(e[2],lookup)
  if(e[0]==='if'){
    const [v,z]=check(e[3]!,lookup)
    return [u===3?v:u,x+y+z+Number(t<2)+Number(u!==v && u!==3 && v!==3)]
  }
  return [Number(e[0]==='>'),x+y+Number(t===1||t===2)+Number(u===1||u===2)]
}

function fresh(){
  const env=new Map<string,number>(), out=[]
  const lookup=(x:string)=>env.get(x)
  for(const [name,e] of defs){
    const [t,errors]=check(e,lookup)
    env.set(name,t)
    out.push(100*t+errors)
  }
  return out
}

type Bucket = Record<string,number>
let g:any
const cuts:number[]=[], handles:any[]=[], roots:any[]=[], outputs:any[]=[]
function install(i:number){
  const start=cuts[i], items=defs.slice(start,cuts[i+1]), before=roots[i-1]
  handles[i]=g.thunk('step/'+start,[items,before],()=>{
    const root=before?g.get(before):null
    const cache=new Map(), pending:Bucket={}, out=[]
    function read(node:any){
      if(!node)return null
      if(!cache.has(node.name))cache.set(node.name,g.get(node))
      return cache.get(node.name)
    }
    function lookup(x:string){
      if(Object.hasOwn(pending,x))return pending[x]
      let node=root
      for(let bit=0;bit<d && node;bit++)node=read(node)[(hashes[x]>>bit)&1]
      return read(node)?.[x]
    }
    function flush(path:string,node:any,changes:Bucket):any{
      if(!Object.keys(changes).length)return node
      const old=read(node)
      let value
      if(path.length===d)value={...old,...changes}
      else{
        const parts:Bucket[]=[{},{}]
        for(const x in changes)parts[(hashes[x]>>path.length)&1][x]=changes[x]
        value=parts.map((part,b)=>flush(path+b,old?.[b]??null,part))
      }
      return g.cell('node/'+start+'/'+path,value)
    }
    for(const [name,e] of items){
      const [t,errors]=check(e,lookup)
      pending[name]=t
      out.push(t*100+errors)
    }
    return [g.cell('root/'+start,flush('',root,pending)),g.cell('out/'+start,out)]
  })
}

const samples=[]
for(const edit of [null,...edits]){
  const start=clock()
  if(!edit){
    g=new Engine()
    levels.forEach((level:number,j:number)=>{if(!j||level>=k)cuts.push(j)})
    cuts.push(defs.length)
  }else{
    defs[edit[0]]=edit[1]
    install(cuts.findIndex(x=>x>edit[0])-1)
  }
  for(let i=0;i<cuts.length-1;i++){
    if(!edit)install(i)
    ;[roots[i],outputs[i]]=g.force(handles[i])
  }
  const built=clock()
  const result=outputs.flatMap(c=>g.get(c))
  const emitted=clock()
  const expected=fresh()
  const done=clock()
  assert.deepEqual(result,expected)
  samples.push([Number(built-start),Number(emitted-built),Number(done-emitted)])
}
console.log(JSON.stringify(samples))
