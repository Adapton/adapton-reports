use adapton_rs::*;
use adapton_rs::standing::{Group, region::Region};

fn select((use_b, a, b):
    &(Cell<bool>, Cell<u64>, Cell<u64>)) -> u64 {
    if get(use_b) { get(b) } else { get(a) }
}

fn twice(quote: &Thunk<u64>) -> u64 {
    2 * force(quote)
}

fn main() {
    let a = cell(sym!(a), 100_u64);
    let b = cell(sym!(b), 120_u64);
    let use_b = cell(sym!(use_b), false);
    let quote = thunk(sym!(quote), select,
        (use_b.clone(), a.clone(), b.clone()));
    assert_eq!(force(&quote), 100);

    let mut group = Group::new().unwrap();
    let view = group.observe(&quote).unwrap();
    let mut published = group.value(&view).unwrap();
    put(&a, 105);
    assert_eq!(group.value(&view).unwrap(), 105);
    put(&b, 125);
    assert_eq!(group.value(&view).unwrap(), 105);
    put(&use_b, true);
    assert_eq!(group.value(&view).unwrap(), 125);
    assert_eq!(published, 100);

    group.stabilize().unwrap();
    let next = group.value(&view).unwrap();
    if next != published {
        published = next;
        println!("Quote {}", next);
    }
    group.release(&view).unwrap();
    put(&b, 130);
    assert_eq!(published, 125);
    assert_eq!(force(&quote), 130);

    let ticket = thunk(sym!(ticket), twice, quote);
    assert_eq!(force(&ticket), 260);
    put(&a, 110);
    assert_eq!(force(&ticket), 260);
    put(&use_b, false);
    assert_eq!(force(&ticket), 220);

    let mut r = Region::new();
    let price = r.input(100_u64);
    let units = r.input(2_u64);
    let dollars = r.map(price.watch(),
                        |p| *p / 100);
    let total = r.map2(&dollars, units.watch(),
                       |p, n| *p * *n);
    let mut v = r.observe(&total,
                          Symbol::text("clock"));
    assert_eq!(v.value(), 2);
    v.set(&price, 105);
    v.stabilize();
    assert_eq!(v.value(), 2);
    v.set(&price, 200);
    v.stabilize();
    assert_eq!(v.value(), 4);
}
