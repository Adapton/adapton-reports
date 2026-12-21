"""Separate OCaml diagnostic. Pass the run directory printed by sizebuild.py."""
import tempfile,subprocess,os,sys,json,shutil,statistics
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
dst=Path('lookahead.json').resolve()
with tempfile.TemporaryDirectory() as tmp:
 for p in Path(sys.argv[1]).glob('*.ml'):shutil.copy(p,tmp)
 os.chdir(tmp)
 p=Path('level_tree.ml')
 s=p.read_text()
 s=s.replace('trim (right,need))','trim (right,need)),right.count-need,(match next with None->0 | Some c->live c.chunk)')
 s=s.replace('Some(if rank<=first.count then first.out else spine(force cl.next,first.out,rank-first.count))','Some(if rank<=first.count then first.out,first.count-rank,0 else spine(force cl.next,first.out,rank-first.count))')
 p.write_text(s)
 p=Path('handles.ml')
 s=p.read_text()
 s=s[:s.index('if fraction>200 then')]+'''T.sized_prefix stream ((n*(fraction-200)+99)/100))
'''+s[s.index('let build variant'):]
 s=s.replace('walk (Option.get(Option.get(peek_thunk out)));','let root,_,_=Option.get(Option.get(peek_thunk out)) in walk root;')
 s=s.replace('ignore(force out)','let _,extra,look=Option.get(force out) in Printf.printf "%d,%d\\n" extra look')
 p.write_text(s)
 subprocess.run(['bash','-ec','ocamlopt -I +unix -o probe unix.cmxa $(ocamldep -sort *.ml)'],check=True)
 def diagnostic(key):
  n,k,d,seed=key
  result=subprocess.check_output(['./probe','probe','anchor',str(seed),'random','1',str(k),str(n)],text=True,env=dict(os.environ,DEMAND=str(200+d)))
  profile=[list(map(int,line.split(','))) for line in result.splitlines()]
  assert len(profile)==129
  return dict(n=n,k=k,d=d,seed=seed,extra=profile)
 with ThreadPoolExecutor(3) as pool:
  rows=list(pool.map(diagnostic,[(n,k,d,seed) for n in [10000,50000] for k in [8,9] for d in [10,25,50] for seed in [12345,12346,12347]]))
 dst.write_text(json.dumps(rows,separators=(',',':')))
 for r in rows:
  n=r['n'];v=[n*r['d']//100+sum(x) for x in r['extra']]
  assert max(v)<=n
  print(n,r['k'],r['d'],r['seed'],min(v),max(v),v.count(n))
