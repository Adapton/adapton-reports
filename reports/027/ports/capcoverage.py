"""Build diagnostic copies only. Propagate the terminal subtree's live extent
(including the gap chunk that ended it) up to the output root. The carried
algorithm never asks for the final leaf's successor, so mark its extent -1
and use the verified output length. No instrumentation in timed binaries."""
from pathlib import Path
import tempfile,shutil,os
with tempfile.TemporaryDirectory() as temp:
 path=Path(temp)
 for ext in ('ml','rs'):
  for name in ('rank','sizes','limited'):
   src=Path(name+'.'+ext)
   s=src.read_text()
   if name=='sizes' and ext=='ml':
    s=s.replace('trim (right,need))','trim (right,need)),right.count-need+(match next with None->0|Some c->live c.chunk)').replace('then first.out else spine','then (first.out,first.count-rank) else spine')
   if name=='limited' and ext=='ml':
    s=s.replace('right,next,rest =','right,next,rest,extra =').replace('leaf.out,None,0','leaf.out,None,0,leaf.count-need').replace('trim (part,need),None,0','trim (part,need),None,0,part.count-need+(match next with None->0|Some c->live c.chunk)').replace('next,need-part.count','next,need-part.count,0').replace('tree,None,0','tree,None,0,extra').replace('left,c,need','left,c,need,0').replace('Some first.out','Some(first.out,first.count-rank)').replace('tree,_,rest=limited','tree,_,rest,extra=limited').replace('Some tree','Some(tree,extra)')
   if name=='sizes' and ext=='rs':
    s=s.replace('usize))->Published{\n    let cl','usize))->(Published,usize){\n    let cl').replace('        join("prefix",&cl.name,left.clone(),memo(cl.name.tag("takeR"),trim,(right,*need)))','        let extra=right.count-need+next.as_ref().map_or(0,|x|live(&x.chunk));\n        (join("prefix",&cl.name,left.clone(),memo(cl.name.tag("takeR"),trim,(right,*need))),extra)').replace('Option<Published>','Option<(Published,usize)>').replace('{first.out} else','{(first.out,first.count-rank)} else')
   if name=='limited' and ext=='rs':
    s=s.replace('->Step','->(Published,ChunkList<RankKey>,usize,usize)').replace('None,*need)','None,*need,0)').replace('c.clone(),*need)','c.clone(),*need,0)').replace('right,next,rest','right,next,rest,extra').replace('(leaf.out,None,0)','(leaf.out,None,0,leaf.count-need)').replace('{(memo(s.tag("takeR"),trim,(part,*need)),None,0)}','{let extra=part.count-need+next.as_ref().map_or(0,|x|live(&x.chunk)); (memo(s.tag("takeR"),trim,(part,*need)),None,0,extra)}').replace('next,*need-part.count)','next,*need-part.count,0)').replace('(tree,None,0)','(tree,None,0,extra)').replace('Option<Published>','Option<(Published,usize)>').replace('Some(first.out)','Some((first.out,first.count-rank))').replace('tree,_,rest','tree,_,rest,extra').replace('Some(tree)','Some((tree,extra))')
   (path/src).write_text(s)
 p=Path('capbuild.py').read_text()
 for fn in ('sizes.ml','sizes.rs','limited.ml','limited.rs'):
  p=p.replace("Path('"+fn+"')","Path("+repr(str(path/fn))+")")
 p=p.replace("for direct in [False,True]:","for direct in [False]:").replace("caprs","probers").replace("capml","probeml")
 rust="""a=s.index('fn sorted(x:')
b=s.index('fn input_tree',a)
s=s[:a]+s[a:b].replace('Option<Tree<OutChunk<Key>>>','Option<(Tree<OutChunk<Key>>,usize)>').replace('100)}\\n    let d=', '100).map(|t|(t,usize::MAX))}\\n    let d=').replace('u64, x.1)\\n}', 'u64, x.1).map(|t|(t,usize::MAX))\\n}')+s[b:]
a=s.index('fn sort(t:')
s=s[:a]+s[a:].replace('let v=ls::peek_out_vals(&peek_thunk(root).unwrap());','let (tree,extra)=peek_thunk(root).unwrap().unwrap(); print!("{},",extra as i64); let v=ls::peek_out_vals(&Some(tree.clone()));').replace('sizes(&peek_thunk(root).unwrap().unwrap());','sizes(&tree);')
"""
 p=p.replace("(build/'src/bin/prefix.rs')",rust+"(build/'src/bin/prefix.rs')")
 ml="""s=s.replace('then T.through_rank stream ((n*(fraction-100)+99)/100) else T.chunk_stream_tree_demand stream demand m k)', 'then Option.map (fun t->t,-1) (T.through_rank stream ((n*(fraction-100)+99)/100)) else Option.map (fun t->t,-1) (T.chunk_stream_tree_demand stream demand m k))')
s=s.replace('walk (Option.get(Option.get(peek_thunk out)));','let tree,extra=Option.get(Option.get(peek_thunk out)) in Printf.printf "%d," extra;walk tree;')
"""
 p=p.replace("subprocess.run(['bash','-ec',s+",ml+"subprocess.run(['bash','-ec',s+")
 exec(p)
