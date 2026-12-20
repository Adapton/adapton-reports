"""Run after build.py. PORT is the OCaml src directory from Report 25."""
import subprocess,os
from pathlib import Path
root=Path(os.getenv('BIN','.')).resolve()
build=root/'build'
lib=build/'src/lib.rs'
if 'fn take_events' not in lib.read_text():
 with lib.open('a') as f:f.write("""
pub fn take_events()->history::History {
    with(|e| std::mem::take(&mut e.history))
}
""")
s=Path('trial.rs').read_text().replace('set_mode(if self.count {','set_mode(if self.count {').replace('Mode::Timing','Mode::History').replace('for i in 0..129 {','for i in 0..=std::env::var("END").unwrap().parse::<usize>().unwrap() {').replace('times[i] = start.elapsed().as_nanos();','''times[i] = start.elapsed().as_nanos();
            println!("@{}",i);
            for item in &take_events().events { println!("{}",history::event_json(item)); }
''').replace('println!("{:?}", times)','black_box(times);')
(build/'src/bin/replay.rs').write_text(s)
subprocess.run(['cargo','build','--release','--locked','--bin','replay'],cwd=build,check=True)
s=Path('../../025/sweep.sh').read_text().split("python3 - <<'VERIFY'")[0]
s=s[:s.index('let edits=')]+'''let edits=
 let a=ref(seed+71) and b=ref(seed+107) and ids=Array.init n Fun.id in
 Array.init 128(fun i->
  a:=Random.next !a;b:=Random.next !b;
  let j=i+ !a mod(n-i)in let p=ids.(j)in ids.(j)<-ids.(i);p,!b mod(137*n))
''' +s[s.index('let run rep='):]
s=s.replace('if trace then 142','if trace then int_of_string(Sys.getenv "END")').replace('if trace && i=142','if false').replace('if count || (trace && i=142)','if count')
s=s[:s.index('  if trace && (i=141')]+'''  if trace then(
    assert(!e.stack=[]);Printf.printf "@%d\\n" i;
    Stdlib.List.iter(fun ev->print_endline(History.event_json ev))(history()).events;
    e.contents.h_events<-[];e.contents.h_nodes<-[];e.contents.h_edges<-[])
''' + s[s.index(' done;\n if mode="time"'):]
s=s.replace('ocamlopt -o bench','ocamlopt -o bench unix.cmxa').replace('Sys.time()','Unix.gettimeofday()').replace('1e6*.','1e9*.')
subprocess.run(['bash','-ec',s+'\ncp bench instrumented "$BIN/"'],env=dict(os.environ,BIN=str(root)),check=True)
