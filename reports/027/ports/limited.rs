// High gaps carry rank. A low gap's whole right subtree is also low.
type Budget=(usize,u64);
fn limited((c,left,parent,(need,limit)):&(ChunkList<RankKey>,Published,Option<u64>,Budget))->Step {
    let Some(cl)=c else{return (left.clone(),None,*need)};
    let s=&cl.name;
    if !level_lte(s.level(),*parent){return (left.clone(),c.clone(),*need)}
    let leaf=single(cl);
    let (right,next,rest)=if *need<=leaf.count {(leaf.out,None,0)}
    else if s.whole_level()>=*limit {
        memo(s.tag("guide"),guide,(cl.clone(),leaf.out,(*need-leaf.count,*limit)))
    } else {
        let (part,next)=memo(s.tag("orec1"),descend,(cl.clone(),leaf));
        if *need<=part.count {(memo(s.tag("takeR"),trim,(part,*need)),None,0)}
        else {(part.out,next,*need-part.count)}
    };
    let tree=join("prefix",s,left.clone(),right);
    if rest==0 {(tree,None,0)}
    else {memo(s.tag("spine"),limited,(next,tree,*parent,(rest,*limit)))}
}
fn guide((cl,leaf,budget):&(ChunkCell<RankKey>,Published,Budget))->Step{
    limited(&(force(&cl.next),leaf.clone(),Some(cl.name.level()),*budget))
}
pub fn limited_prefix(c:&ChunkList<RankKey>,rank:usize,limit:u64)->Option<Published>{
    let cl=c.as_ref()?;
    let first=single(cl);
    if rank<=first.count {return Some(first.out)}
    let (tree,_,rest)=limited(&(force(&cl.next),first.out,None,(rank-first.count,limit)));
    assert_eq!(rest,0); Some(tree)
}
