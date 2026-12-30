use incremental::{Cutoff, IncrState, Update};

fn main() {
    let state = IncrState::new();
    let a = state.var(100_u64);
    let b = state.var(120_u64);
    let use_b = state.var(false);

    let market_a = (*a).clone();
    let market_b = (*b).clone();
    let quote = use_b.bind(move |pick_b| {
        if *pick_b { market_b.clone() }
        else { market_a.clone() }
    });

    let view = quote.observe();
    let sub = view.subscribe(|event| match event {
        Update::Initialised(p) => assert_eq!(*p, 100),
        Update::Changed(p) => println!("Quote {}", p),
        _ => panic!("quote invalidated"),
    });
    state.stabilise();
    assert_eq!(view.value(), 100);
    a.set(105);
    assert_eq!(view.value(), 100);
    b.set(125);
    assert_eq!(view.value(), 100);
    use_b.set(true);
    assert_eq!(view.value(), 100);

    state.stabilise();
    assert_eq!(view.value(), 125);
    view.unsubscribe(sub).unwrap();
    view.disallow_future_use();
    b.set(130);
    let receipt = quote.observe();
    state.stabilise();
    assert_eq!(receipt.value(), 130);
    receipt.disallow_future_use();

    let ticket = quote.map(|p| 2 * *p);
    let t = ticket.observe();
    state.stabilise();
    assert_eq!(t.value(), 260);
    a.set(110);
    state.stabilise();
    assert_eq!(t.value(), 260);
    use_b.set(false);
    state.stabilise();
    assert_eq!(t.value(), 220);
    t.disallow_future_use();

    let price = state.var(100_u64);
    let units = state.var(2_u64);
    let dollars = price.map(|p| *p / 100);
    dollars.set_cutoff(Cutoff::PartialEq);
    let total = dollars.map2(&units,
                             |p, n| *p * *n);

    let v = total.observe();
    state.stabilise();
    assert_eq!(v.value(), 2);
    price.set(105);
    state.stabilise();
    assert_eq!(v.value(), 2);
    price.set(200);
    state.stabilise();
    assert_eq!(v.value(), 4);
    v.disallow_future_use();
}
