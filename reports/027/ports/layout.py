"""Counter-only control matching Report 25's placement of recursive calls."""
import os,json,subprocess
from pathlib import Path
build=Path(os.getenv('BIN','.')).resolve()/'build'
s=Path('trial.rs').read_text()
s=s[:s.index('fn split_sort')]+'''fn split_sort((input,k): &(Tree<Leaf>,u64))->ChunkList<Key>{
    match get(input){
        Element{symbol,element}=>memo(symbol.tag("leafSort"),sorted_leaf,(symbol,element,*k)),
        Binary{symbol,left,right,..}=>memo(symbol.tag("fork"),fork,(symbol,left,right,*k)),
        _=>unreachable!()
    }
}
fn fork((symbol,left,right,k): &(Symbol,Tree<Leaf>,Tree<Leaf>,u64))->ChunkList<Key>{
    let x=split_sort(&(left.clone(),*k));
    let y=split_sort(&(right.clone(),*k));
    within_space(&symbol.tag("merge"), || {
        lt::chunk_merge_by_for(&(x,0,y,0,*k,thunk_at(label("(nilChunks)")),le))
    })
}
'''+s[s.index('fn sorted(x:'):]
(build/'src/bin/aligned.rs').write_text(s)
subprocess.run(['cargo','build','--release','--locked','--features','direct','--bin','aligned'],cwd=build,check=True)
out=[]
for r in json.load(open('matched.json')):
 cmd=[build/'target/release/aligned','sort',str(r['n']),str(r['k']),str(r['seed']),'inc']
 vals=[list(map(int,l.split())) for l in subprocess.check_output(cmd+['count'],text=True).splitlines()]
 v=[[a[j] for j in (0,1,2,4,5)] for a in vals]
 assert len(v)==129
 out.append(dict(n=r['n'],k=r['k'],seed=r['seed'],aligned=v))
 print(r['n'],r['k'],r['seed'],sum(m==a for m,a in zip(r['ml'],v)),flush=True)
Path('aligned.json').write_text(json.dumps(out,separators=(',',':')))
subprocess.run(['cargo','build','--release','--locked','--bin','aligned'],cwd=build,check=True)
for row in out:
 subprocess.run([build/'target/release/aligned','sort',str(row['n']),str(row['k']),str(row['seed']),'inc','check'],check=True)
