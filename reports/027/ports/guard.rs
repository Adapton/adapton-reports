type Limit=(u64,usize);
fn filtered((s,b,k,stop):&(Symbol,Leaf,u64,Limit))->ChunkList<Key>{
    let start=match s.kind(){Kind::Nat(i)=>*i as usize-1,_=>unreachable!()};
    let mut changed;
    let values=if b.1.is_none(){&*b.0}else{
        changed=(*b.0).clone();
        let mut patches=vec![];
        let mut it=b.1.as_ref();
        while let Some(p)=it{patches.push((p.0,p.1));it=p.2.as_ref();}
        for (i,x) in patches.into_iter().rev(){changed[i]=x}
        &changed
    };
    let moved=s.whole_level()>=*k && values[0]!=b.0[0];
    let mut v=Vec::new();
    for (j,&x) in values.iter().enumerate(){
        let slot=start+j;
        if (x,slot)>=*stop {continue}
        let name=if moved && j==0{
            (1..).map(|i| s.call(&sym(i))).find(|u|u.whole_level()<*k).unwrap()
        }else{sym(slot+1)};
        v.push(((x,slot,false),name));
    }
    counters::add("scan",values.len() as u64);
    counters::add("kept",v.len() as u64);
    if moved && (b.0[0],start)<*stop {v.push(((b.0[0],start,true),s.clone()));}
    if v.is_empty(){return None}
    v.sort_unstable_by_key(|x|x.0);
    Some(ChunkCell{chunk:Rc::new(v),name:s.clone(),next:thunk_at(label("(nilChunks)"))})
}
fn split_sort(input:&Tree<Leaf>, k:u64, stop:Limit)->ChunkList<Key>{
    match get(input){
        Element{symbol,element}=>memo(symbol.tag("leafSort"),filtered,(symbol,element,k,stop)),
        Binary{symbol,left,right,..}=>memo(symbol.tag("fork"),fork,(symbol,left,right,k,stop)),
        _=>unreachable!()
    }
}
fn fork((symbol,left,right,k,stop):&(Symbol,Tree<Leaf>,Tree<Leaf>,u64,Limit))->ChunkList<Key>{
    let x=split_sort(left,*k,*stop);
    let y=split_sort(right,*k,*stop);
    within_space(&symbol.tag("merge"),||{
        lt::chunk_merge_by_for(&(x,0,y,0,*k,thunk_at(label("(nilChunks)")),le))
    })
}
fn sorted((t,k,rank,stop):&(Tree<Leaf>,u64,usize,Limit))->Option<Tree<OutChunk<Key>>>{
    let ask=|bound|lt::limited_prefix(&split_sort(t,*k,bound),*rank,k+1);
    let result=within_space(&label("filtered"),||ask(*stop));
    if result.is_some(){return result}
    counters::inc("fallback");
    within_space(&label("fallback"),||ask((u64::MAX,usize::MAX)))
}
fn le(a:&Key,b:&Key)->bool{a<=b}
