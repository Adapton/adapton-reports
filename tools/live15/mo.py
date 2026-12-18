import hashlib,sys,subprocess,time,tempfile
from pathlib import Path
import wasmtime as wasm

src=Path(sys.argv[1]).read_text()
bench=Path(sys.argv[2]).read_text()
tc=sys.argv[-1]=='type'
census='''
    public func census() : (Nat,Nat,Nat) {
      var n=0; var live=0; var dead=0;
      for (b in buckets.vals()) {
        var rest=b;
        label outer loop {
          switch rest {
            case null break outer;
            case (?(s,more)) {
              rest:=more;
              switch (s.node) {case null {}; case _ {n+=1}};
              var es=s.readers;
              label inner loop {
                switch es {
                  case null break inner;
                  case (?(e,next)) {
                    es:=next; assert(e.src.0 != "");
                    if(e.live) live+=1 else dead+=1
                  }
                }
              }
            }
          }
        }
      };
      (n,live,dead)
    };
'''
s='import A "lib"; import P "mo:⛔";\ntype Block = [Int];\n'
s+=bench[bench.index('  func min'):bench.index('  func run')]
s+='let tc='+str(tc).lower()+';\n'
s+='''
let g = A.Engine<Block>(func(a,b) = a == b,func _ = "",null);
let xs=P.Array_init<Int>(8,0);
let c=P.Array_tabulate<Text>(8,func i {
  if(not tc) xs[i]:=10+i;
  g.cell("x"#debug_show(i),[xs[i]])
});
func build(i:Nat):Text {
  if(i >= 8) return c[i-8];
  let a=build(i*2); let b=build(i*2+1);
  func read(x:Text):Block { if(i >= 4) g.get(x) else g.force(x) };
  g.thunk("t"#debug_show(i),"key",func():Block {
    let x=read(a); let y=read(b);
    if(tc){if(x==y) x else [2]} else merge(x,y,8)
  })
};
let root=build(1);
var i=0;
while(i <= 10000){
  let p=if(i==0) 0 else ((i-1)/2)%8;
  if(i > 0) xs[p]:=if(i%2==1) 1 else if(tc) 0 else p+10;
  if(i > 0){P.debugPrint("T");g.put(c[p],[xs[p]])};
  let got=g.force(root);
  if(i > 0) P.debugPrint("E");
  let want:Block=if(tc){if(i%2==1) [2] else [0]} else sort(P.Array_tabulate<Int>(8,func j=xs[j]));
  assert(got==want);
  if(i==0 or i==1 or i==10 or i==100 or i==1000 or i==10000){
    let (n,e,d)=g.census();
    P.debugPrint("C "#debug_show(i)#" "#debug_show(n)#" "#debug_show(e)#" "#debug_show(d)#" "#debug_show(P.rts_heap_size())#" "#debug_show(P.rts_total_allocation())#" -1")
  };
  i+=1
}
'''
if '--fixed' in sys.argv:s=s.replace('((i-1)/2)%8','0')
history='--history' in sys.argv
if history:
    s=s.replace('func _ = "",null','func x = debug_show(x),?emit').replace('let g =','func emit(k:A.Part,x:Text) { P.debugPrint(debug_show(k)#x) };\nlet g =')
    s=s.replace('i <= 10000','i <= 32').replace('if(i==0 or','if(false and (i==0 or').replace('i==10000){','i==10000)){')
    digest=hashlib.sha256()
    count=0
with tempfile.TemporaryDirectory() as d:
    p=Path(d)
    (p/'lib.mo').write_text(src.replace('    func slot(',census+'    func slot('))
    (p/'Main.mo').write_text(s)
    subprocess.run(['moc','-wasi-system-api','-o','main.wasm','Main.mo'],cwd=d,check=True)
    engine=wasm.Engine()
    linker=wasm.Linker(engine)
    linker.define_wasi()
    module=wasm.Module.from_file(engine,p/'main.wasm')
    rows=[]
    def output(data):
        global start,count
        now=time.perf_counter_ns()
        for line in data.splitlines():
            if line.startswith(b'#'):
                digest.update(line+b'\n');count+=1
            elif line==b'T':start=now
            elif line==b'E':rows.append('T '+str(now-start))
            elif line:rows.append(line.decode())
        return len(data)
    with wasm.Store(engine) as store:
        cfg=wasm.WasiConfig()
        if history:cfg.stdout_file=str(p/"history.txt")
        else:cfg.stdout_custom=output
        cfg.inherit_stderr()
        store.set_wasi(cfg)
        linker.instantiate(store,module).exports(store)['_start'](store)
    if history:
        output((p/"history.txt").read_bytes())
        assert count>100
        print(count,digest.hexdigest())
    else:print(*rows,sep='\n')
