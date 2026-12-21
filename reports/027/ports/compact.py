"""Generate a second variant with compact direct handles. Run after firstbuild.py."""
from pathlib import Path
p=Path("firstbuild.py").read_text()
q=p.index("(build/'src/bin/first.rs')")
p=p[:q]+'''s=s.replace("type Leaf = (Rc<Vec<Key>>", "type Leaf = (Rc<Vec<u64>>")
s=s.replace("(b,limit): &(Leaf,Key)", "(b,limit,base): &(Leaf,Key,usize)").replace("changed[i].0=x","changed[i]=x")
s=s.replace("for &item in a { if item < *limit { v.push(item); } }", """for (j,&key) in a.iter().enumerate(){
        if key<=limit.0 {
            let item=(key,base+j,false);
            if item<*limit {v.push(item)}
        }
    }""")
s=s.replace("(element,cuts.1)", "(element,cuts.1,match symbol.kind(){Kind::Nat(i)=>*i as usize-1,_=>unreachable!()})")
i=s.index("fn sort(t:")
s=s[:i]+s[i:].replace("let (ranges, owner) = chunks(&names, t.k);","""let mut ranges=Vec::new();
                let mut owner=vec![0u32;t.n];
                let mut start=0;
                for (i,s) in names.iter().enumerate().skip(1){
                    if s.whole_level()>=t.k {ranges.push((start,i));start=i;}
                    owner[i]=ranges.len() as u32;
                }
                ranges.push((start,t.n));""",1).replace("raw[a..b].to_vec()","raw[a..b].iter().map(|x|x.0).collect()",1).replace("let (j, p) = owner[ids[i - 1]];","""let j=owner[ids[i-1]] as usize;
                    let p=ids[i-1]-match leaves[j].0.kind(){Kind::Nat(i)=>*i as usize-1,_=>unreachable!()};""",1)
''' +p[q:]
q=p.rindex("subprocess.run(['bash'")
p=p[:q]+'''s=s.replace("let slots=Array.make (if direct then n else 0) None in","let slots=Array.make n 0 and leaves=Array.make m None in")
s=s.replace("if direct then Array.iteri(fun j _->slots.(p+j)<-Some(t,j))base;t)", "leaves.(lo)<-Some t;Array.fill slots p (Array.length base) lo;t)")
s=s.replace("if direct then Option.get slots.(p)else","if direct then (let i=slots.(p)in Option.get leaves.(i),p-at i)else")
''' +p[q:]
exec(p.replace("firstrs","compactrs").replace("firstml","compactml"))
