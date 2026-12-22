use salsa::Setter;
use std::sync::Arc;
#[salsa::db]
#[derive(Clone, Default)]
struct Db { storage: salsa::Storage<Self> }
#[salsa::db]
impl salsa::Database for Db {}
#[salsa::input]
struct BlockInput {
    start: usize,
    #[returns(ref)]
    body: Vec<(usize,u8)>,
    omit: usize,
    prev: Option<BlockInput>,
}
#[salsa::input]
struct Program {
    #[returns(ref)]
    blocks: Vec<BlockInput>,
}
type Checked = ([i32;8],Arc<Vec<i32>>);
#[salsa::tracked(returns(clone))]
fn checked(db:&dyn salsa::Database, block:BlockInput) -> Checked {
    let mut env = block.prev(db).map(|p| exported(db,p)).unwrap_or([0;8]);
    let lines=(*block.start(db),Rc::new(block.body(db).clone()),*block.omit(db));
    let (local,mask,output)=scan(&lines,|key| env[key]);
    for j in 0..8 { if mask & (1<<j)!=0 {env[j]=local[j];} }
    (env,Arc::new(output))
}
#[salsa::tracked(returns(clone))]
fn exported(db:&dyn salsa::Database, block:BlockInput) -> [i32;8] {
    checked(db,block).0
}
// Like Loop.run, one root makes all result chunks current.
#[derive(Debug,Clone,PartialEq,Eq)]
enum Results { Leaf(Arc<Vec<i32>>), Both(Arc<Results>, Arc<Results>) }
impl Results {
    fn read(&self,out:&mut Vec<i32>) {
        match self {
            Results::Leaf(v)=>out.extend_from_slice(v),
            Results::Both(l,r)=>{l.read(out);r.read(out);}
        }
    }
}
#[salsa::tracked(returns(clone))]
fn demand_range(db:&dyn salsa::Database, p:Program, a:usize,b:usize) -> Arc<Results> {
    if b-a==1 { Arc::new(Results::Leaf(checked(db,p.blocks(db)[a]).1)) }
    else {
        let mid=(a+b)/2;
        Arc::new(Results::Both(demand_range(db,p,a,mid),demand_range(db,p,mid,b)))
    }
}
