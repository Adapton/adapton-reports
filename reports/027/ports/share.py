"""Controlled Rust variant. Forward intact merge chunks at publication."""
import os,subprocess,shutil
from pathlib import Path
root=Path(os.getenv('BIN','.')).resolve()
build=root/'build'
p=build/'src/level_tree.rs'
s=p.read_text()
start=s.index('        let mut v=Vec::with_capacity(keys.len());')
end=s.index('    } else { chunk };',start)
try:
 p.write_text(s[:start]+'''        if keys.iter().all(|((_,slot,marker),s)| !marker && matches!(s.kind(),crate::symbol::Kind::Nat(n) if *n==(*slot+1)as u64)) {
            chunk
        } else {
            let mut v=Vec::with_capacity(keys.len());
            for (i,((_,slot,marker),sym)) in keys.iter().enumerate() {
                if !marker {
                    let name=match sym.kind() {
                        crate::symbol::Kind::Nat(_)=>sym.clone(),
                        _=>Symbol::nat((*slot+1)as u64)
                    };
                    v.push((chunk[i].0.clone(),name));
                }
            }
            live=Rc::new(v); &live
        }
'''+s[end:])
 subprocess.run(['cargo','build','--release','--locked','--bin','trial'],cwd=build,check=True)
 shutil.copy(build/'target/release/trial',root/'shared')
finally:p.write_text(s)
