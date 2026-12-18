"""Run one WASI instance per policy, schedule and fan-out with moc 2.3.1."""
import hashlib, json, subprocess, sys, tempfile
from pathlib import Path
import wasmtime as wasm

here = Path(__file__).resolve().parent
src = Path(sys.argv[1]).read_text()
start = src.index('            if (not logging) {',src.index('    func unlink('))
end = src.index('            edgeEvent("removeEdge"',start)
# All variants keep the same readerStats and history path.
lazy = src[:start] + src[end:]
batch = src[:start]+'''            if (not logging) {
              let s = slot(e.dst.0);
              s.dead += 1;
              if (s.dead >= 8 and s.dead >= s.active) {
                var live : List<Edge<V>> = null;
                var tail = s.readers;
                label clean loop {
                  switch tail {
                    case null break clean;
                    case (?(r,next)) { if (r.live) live := ?(r,live); tail := next }
                  }
                };
                s.readers := reverse(live);
                s.dead := 0
              }
            };
'''.replace('s.dead += 1;', 's.dead += 1; s.active -= 1;')+src[end:]
batch=batch.replace('var readers : List<Edge<V>>','var active : Nat; var dead : Nat; var readers : List<Edge<V>>').replace('var readers=null','var active=0; var dead=0; var readers=null').replace('s.readers := ?(e,s.readers);','s.readers := ?(e,s.readers); s.active += 1;').replace('s.readers := reverse(live);','s.readers := reverse(live); s.dead := 0;')
engine=wasm.Engine()
linker=wasm.Linker(engine)
linker.define_wasi()
result={}
for policy,lib in [('deferred',lazy),('immediate',src),('batch',batch)]:
    for width in [1,8,32]:
        for mode in range(3):
            key=f'{mode}-{width}'
            with tempfile.TemporaryDirectory() as tmp:
                d=Path(tmp)
                (d/'lib.mo').write_text(lib)
                (d/'Trial.mo').write_text((here/'Trial.mo').read_text()+f'trial({width},{mode},false); trial({width},{mode},true);')
                subprocess.run(['moc','-wasi-system-api','-o','trial.wasm','Trial.mo'],cwd=d,check=True)
                mod=wasm.Module.from_file(engine,d/'trial.wasm')
                with wasm.Store(engine) as store:
                    cfg=wasm.WasiConfig()
                    cfg.stdout_file=str(d/'log')
                    cfg.inherit_stderr()
                    store.set_wasi(cfg)
                    linker.instantiate(store,mod).exports(store)['_start'](store)
                lines=(d/'log').read_text().splitlines()
                rows=[list(map(int,l.replace('_','').split()[1:])) for l in lines if l.startswith('P ')]
                events=[l for l in lines if l.startswith('#')]
                assert len(events)>100 and [r[0] for r in rows]==[0,1,8,32,128,512]
                digest=hashlib.sha256(('\n'.join(events)+'\n').encode()).hexdigest()
                entry=result.setdefault(key,dict(records=len(events),sha256=digest))
                assert entry['sha256']==digest
                entry[policy]=rows
                print(key,policy,rows[-1],len(events),flush=True)
(here/'data.json').write_text(json.dumps(result,indent=2)+'\n')
