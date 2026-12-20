"""Run here after ../ports/build.py, with PORT as for Report 25."""
from pathlib import Path
import os,shutil,subprocess
root=Path(os.getenv('BIN','../ports')).resolve()
build=root/'build'
s=Path('../ports/trial.rs').read_text()
s=s[:s.index('fn sorted_leaf')]+Path('eager.rs').read_text()+s[s.index('fn input_tree'):]
s=s.replace('ls::make_nil::<Key>();','').replace('|(_, _, root), i| assert_eq!(ls::peek_out_vals(&peek_thunk(root).unwrap()), oracle(i))','|(_, _, root), i| {let mut out=Vec::new();inspect_eager(&peek_thunk(root).unwrap(),&mut out);assert_eq!(out,oracle(i))}')
(build/'src/bin/eager.rs').write_text(s)
for direct in [False,True]:
 subprocess.run(['cargo','build','--release','--locked','--bin','eager']+(['--features','direct'] if direct else []),cwd=build,check=True)
 shutil.copy(build/'target/release/eager',root/('qrs-count' if direct else 'qrs'))
script=Path('../ports/replay.py').read_text()
exec(script[script.index("s=Path('../../025"):script.index("subprocess.run(['bash'")])
s=s[:s.index('let materialize')]+Path('eager.ml').read_text()+s[s.index('let build variant'):]
s=s.replace('ignore(LT.make_nil());','')
s=s[:s.index(' let inspect expected')]+''' let inspect expected =
  let pos=ref 0 in
  let rec walk c=match Option.get(peek c)with
  | Pair(l,r)->walk l;walk r
  | Chunk v->Array.iter(fun (x,i)->
    let s,k=expected.(!pos) in assert(x=k && Symbol.equal s (Symbol.nat(i+1)));incr pos)v in
  walk(Option.get(peek_thunk out));assert(!pos=n);m,0,0,0 in
''' +s[s.index(' submit,(fun()->ignore(force out))'):]
s=s.replace('s.misses;s.puts;', 's.misses;s.gets;s.puts;').replace('"chunkMerged"','"work"')
subprocess.run(['bash','-ec',s+'\ncp bench "$BIN/qml";cp instrumented "$BIN/qml-count"'],env=dict(os.environ,BIN=str(root)),check=True)
