"""Build compact with a separate fallback namespace, retaining the same input."""
from pathlib import Path
import tempfile
with tempfile.TemporaryDirectory() as d:
 tmp=Path(d)
 ml=Path('first.ml').read_text().split('let sort (cuts,t)')[0]+"""let sort ((lo,hi),t) =
 let pass name bound=within_space (Symbol.text name)(fun()->
  LT.reduce_env (get t) (lo,bound) [||] leaf join)in
 let a=pass "primary" lo in
 let a=if Array.length a=0 then pass "fallback" hi else a in
 let s=if Array.length a=0 then snd lo else snd a.(0)in
 Some(cell (Symbol.tag s "oelement") (T.Element(s,a)))
"""
 rs=Path('first.rs').read_text().split('    let a=first_reduce(tree,')[0]+"""    let a=within_space(&label("primary"),||first_reduce(tree,(cuts.0,cuts.0)));
    let a=if a.is_empty(){
        within_space(&label("fallback"),||first_reduce(tree,*cuts))
    }else{a};
    let chunk=Rc::new(a.iter().map(|&x|(x,sym(x.1+1))).collect());
    let symbol=sym(a.first().unwrap_or(&cuts.0).1+1);
    Some(cell(symbol.tag("oelement"),Element{symbol,element:chunk}))
}
"""
 for ext,body in [('rs',rs),('ml',ml)]:
  (tmp/('first.'+ext)).write_text(body)
 build=Path('firstbuild.py').read_text().replace("Path('first.","Path('"+str(tmp)+"/first.")
 (tmp/'firstbuild.py').write_text(build)
 exec(Path('compact.py').read_text().replace('Path("firstbuild.py")','(tmp/"firstbuild.py")').replace('compactrs','deferrs').replace('compactml','deferml'))
