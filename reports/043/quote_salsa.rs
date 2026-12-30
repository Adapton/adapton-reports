use salsa::{Database, DatabaseImpl, Setter};

#[salsa::input]
struct Instrument {
    a: u64,
    b: u64,
    use_b: bool,
}

#[salsa::tracked]
fn quote(db: &dyn Database, x: Instrument) -> u64 {
    if *x.use_b(db) { *x.b(db) } else { *x.a(db) }
}

#[salsa::tracked]
fn ticket(db: &dyn Database, x: Instrument) -> u64 {
    2 * *quote(db, x)
}

fn main() {
    let mut db = DatabaseImpl::default();
    let x = Instrument::new(&db, 100, 120, false);

    let mut screen = *quote(&db, x);
    x.set_a(&mut db).to(105);
    assert_eq!(*quote(&db, x), 105);
    x.set_b(&mut db).to(125);
    assert_eq!(*quote(&db, x), 105);
    x.set_use_b(&mut db).to(true);
    assert_eq!(*quote(&db, x), 125);
    assert_eq!(screen, 100);

    let next = *quote(&db, x);
    if next != screen {
        screen = next;
        println!("Quote {}", next);
    }
    x.set_b(&mut db).to(130);
    assert_eq!(screen, 125);
    assert_eq!(*quote(&db, x), 130);

    assert_eq!(*ticket(&db, x), 260);
    x.set_a(&mut db).to(110);
    assert_eq!(*ticket(&db, x), 260);
    x.set_use_b(&mut db).to(false);
    assert_eq!(*ticket(&db, x), 220);

    let item = Item::new(&db, 100, 2);
    assert_eq!(*total(&db, item), 2);
    item.set_cents(&mut db).to(105);
    assert_eq!(*total(&db, item), 2);
    item.set_cents(&mut db).to(200);
    assert_eq!(*total(&db, item), 4);
}

#[salsa::input]
struct Item {
    cents: u64,
    units: u64,
}

#[salsa::tracked]
fn dollars(db: &dyn Database, item: Item) -> u64 {
    *item.cents(db) / 100
}

#[salsa::tracked]
fn total(db: &dyn Database, item: Item) -> u64 {
    *dollars(db, item) * *item.units(db)
}
