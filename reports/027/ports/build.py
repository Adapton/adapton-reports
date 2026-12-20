"""RS points to a clean adapton-rs 64617c272c5fe757b4f26952ea1a6c31007e0d31 checkout."""
import os, pathlib, subprocess, shutil
P=pathlib.Path
rs=P(os.environ['RS'])
dest=P('build')
shutil.copytree(rs/'src',dest/'src',dirs_exist_ok=True)
for f in ['Cargo.toml','Cargo.lock']:shutil.copy(rs/f,dest)
for p in P('.').glob('*.rs'):shutil.copy(p,dest/'src/bin'/p.name)
p=dest/'src/lib.rs'
s=p.read_text().replace('edge.signaled = signaled;', '''if signaled && !edge.signaled { crate::counters::inc("signals"); }
            edge.signaled = signaled;''')
# Avoid reborrowing the runtime from the signal path. Only count in the separate build.
s=s.replace('if signaled && !edge.signaled { crate::counters::inc("signals"); }','#[cfg(feature="direct")] if signaled && !edge.signaled { SIGNALS.with(|c|c.set(c.get()+1)); }')
p.write_text(s+'\nthread_local! { pub static SIGNALS:std::cell::Cell<u64>=const{std::cell::Cell::new(0)}; }\n')
with (dest/'Cargo.toml').open('a') as f:f.write('\n[features]\ndirect=[]\n')
for path,funcs in [('list_tree',['stream_binary']),('level_tree',['chunk_merge_by_for','leaf_sorted_by_for'])]:
 p=dest/('src/'+path+'.rs')
 s=p.read_text()
 for fn in funcs:
  s=s.replace('pub(crate) fn '+fn+'<','pub fn '+fn+'<') if 'pub(crate) fn '+fn in s else s.replace('fn '+fn+'<','pub fn '+fn+'<')
 p.write_text(s)
# A sticky key marks a stream boundary only. Drop it when publishing data.
p=dest/'src/level_tree.rs'
s=p.read_text().replace('    cell(symbol.tag("oelement"),', '''    let live;
    let chunk=if let Some(keys)=(chunk.as_ref() as &dyn std::any::Any).downcast_ref::<Vec<((u64,usize,bool),Symbol)>>() {
        let mut v=Vec::with_capacity(keys.len());
        for (i,((_,slot,marker),_)) in keys.iter().enumerate() {
            if !marker { v.push((chunk[i].0.clone(),Symbol::nat((*slot+1)as u64))); }
        }
        live=Rc::new(v); &live
    } else { chunk };
    cell(symbol.tag("oelement"),''')
p.write_text(s)
for flags,name in [([], 'timing'),(['--features','direct'],'counts')]:
 subprocess.run(['cargo','build','--release','--locked','--bin','trial',*flags],cwd=dest,check=True)
 shutil.copy(dest/'target/release/trial',name+'.tmp');os.replace(name+'.tmp',name)
