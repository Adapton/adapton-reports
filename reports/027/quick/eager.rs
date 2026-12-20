// The input is the same balanced level tree and patch chain as trial.rs.
// Candidates survive filtering only on the side containing their item.
type Pivot = Option<(u64,Key)>;
#[derive(Clone,Debug,PartialEq,Eq,Hash)]
struct Span(Pivot, Rc<Piece>);
#[derive(Clone,Debug,PartialEq,Eq,Hash)]
enum Piece { Empty, Block(usize,Rc<Vec<Key>>), Fork(Symbol,Span,Span) }
impl Span {
    fn block(id:usize,keys:Vec<Key>,p:Pivot)->Self {
        if keys.is_empty(){Span(None,Rc::new(Piece::Empty))}
        else {Span(p,Rc::new(Piece::Block(id,Rc::new(keys))))}
    }
    fn pair(s:&Symbol,l:Self,r:Self)->Self{
        if matches!(*l.1,Piece::Empty){return r}
        if matches!(*r.1,Piece::Empty){return l}
        let p=match (l.0,r.0){
            (Some(a),Some(b))=>Some(if (a.0,a.1.1)>(b.0,b.1.1){a}else{b}),
            (a,b)=>a.or(b)
        };
        Span(p,Rc::new(Piece::Fork(s.clone(),l,r)))
    }
    fn collect(&self,v:&mut Vec<Key>){
        match &*self.1{
            Piece::Empty=>(),
            Piece::Block(_,keys)=>v.extend_from_slice(keys),
            Piece::Fork(_,a,b)=>{a.collect(v);b.collect(v)}
        }
    }
}
fn source((input,k):&(Tree<Leaf>,u64))->Span{
    match get(input){
        Element{symbol,element:(base,patches)}=>{
            let mut v=(*base).clone();
            let mut edits=vec![];let mut it=patches.as_ref();
            while let Some(p)=it{edits.push((p.0,p.1));it=p.2.as_ref()}
            for (j,x) in edits.into_iter().rev(){v[j].0=x}
            let p=(symbol.whole_level()>=*k).then_some((symbol.level(),v[0]));
            Span::block(v[0].1,v,p)
        }
        Binary{symbol,left,right,..}=>{
            let a=memo(symbol.tag("a"),source,(left,*k));
            let b=memo(symbol.tag("b"),source,(right,*k));
            Span::pair(&symbol,a,b)
        }
        _=>unreachable!()
    }
}
fn split_at_pivot((part,p):&(Span,Key))->(Span,Span){
    match &*part.1{
        Piece::Empty=>unreachable!(),
        Piece::Block(id,keys)=>{
            counters::add("work",keys.len() as u64);
            let (mut a,mut b)=(Vec::new(),Vec::new());
            for x in keys.iter(){if x<p{a.push(*x)}else if x>p{b.push(*x)}}
            (Span::block(*id,a,part.0.filter(|q|q.1<*p)),Span::block(*id,b,part.0.filter(|q|q.1>*p)))
        }
        Piece::Fork(s,l,r)=>{
            let (a,b)=memo(s.tag("l"),split_at_pivot,(l.clone(),*p));
            let (c,d)=memo(s.tag("r"),split_at_pivot,(r.clone(),*p));
            (Span::pair(s,a,c),Span::pair(s,b,d))
        }
    }
}
#[derive(Clone,Debug,PartialEq,Eq,Hash)]
enum Answer{ Chunk(Vec<Key>), Pair(Cell<Answer>,Cell<Answer>) }
type Destination=(Span,Option<Key>,Symbol);
fn solve((part,first,dest):&Destination)->Cell<Answer>{
    let node=if let Some((_,p))=part.0{
        let pivot=sym(p.1+1);
        let (a,b)=within_space(&pivot.tag("partition"),||split_at_pivot(&(part.clone(),p)));
        let l=memo(pivot.tag("left"),solve,(a,*first,pivot.tag("less")));
        let r=memo(pivot.tag("right"),solve,(b,Some(p),pivot.tag("more")));
        Answer::Pair(l,r)
    }else{
        let mut v=Vec::new();
        if let Some(x)=first{v.push(*x)}
        part.collect(&mut v);
        v.sort_unstable();
        Answer::Chunk(v)
    };
    cell(dest.clone(),node)
}
fn sorted(x:&(Tree<Leaf>,u64))->Cell<Answer>{
    let parts=memo(label("source"),source,x.clone());
    solve(&(parts,None,label("answer")))
}
fn inspect_eager(c:&Cell<Answer>,out:&mut Vec<Key>){
    match peek(c).unwrap(){
        Answer::Pair(a,b)=>{inspect_eager(&a,out);inspect_eager(&b,out)}
        Answer::Chunk(v)=>out.extend(v)
    }
}
