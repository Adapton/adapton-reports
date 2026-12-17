// Include only in the separate allocation build of the listtree driver.
use std::alloc::{GlobalAlloc, Layout, System};
use std::sync::atomic::{AtomicUsize,Ordering::Relaxed};
struct Meter;
static LIVE:AtomicUsize=AtomicUsize::new(0);
static ALLOC:AtomicUsize=AtomicUsize::new(0);
static REALLOC:AtomicUsize=AtomicUsize::new(0);
static SHRINK:AtomicUsize=AtomicUsize::new(0);
unsafe impl GlobalAlloc for Meter {
    unsafe fn alloc(&self,l:Layout)->*mut u8 {
        let p=System.alloc(l);
        if !p.is_null(){ LIVE.fetch_add(l.size(),Relaxed); ALLOC.fetch_add(1,Relaxed); }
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
            REALLOC.fetch_add(1,Relaxed);
            if n<l.size(){SHRINK.fetch_add(1,Relaxed);}
        }
        q
    }
}
#[global_allocator] static METER:Meter=Meter;
fn snapshot(){
    eprintln!("{} {} {} {}", LIVE.load(Relaxed),ALLOC.load(Relaxed),REALLOC.load(Relaxed),SHRINK.load(Relaxed));
}
