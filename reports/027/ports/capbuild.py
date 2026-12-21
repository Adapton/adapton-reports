"""Run after build.py with PORT at the Report 25 revision. See caps.py for policy codes."""
import os,shutil,subprocess
from pathlib import Path
root=Path(os.getenv('BIN','.')).resolve()
build=root/'build'
exec(Path('layout.py').read_text().split('subprocess.run(')[0])
s=s.replace('fn sorted(x: &(Tree<Leaf>, u64))','fn sorted(x: &(Tree<Leaf>, u64, usize, usize))').replace('lt::chunk_stream_tree(&split_sort(x))','''if x.3>300 {return lt::limited_prefix(&split_sort(&(x.0.clone(),x.1)),(x.2*(x.3%100)+99)/100,x.1+(x.3/100-2) as u64)}
    if x.3>200 {return lt::sized_prefix(&split_sort(&(x.0.clone(),x.1)),(x.2*(x.3-200)+99)/100)}
    if x.3>100 {return lt::through_rank(&split_sort(&(x.0.clone(),x.1)),(x.2*(x.3-100)+99)/100)}
    let d=match x.3 {0=>lt::Demand::One,100=>lt::Demand::All,p=>lt::Demand::Fraction(p as f64 / 100.)};
    lt::chunk_stream_tree_demand(&split_sort(&(x.0.clone(),x.1)), d, x.2 as u64, x.1)''')
s=s.replace('let ids = schedule(t.n, t.seed);\n    let edits:', 'let fraction: usize=std::env::var("DEMAND").unwrap().parse().unwrap();\n    let ids = schedule(t.n, t.seed);\n    let edits:')
s=s.replace('sorted, (tree, t.k)','sorted, (tree, t.k, if fraction>100 {t.n} else {ranges.len()}, fraction)').replace('assert_eq!(ls::peek_out_vals(&peek_thunk(root).unwrap()), oracle(i))','''{
                let v=ls::peek_out_vals(&peek_thunk(root).unwrap());
                assert!(!v.is_empty());
                if std::env::var("DEMAND").unwrap()=="100" {assert_eq!(v.len(),t.n);}
                assert_eq!(v,oracle(i)[..v.len()]);
                fn sizes<X: Data>(t:&Tree<OutChunk<X>>) {
                    match peek(t).unwrap(){
                        Element{element,..}=>print!("{},",element.len()),
                        Binary{left,right,..}=>{sizes(&left);sizes(&right);},
                        _=>unreachable!()
                    }
                }
                sizes(&peek_thunk(root).unwrap().unwrap());
                println!("{}",v.len());
            }''')
(build/'src/bin/prefix.rs').write_text(s)
lib=build/'src/level_tree.rs'
original=lib.read_text()
patch=Path('share.py').read_text()
try:
 exec(patch[patch.index("p=build/"):patch.index("try:")]+patch[patch.index(' p.write_text'):patch.index(' subprocess.run')].lstrip())
 lib.write_text(lib.read_text()+'\n'+Path('rank.rs').read_text()+Path('sizes.rs').read_text()+Path('limited.rs').read_text())
 for direct in [False,True]:
  subprocess.run(['cargo','build','--release','--locked','--bin','prefix']+(['--features','direct'] if direct else []),cwd=build,check=True)
  shutil.copy(build/'target/release/prefix',root/('caprs-count' if direct else 'caprs'))
finally:lib.write_text(original)
script=Path('replay.py').read_text()
exec(script[script.index("s=Path('../../025"):script.index("subprocess.run(['bash'")])
s=s.replace('let sort (k,t) =','''let fraction=int_of_string(Sys.getenv "DEMAND")
let demand=match fraction with 0->T.One|100->T.All|p->T.Fraction(float_of_int p/.100.)
let sort (k,t,m) =''').replace(' T.chunk_stream_tree (LT.reduce_env (get t) (k,le) None sort_leaf LT.sort_binary))',' let stream=LT.reduce_env (get t) (k,le) None sort_leaf LT.sort_binary in if fraction>300 then T.limited_prefix stream ((n*(fraction mod 100)+99)/100) (k+fraction/100-2) else if fraction>200 then T.sized_prefix stream ((n*(fraction-200)+99)/100) else if fraction>100 then T.through_rank stream ((n*(fraction-100)+99)/100) else T.chunk_stream_tree_demand stream demand m k)').replace('sort (k,tree)in','sort (k,tree,m)in')
s=s.replace('assert(!pos=n);','assert(!pos>0 && (fraction<>100 || !pos=n));Printf.printf "%d\\n" !pos;').replace('if i=0 then Printf.printf "%d,%d,%d,%d\\n" m w b h','ignore(m,w,b,h)')
s=s.replace('s.misses;s.puts;', 's.misses;s.gets;s.puts;')
s=s.replace('cp engine.ml base',"cat >>level_tree.ml <<'RANK'\n"+Path('rank.ml').read_text()+Path('sizes.ml').read_text()+Path('limited.ml').read_text()+"\nRANK\ncp engine.ml base")
s=s.replace('incr buckets;', 'Printf.printf "%d," (Array.length a);incr buckets;')
subprocess.run(['bash','-ec',s+'\ncp bench "$BIN/capml";cp instrumented "$BIN/capml-count"'],env=dict(os.environ,BIN=str(root)),check=True)
