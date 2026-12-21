#[derive(Clone,Debug,Eq,PartialEq,Hash)]
struct SizedTree {
    out: Published, count: usize,
    fork: Option<Rc<(Symbol,SizedTree,SizedTree)>>,
}
fn single(cl:&ChunkCell<RankKey>)->SizedTree{
    SizedTree{out:out_leaf(&cl.name,&cl.chunk),count:live(&cl.chunk),fork:None}
}
fn join(tag:&str,s:&Symbol,left:Published,right:Published)->Published{
    cell(s.tag(tag),LevelTree::Binary{symbol:s.clone(),level:s.level(),left,right})
}
type Built=(SizedTree,ChunkList<RankKey>);
fn complete((c,left,parent):&(ChunkList<RankKey>,SizedTree,u64))->Built {
    let Some(cl)=c else{return (left.clone(),None)};
    if cl.name.level()>*parent {return (left.clone(),c.clone())}
    let (right,next)=memo(cl.name.tag("orec1"),descend,(cl.clone(),single(cl)));
    let node=SizedTree{out:join("obinary",&cl.name,left.out.clone(),right.out.clone()),
        count:left.count+right.count,fork:Some(Rc::new((cl.name.clone(),left.clone(),right)))};
    memo(cl.name.tag("orec2"),complete,(next,node,*parent))
}
fn descend((cl,leaf):&(ChunkCell<RankKey>,SizedTree))->Built{
    complete(&(force(&cl.next),leaf.clone(),cl.name.level()))
}
fn trim((tree,need):&(SizedTree,usize))->Published{
    let Some(parts)=&tree.fork else{return tree.out.clone()};
    let (s,l,r)=parts.as_ref();
    if *need<=l.count {memo(s.tag("takeL"),trim,(l.clone(),*need))}
    else {join("prefix",s,l.out.clone(),memo(s.tag("takeR"),trim,(r.clone(),need-l.count)))}
}
fn spine((c,left,need):&(ChunkList<RankKey>,Published,usize))->Published{
    let cl=c.as_ref().unwrap();
    let leaf=single(cl);
    let (right,next)=if *need<=leaf.count {(leaf,None)} else {
        memo(cl.name.tag("orec1"),descend,(cl.clone(),leaf))
    };
    if *need<=right.count {
        join("prefix",&cl.name,left.clone(),memo(cl.name.tag("takeR"),trim,(right,*need)))
    } else {
        let tree=join("obinary",&cl.name,left.clone(),right.out);
        memo(cl.name.tag("spine"),spine,(next,tree,need-right.count))
    }
}
pub fn sized_prefix(c:&ChunkList<RankKey>,rank:usize)->Option<Published>{
    let cl=c.as_ref()?;
    let first=single(cl);
    Some(if rank<=first.count {first.out} else {spine(&(force(&cl.next),first.out,rank-first.count))})
}
