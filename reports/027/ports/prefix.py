"""Run after build.py. Use PORT at the Report 25 revision. Temporary driver changes only."""
import os,shutil,subprocess
from pathlib import Path
root=Path(os.getenv('BIN','.')).resolve()
build=root/'build'
exec(Path('layout.py').read_text().split('subprocess.run(')[0])
s=s.replace('fn sorted(x: &(Tree<Leaf>, u64))','fn sorted(x: &(Tree<Leaf>, u64, usize, usize))').replace('lt::chunk_stream_tree(&split_sort(x))','''let d=match x.3 {0=>lt::Demand::One,100=>lt::Demand::All,p=>lt::Demand::Fraction(p as f64 / 100.)};
    lt::chunk_stream_tree_demand(&split_sort(&(x.0.clone(),x.1)), d, x.2 as u64, x.1)''')
s=s.replace('let ids = schedule(t.n, t.seed);\n    let edits:', 'let fraction: usize=std::env::var("DEMAND").unwrap().parse().unwrap();\n    let ids = schedule(t.n, t.seed);\n    let edits:')
s=s.replace('sorted, (tree, t.k)','sorted, (tree, t.k, ranges.len(), fraction)').replace('assert_eq!(ls::peek_out_vals(&peek_thunk(root).unwrap()), oracle(i))','''{
                let v=ls::peek_out_vals(&peek_thunk(root).unwrap());
                assert!(!v.is_empty());
                if std::env::var("DEMAND").unwrap()=="100" {assert_eq!(v.len(),t.n);}
                assert_eq!(v,oracle(i)[..v.len()]);
                println!("{}",v.len());
            }''')
(build/'src/bin/prefix.rs').write_text(s)
lib=build/'src/level_tree.rs'
original=lib.read_text()
patch=Path('share.py').read_text()
try:
 exec(patch[patch.index("p=build/"):patch.index("try:")]+patch[patch.index(' p.write_text'):patch.index(' subprocess.run')].lstrip())
 for direct in [False,True]:
  subprocess.run(['cargo','build','--release','--locked','--bin','prefix']+(['--features','direct'] if direct else []),cwd=build,check=True)
  shutil.copy(build/'target/release/prefix',root/('rs-count' if direct else 'rs'))
finally:lib.write_text(original)
script=Path('replay.py').read_text()
exec(script[script.index("s=Path('../../025"):script.index("subprocess.run(['bash'")])
s=s.replace('let sort (k,t) =','''let fraction=int_of_string(Sys.getenv "DEMAND")
let demand=match fraction with 0->T.One|100->T.All|p->T.Fraction(float_of_int p/.100.)
let sort (k,t,m) =''').replace(' T.chunk_stream_tree (LT.reduce_env (get t) (k,le) None sort_leaf LT.sort_binary))',' T.chunk_stream_tree_demand (LT.reduce_env (get t) (k,le) None sort_leaf LT.sort_binary) demand m k)').replace('sort (k,tree)in','sort (k,tree,m)in')
s=s.replace('assert(!pos=n);','assert(!pos>0 && (fraction<>100 || !pos=n));Printf.printf "%d\\n" !pos;').replace('if i=0 then Printf.printf "%d,%d,%d,%d\\n" m w b h','ignore(m,w,b,h)')
s=s.replace('s.misses;s.puts;', 's.misses;s.gets;s.puts;')
subprocess.run(['bash','-ec',s+'\ncp bench "$BIN/ml";cp instrumented "$BIN/ml-count"'],env=dict(os.environ,BIN=str(root)),check=True)
