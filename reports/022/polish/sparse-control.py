"""Positive sparse rows. Run after scale-products.py with PORT set."""
from sweep import *
import tempfile
s=Path('scaled.ml').read_text()
s=s[:s.index('let fresh ()=')]+"""let fresh ()=
 let ar,ac=if side="A"then !omit else(-1,-1)in
 let br,bc=if side="B"then !omit else(-1,-1)in
 let scratch=Array.make n 0 and ids=Array.make (degree*degree) 0 in
 let out=Array.mapi(fun r row->
 let used=ref 0 in
 Array.iter(fun(v,x)->if r<>ar || v<>ac then
  Array.iter(fun(c,y)->if v<>br||c<>bc then(
    if scratch.(c)=0 then(ids.(!used)<-c;incr used);
    scratch.(c)<-scratch.(c)+x*y))b.(v))row;
 let cols=Array.sub ids 0 !used in Array.sort Int.compare cols;
 let z=Array.make (2 * !used) 0 in
 Array.iteri(fun j c->z.(2*j)<-c;z.(2*j+1)<-scratch.(c);scratch.(c)<-0)cols;z)a in Leaf(0,0,out)
"""+s[s.index('let reference='):]
def run(arg):
 n,side,seed=arg
 cmd=[d+'/fast',str(seed),'sparse','4',side,'fresh']
 if check:
  subprocess.check_output(cmd+['check',str(n)])
  return
 return curve([[int(l.split()[0])for l in subprocess.check_output(cmd+['time',str(n)],text=True).splitlines()]for _ in range(3)])
with tempfile.TemporaryDirectory() as d:
 Path(d,'fast.ml').write_text(s)
 subprocess.run(['bash','-ec','''cp "$PORT"/{siphash,symbol,proj,history,engine}.ml .
 sed -i '/^let set_signaled/i let signals=ref 0' engine.ml
 ocamlopt -I +unix unix.cmxa siphash.ml symbol.ml proj.ml history.ml engine.ml fast.ml -o fast'''],cwd=d,check=True)
 groups=[(n,b)for n in (512,1024,2048,4096)for b in 'AB']
 args=[(n,b,i)for n,b in groups for i in range(12345,12348)]
 for check in (False,True):
  with ThreadPoolExecutor(3 if check else 6) as pool:res=list(pool.map(run,args))
  if not check:
   rows=[]
   for i,(n,b) in enumerate(groups):
    samples=res[i*3:i*3+3]
    rows.append(dict(n=n,side=b,us=curve(samples),bySeed=samples))
   Path('sparse-control.json').write_text(json.dumps(rows)+'\n')
