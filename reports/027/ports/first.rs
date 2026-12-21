// The two smallest sticky boundaries in original (key, slot) order.
type Cuts = (Key, Key);
type Run = Rc<Vec<Key>>;
fn filter_leaf((b,limit): &(Leaf,Key)) -> Run {
    let mut changed;
    let a = if b.1.is_none() { &*b.0 } else {
        changed = (*b.0).clone();
        let mut edits = vec![];
        let mut p = b.1.as_ref();
        while let Some(e) = p { edits.push((e.0,e.1)); p=e.2.as_ref(); }
        for (i,x) in edits.into_iter().rev() { changed[i].0=x; }
        &changed
    };
    let mut v = Vec::new();
    for &item in a { if item < *limit { v.push(item); } }
    counters::add("scan",a.len() as u64);
    counters::add("kept",v.len() as u64);
    v.sort_unstable();
    Rc::new(v)
}
fn first_reduce(t:&Tree<Leaf>, cuts:Cuts)->Run {
    match get(t){
        Element{symbol,element}=>memo(symbol.tag("leafSort"),filter_leaf,(element,cuts.1)),
        Binary{symbol,left,right,..}=>memo(symbol.tag("fork"),first_combine,(left,right,cuts)),
        _=>unreachable!()
    }
}
fn first_combine((left,right,cuts):&(Tree<Leaf>,Tree<Leaf>,Cuts))->Run {
    let a=first_reduce(left,*cuts);
    let b=first_reduce(right,*cuts);
    if a.is_empty(){return b}
    if b.is_empty(){return a}
    let mut x=Vec::with_capacity(a.len()+b.len());
    let (mut i,mut j)=(0,0);
    while i<a.len() && j<b.len(){
        if a[i]<b[j]{ x.push(a[i]); i+=1; }else{ x.push(b[j]); j+=1; }
    }
    x.extend_from_slice(&a[i..]);
    x.extend_from_slice(&b[j..]);
    counters::add("chunkMerged",x.len() as u64);
    Rc::new(x)
}
fn sorted((tree,cuts):&(Tree<Leaf>,Cuts))->Option<Tree<OutChunk<Key>>>{
    let a=first_reduce(tree,*cuts);
    let len=if a[0]<cuts.0 {a.partition_point(|&x|x<cuts.0)} else {a.len()};
    let chunk=Rc::new(a[..len].iter().map(|&x|(x,sym(x.1+1))).collect());
    let symbol=sym(a[0].1+1);
    Some(cell(symbol.tag("oelement"),Element{symbol,element:chunk}))
}
