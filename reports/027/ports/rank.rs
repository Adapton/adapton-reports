type RankKey = (u64, usize, bool);
type Published = Tree<OutChunk<RankKey>>;
type Step = (Published,ChunkList<RankKey>,usize);
fn live(a:&OutChunk<RankKey>)->usize { a.len()-usize::from(a[0].0.2) }
fn ranked((c,left,parent,need):&(ChunkList<RankKey>,Published,Option<u64>,usize))->Step {
    let Some(cl)=c else{return (left.clone(),None,*need)};
    let level=cl.name.level();
    if !level_lte(level,*parent){return (left.clone(),c.clone(),*need)}
    let leaf=out_leaf(&cl.name,&cl.chunk);
    let remaining=need.saturating_sub(live(&cl.chunk));
    let (right,next,rest)=if remaining==0 {(leaf,None,0)} else {
        memo(cl.name.tag("orec1"),ranked_tail,(cl.clone(),leaf,Some(level),remaining))
    };
    let tree=cell(cl.name.tag("obinary"),LevelTree::Binary{symbol:cl.name.clone(),level,left:left.clone(),right});
    if rest==0 {(tree,None,0)} else {memo(cl.name.tag("orec2"),ranked,(next,tree,*parent,rest))}
}
fn ranked_tail(args:&(ChunkCell<RankKey>,Published,Option<u64>,usize))->Step {
    ranked(&(force(&args.0.next),args.1.clone(),args.2,args.3))
}
pub fn through_rank(c:&ChunkList<RankKey>,rank:usize)->Option<Published>{
    let cl=c.as_ref()?;
    let leaf=out_leaf(&cl.name,&cl.chunk);
    let need=rank.saturating_sub(live(&cl.chunk));
    if need==0 {return Some(leaf)}
    let (tree,_,rest)=ranked(&(force(&cl.next),leaf,None,need));
    assert_eq!(rest,0);Some(tree)
}
