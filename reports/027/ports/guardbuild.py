"""Build the fractional filter after build.py with PORT and BIN as for capbuild.py."""
from pathlib import Path
import os,subprocess,shutil
root=Path(os.getenv('BIN','.')).resolve()
build=root/'build'
builder=Path('capbuild.py').read_text()
exec(builder[builder.index("exec(Path('layout.py')"):builder.index("(build/'src/bin/prefix.rs')")])
s=s[:s.index('fn sorted_leaf')]+Path('guard.rs').read_text()+s[s.index('fn input_tree'):]
s=s.replace('type Leaf = (Rc<Vec<Key>>','type Leaf = (Rc<Vec<u64>>')
i=s.index('fn sort(t:')
s=s[:i]+s[i:].replace('let (ranges, owner) = chunks(&names, t.k);','''let mut ranges=Vec::new();
                let mut owner=vec![0u32;t.n];
                let mut start=0;
                let rank=(t.n*(fraction%100)+99)/100;
                let mut packed:Vec<_>=raw.iter().map(|x|x.0*t.n as u64+x.1 as u64).collect();
                let pivot=*packed.select_nth_unstable(rank-1).1;
                let mut stop=(u64::MAX,usize::MAX);
                for (i,s) in names.iter().enumerate(){
                    if s.whole_level()>=t.k {
                        if i>0 {ranges.push((start,i));start=i;}
                        if s.whole_level()>t.k && raw[i].0*t.n as u64+i as u64>pivot {
                            stop=stop.min((raw[i].0,i));
                        }
                    }
                    owner[i]=ranges.len() as u32;
                }
                ranges.push((start,t.n));''',1).replace("raw[a..b].to_vec()","raw[a..b].iter().map(|x|x.0).collect()",1).replace("let (j, p) = owner[ids[i - 1]];","""let j=owner[ids[i-1]] as usize;
                    let p=ids[i-1]-match leaves[j].0.kind(){Kind::Nat(i)=>*i as usize-1,_=>unreachable!()};""",1)
s=s.replace('sorted, (tree, t.k, if fraction>100 {t.n} else {ranges.len()}, fraction)','sorted, (tree,t.k,rank,stop)')
s=s.replace('counters::get("work") + counters::get("chunkMerged")','counters::get("chunkMerged"),counters::get("scan"),counters::get("kept"),counters::get("fallback")').replace('"{} {} {} {} {} {}"','"{} {} {} {} {} {} {} {} {}"')
exec(builder[builder.index("(build/'src/bin/prefix.rs')"):builder.index("script=Path('replay.py')")].replace("prefix.rs","guard.rs").replace("'prefix'","'guard'").replace('caprs','guardrs').replace('release/prefix','release/guard').replace("Path('limited.rs').read_text()", """Path('limited.rs').read_text().replace('assert_eq!(rest,0); Some(tree)','if rest==0 {Some(tree)}else{None}')"""))
script=Path('replay.py').read_text()
exec(script[script.index("s=Path('../../025"):script.index("subprocess.run(['bash'")])
s=s[:s.index('let materialize')]+Path('plain.ml').read_text().split('let prefix')[0]+Path('guard.ml').read_text()+s[s.index('let build variant'):]
s=s.replace('let out=thunk (Symbol.text "OutTree") sort (k,tree)in','''let packed=Array.mapi(fun i (_,x)->x*n+i) raw in
 select packed (rank-1) 0 (n-1);
 let pivot=packed.(rank-1) and stop=ref max_int in
 for j=0 to m-1 do
  let i=at j in let s,x=raw.(i)in
  if LT.boundary (k+1) s && x*n+i>pivot then stop:=min !stop (x*n+i)
 done;
 let out=thunk (Symbol.text "OutTree") sort (!stop,tree)in''')
s=s.replace("let slots=Array.make (if direct then n else 0) None in","let slots=Array.make n 0 and leaves=Array.make m None in")
s=s.replace("if direct then Array.iteri(fun j _->slots.(p+j)<-Some(t,j))base;t)", "leaves.(lo)<-Some t;Array.fill slots p (Array.length base) lo;t)")
s=s.replace("if direct then Option.get slots.(p)else","if direct then (let i=slots.(p)in Option.get leaves.(i),p-at i)else")
s=s.replace('Counters.get "chunkMerged"];','Counters.get "chunkMerged";Counters.get "scan";Counters.get "kept";Counters.get "fallback"];')
exec(builder[builder.index("s=s.replace('assert(!pos=n);"):].replace('capml','guardml').replace('fraction<>100','rank>0').replace("Path('limited.ml').read_text()", """Path('limited.ml').read_text().replace('assert(rest=0);Some tree','if rest=0 then Some tree else None')"""))
