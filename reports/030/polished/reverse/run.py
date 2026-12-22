from pathlib import Path
import hashlib, json, subprocess, sys
here=Path(__file__).resolve().parent
src=here.parents[2]/'022/study/reverse.ml'
assert hashlib.sha256(src.read_bytes()).hexdigest()=='cb09aa95df6b1aa8e9bc130cbeff41ed8ba3dfe73d7db77afc08805c9d1b4987'
if len(sys.argv)==1:
    s=src.read_text().split('let ()=')[0]
    s=s.replace('let trial mode',(here/'peer.ml').read_text()+'\nlet trial mode')
    s=s.replace('if inc then incremental else plain','if Sys.argv.(5)="peer" then peer else if inc then incremental else plain')
    Path('ml/tools/polished/reversal.ml').write_text(s+"""
let () =
  let arg i=int_of_string Sys.argv.(i) in
  trial Sys.argv.(1) (arg 2) 10 (arg 3) (arg 4) (Sys.argv.(5)="adapton")
""")
    sys.exit()
clients=['fresh','adapton','peer']
for n in [10000,50000]:
    for seed in [12345,12346,12347]:
        def run(mode,c,i):
            return subprocess.check_output([sys.argv[1],mode,str(n),str(seed),str(i),c],text=True)
        for c in clients: run('check',c,0)
        for i in range(3):
            for c in clients[i:]+clients[:i]:
                values=list(map(int,run('time',c,i).split(',')[7:]))
                assert len(values)==129 and sorted(values)==values
                print('SCOPE',json.dumps(['reverse',n,0,seed,i,c,values],separators=(',',':')),flush=True)
