// System allocator counters cover the whole benchmark process.
use std::alloc::{GlobalAlloc, Layout, System};
use std::sync::atomic::{AtomicUsize,Ordering::Relaxed};
struct Meter;
static LIVE:AtomicUsize=AtomicUsize::new(0);
static ALLOC:AtomicUsize=AtomicUsize::new(0);
static SHRINK:AtomicUsize=AtomicUsize::new(0);
unsafe impl GlobalAlloc for Meter {
    unsafe fn alloc(&self,l:Layout)->*mut u8 {
        let p=System.alloc(l);
        if !p.is_null(){ LIVE.fetch_add(l.size(),Relaxed); ALLOC.fetch_add(l.size(),Relaxed); }
        p
    }
    unsafe fn dealloc(&self,p:*mut u8,l:Layout){
        LIVE.fetch_sub(l.size(),Relaxed);
        System.dealloc(p,l)
    }
    unsafe fn realloc(&self,p:*mut u8,l:Layout,n:usize)->*mut u8 {
        let q=System.realloc(p,l,n);
        if !q.is_null(){
            LIVE.fetch_add(n.wrapping_sub(l.size()),Relaxed);
            ALLOC.fetch_add(n,Relaxed);
            if n<l.size(){SHRINK.fetch_add(1,Relaxed);}
        }
        q
    }
}
#[global_allocator] static METER:Meter=Meter;
use adapton_rs::*;
type V=Vec<usize>;
fn combine(a:V,b:V,tc:bool)->V {
    if tc {return if a==b {a} else {vec![2]}}
    let (mut i,mut j)=(0,0);
    let mut r=V::with_capacity(a.len()+b.len());
    while i<a.len() || j<b.len(){
        if j==b.len() || i<a.len() && a[i]<=b[j]{r.push(a[i]);i+=1}
        else {r.push(b[j]);j+=1}
    }
    r
}
fn build(i:usize,c:&[Cell<V>],tc:bool)->Thunk<V>{
    let name=Symbol::nat(i as _);
    if i>=4 {thunk(name,|(a,b,t)|combine(get(a),get(b),*t),(c[2*i-8].clone(),c[2*i-7].clone(),tc))}
    else {thunk(name,|(a,b,t)|combine(force(a),force(b),*t),(build(i*2,c,tc),build(i*2+1,c,tc),tc))}
}
fn main(){
    set_mode(Mode::Timing);
    let tc=std::env::args().nth(1).unwrap()=="type";
    let mut xs:V=(0..8).map(|i|if tc{0}else{i+10}).collect();
    let c:Vec<_>=xs.iter().enumerate().map(|(i,&x)|cell(Symbol::nat((8+i) as _),vec![x])).collect();
    let root=build(1,&c,tc);
    for i in 0usize..=10000{
        let p=i.saturating_sub(1)/2%8;
        if i>0{xs[p]=if i%2==1{1}else if tc{0}else{10+p}}
        let t=std::time::Instant::now();
        if i>0{put(&c[p],vec![xs[p]])}
        let got=force(&root);
        let dt=t.elapsed().as_nanos();
        let mut want=xs.clone();want.sort();
        assert_eq!(got,if tc {vec![if xs.contains(&1){2}else{0}]}else{want});
        if i>0{println!("T {dt}")}
        if [0,1,10,100,1000,10000].contains(&i){
            let s=graph_size();assert_eq!(s.edges,14);
            println!("C {i} {} {} {} {} {} -1",s.nodes,s.edges,dead_count(),LIVE.load(Relaxed),ALLOC.load(Relaxed));
        }
    }
}
