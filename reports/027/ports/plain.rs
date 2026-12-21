// Packed (key, original position) gives stable ties on the benchmark domain.
use std::{hint::black_box,time::Instant};
fn prefix(a:&[u64], cuts:&[u64], rank:usize)->Vec<u64>{
    let mut x=a.to_vec();
    let pivot=*x.select_nth_unstable(rank-1).1;
    let end=cuts.iter().copied().filter(|&c|c>pivot).min().unwrap_or(u64::MAX);
    let mut m=rank;
    for j in rank..x.len(){
        if x[j]<end { x[m]=x[j]; m+=1; }
    }
    x.truncate(m);
    x.sort_unstable();
    x
}
fn main(){
    let v:Vec<usize>=std::env::args().skip(1).map(|s|s.parse().unwrap()).collect();
    let (n,seed,rank,check)=(v[0],v[1],v[2],v[3]!=0);
    let next=|s:&mut usize|{*s=((*s*48271)&0xffffffff)%0x7fffffff;*s};
    let mut r=seed;
    let mut a:Vec<_>=(0..n).map(|i|((next(&mut r)%(137*n))*n+i) as u64).collect();
    let cuts:Vec<_>=v[4..].iter().map(|&i|a[i]).collect();
    let (mut u,mut w)=(seed+71,seed+107);
    let mut ids:Vec<_>=(0..n).collect();
    let edits:Vec<_>=(0..128).map(|i|{let j=i+next(&mut u)%(n-i);ids.swap(i,j);
        (ids[i],((next(&mut w)%(137*n))*n+ids[i]) as u64)}).collect();
    let mut times=[0u128;129];
    let start=Instant::now();
    for i in 0..129{
        if i>0{let (p,x)=edits[i-1];a[p]=x;}
        let answer=black_box(prefix(&a,&cuts,rank));
        times[i]=start.elapsed().as_nanos();
        if check{
            let mut gold=a.clone();gold.sort_unstable();
            assert_eq!(answer,gold[..answer.len()]);
            println!("{}",answer.len());
        }
    }
    if !check{println!("{:?}",times);}
}
