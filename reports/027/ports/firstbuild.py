"""Run after build.py with the same PORT, RS and BIN as capbuild.py."""
from pathlib import Path
import os,shutil,subprocess
root=Path(os.getenv('BIN','.')).resolve()
build=root/'build'
s=Path('trial.rs').read_text()
s=s[:s.index('fn sorted_leaf')]+Path('first.rs').read_text()+s[s.index('fn input_tree'):]
s=s.replace('let tree = input_tree(&leaves, true);','''let tree = input_tree(&leaves, true);
                let top=(u64::MAX,usize::MAX,false);
                let mut cuts=(top,top);
                for &(i,_) in &ranges {
                    if names[i].whole_level() < t.k {continue}
                    let v=raw[i];
                    if v<cuts.0 {cuts=(v,cuts.0)} else if v<cuts.1 {cuts.1=v}
                }''').replace('sorted, (tree, t.k)','sorted, (tree, cuts)')
s=s.replace('assert_eq!(ls::peek_out_vals(&peek_thunk(root).unwrap()), oracle(i))','''{
                let v=ls::peek_out_vals(&peek_thunk(root).unwrap());
                assert_eq!(v,oracle(i)[..v.len()]);
                println!("{}",v.len());
            }''')
s=s.replace('counters::get("work") + counters::get("chunkMerged")','counters::get("chunkMerged"), counters::get("scan"), counters::get("kept")').replace('"{} {} {} {} {} {}"','"{} {} {} {} {} {} {} {}"')
(build/'src/bin/first.rs').write_text(s)
for direct in [False,True]:
 subprocess.run(['cargo','build','--release','--locked','--bin','first']+(['--features','direct'] if direct else []),cwd=build,check=True)
 shutil.copy(build/'target/release/first',root/('firstrs-count' if direct else 'firstrs'))
script=Path('replay.py').read_text()
exec(script[script.index("s=Path('../../025"):script.index("subprocess.run(['bash'")])
s=s[:s.index('let materialize')]+Path('first.ml').read_text()+s[s.index('let build variant'):]
s=s.replace('let out=thunk (Symbol.text "OutTree") sort (k,tree)in','''let top=max_int,Symbol.nat 1 in
 let low=ref top and high=ref top in
 for i=0 to m-1 do
  let s,x=raw.(at i) in
  if LT.boundary k s then (
   let v=x,s in
   if before v !low then (high:= !low;low:=v)else if before v !high then high:=v)
 done;
 let out=thunk (Symbol.text "OutTree") sort ((!low,!high),tree)in''')
s=s.replace('assert(!pos=n);','assert(!pos>0);Printf.printf "%d\\n" !pos;').replace('if i=0 then Printf.printf "%d,%d,%d,%d\\n" m w b h','ignore(m,w,b,h)')
s=s.replace('s.misses;s.puts;', 's.misses;s.gets;s.puts;').replace('Counters.get "chunkMerged"];','Counters.get "chunkMerged";Counters.get "scan";Counters.get "kept"];')
subprocess.run(['bash','-ec',s+'\ncp bench "$BIN/firstml";cp instrumented "$BIN/firstml-count"'],env=dict(os.environ,BIN=str(root)),check=True)
