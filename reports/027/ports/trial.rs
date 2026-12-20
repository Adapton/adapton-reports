use adapton_rs::{
    hash_trie as ht, level_tree as lt,
    level_tree::{ChunkCell, ChunkList, LevelTree::*, OutChunk, Tree},
    list_tree as ls, *,
};
use std::{hint::black_box, rc::Rc, time::Instant};
fn sym(i: usize) -> Symbol {
    Symbol::nat(i as u64)
}
fn label(s: &str) -> Symbol {
    Symbol::text(s)
}
fn chunks(names: &[Symbol], k: u64) -> (Vec<(usize, usize)>, Vec<(usize, usize)>) {
    let mut cuts: Vec<_> = names
        .iter()
        .enumerate()
        .filter(|(i, s)| *i == 0 || s.whole_level() >= k)
        .map(|(i, _)| i)
        .collect();
    cuts.push(names.len());
    let ranges: Vec<_> = cuts.windows(2).map(|x| (x[0], x[1])).collect();
    let mut owners = vec![(0, 0); names.len()];
    for (j, &(a, b)) in ranges.iter().enumerate() {
        for i in a..b {
            owners[i] = (j, i - a)
        }
    }
    (ranges, owners)
}
struct Trial {
    n: usize,
    k: u64,
    seed: u32,
    inc: bool,
    check: bool,
    count: bool,
}
impl Trial {
    fn run<S>(
        &self,
        build: impl FnOnce() -> S,
        mut ask: impl FnMut(&mut S, usize),
        mut verify: impl FnMut(&S, usize),
    ) {
        set_mode(if self.count {
            Mode::Performance
        } else {
            Mode::Timing
        });
        let mut times = [0u128; 129];
        let start = Instant::now();
        let mut state = build();
        for i in 0..129 {
            if self.count {
                reset_stats();
                counters::clear();
                SIGNALS.with(|c| c.set(0))
            }
            ask(&mut state, i);
            times[i] = start.elapsed().as_nanos();
            if self.check {
                verify(&state, i)
            }
            if self.count {
                let s = stats();
                println!(
                    "{} {} {} {} {} {}",
                    SIGNALS.with(|c| c.get()),
                    s.reevaluations,
                    s.misses,
                    s.gets,
                    s.puts,
                    counters::get("work") + counters::get("chunkMerged")
                )
            }
        }
        if !self.count && !self.check {
            println!("{:?}", times)
        }
    }
}
fn schedule(n: usize, seed: u32) -> Vec<usize> {
    let mut rng = random::FastRandIter::new(None, seed + 71);
    let mut ids: Vec<_> = (0..n).collect();
    for i in 0..128 {
        let j = i + (rng.next().unwrap() as usize) % (n - i);
        ids.swap(i, j)
    }
    ids
}
type Item = (usize, u64);
type Block = (usize, Rc<Vec<(Item, Symbol)>>);
fn backwards(b: &Block) -> Vec<(Item, Symbol)> {
    b.1.iter()
        .enumerate()
        .rev()
        .filter(|(i, _)| *i != b.0)
        .map(|(_, x)| x.clone())
        .collect()
}
fn leaf(s: &Symbol, b: &Block) -> ChunkList<Item> {
    counters::add("work", b.1.len() as u64);
    let v = backwards(b);
    if v.is_empty() {
        None
    } else {
        Some(ChunkCell {
            name: s.clone(),
            chunk: Rc::new(v),
            next: thunk_at(label("(nilChunks)")),
        })
    }
}
fn join(s: &Symbol, x: &ChunkList<Item>, y: &ChunkList<Item>) -> ChunkList<Item> {
    ls::stream_binary(s, y, x)
}
fn convert(h: &Cell<list::List<Block>>) -> Option<Tree<Block>> {
    within_space(&label("input"), || lt::from_list(&get(h)))
}
fn produce(t: &Thunk<Option<Tree<Block>>>) -> ChunkList<Item> {
    lt::reduce(&force(t).unwrap(), &None, leaf, join)
}
fn demand(h: &Thunk<ChunkList<Item>>) -> Option<Tree<OutChunk<Item>>> {
    lt::chunk_stream_tree(&force(h))
}
fn reverse(t: &Trial) {
    let raw: Vec<_> = random::generate_random_input(t.seed, t.n as u32)
        .into_iter()
        .enumerate()
        .map(|(i, (_, x))| ((i, x), sym(i)))
        .collect();
    let (ranges, owners) = chunks(&raw.iter().map(|r| r.1.clone()).collect::<Vec<_>>(), t.k);
    let input: Vec<_> = ranges
        .iter()
        .map(|&(a, b)| (sym(a), (usize::MAX, Rc::new(raw[a..b].to_vec()))))
        .collect();
    let ids = schedule(t.n, t.seed);
    let edit = |i: usize| {
        let (j, p) = owners[ids[(i - 1) / 2]];
        (j, if i % 2 == 1 { p } else { usize::MAX })
    };
    let oracle = |i: usize| {
        raw.iter()
            .rev()
            .filter(|x| i % 2 == 0 || x.0 .0 != ids[i / 2])
            .map(|x| x.0)
            .collect::<Vec<_>>()
    };
    if t.inc {
        t.run(
            || {
                ls::make_nil::<Item>();
                let h = cell(label("head"), list::from_iter(input.clone()));
                let cells: Vec<_> = (0..input.len())
                    .map(|j| {
                        if j == 0 {
                            h.clone()
                        } else {
                            cell_at(input[j - 1].0.clone())
                        }
                    })
                    .collect();
                let tree = thunk(label("tree"), convert, h);
                let stream = thunk(label("reverse"), produce, tree);
                (cells, thunk(label("output"), demand, stream))
            },
            |(cells, root), i| {
                if i > 0 {
                    let (j, p) = edit(i);
                    let mut x = peek(&cells[j]).unwrap().unwrap();
                    x.element.0 = p;
                    put(&cells[j], Some(x))
                }
                black_box(force(root));
            },
            |(_, root), i| assert_eq!(ls::peek_out_vals(&peek_thunk(root).unwrap()), oracle(i)),
        )
    } else {
        t.run(
            || (input.clone(), Vec::new()),
            |(a, out), i| {
                if i > 0 {
                    let (j, p) = edit(i);
                    a[j].1 .0 = p
                }
                *out = black_box(
                    a.iter()
                        .rev()
                        .filter_map(|(s, b)| {
                            let v = backwards(b);
                            (!v.is_empty()).then(|| (s.clone(), v))
                        })
                        .collect::<Vec<_>>(),
                );
            },
            |(_, out), i| {
                assert_eq!(
                    out.iter()
                        .flat_map(|(_, v)| v.iter().map(|x| x.0))
                        .collect::<Vec<_>>(),
                    oracle(i)
                )
            },
        )
    }
}
fn main() {
    let a: Vec<_> = std::env::args().collect();
    let t = Trial {
        n: a[2].parse().unwrap(),
        k: a[3].parse().unwrap(),
        seed: a[4].parse().unwrap(),
        inc: a[5] == "inc",
        check: a[6] == "check",
        count: a[6] == "count",
    };
    match a[1].as_str() {
        "quad" => quad(&t, false),
        "cluster" => quad(&t, true),
        "sort" => sort(&t),
        "reverse" => reverse(&t),
        name if name.starts_with("scope") => scope(
            &t,
            if name.ends_with("8") { 8 } else { 1 },
            name.contains("general"),
        ),
        _ => panic!(),
    }
}
// Scope analysis. Positive values identify Int binders, negative values Bool.
type Lines = (usize, Rc<Vec<(usize, u8)>>, usize);
type Slots = (Cell<Lines>, Cell<Rc<Vec<i32>>>, Rc<Vec<Symbol>>);
#[derive(Clone, Debug, PartialEq, Eq, Hash)]
enum Env {
    Direct(Vec<Cell<i32>>),
    General(ht::HashTrie<i32>),
}
fn scan((start, body, omit): &Lines, read: impl Fn(usize) -> i32) -> ([i32; 8], u16, Vec<i32>) {
    let mut local = [0; 8];
    let mut mask = 0;
    let results = body
        .iter()
        .enumerate()
        .map(|(j, &(k, op))| {
            let i = start + j;
            if i == *omit {
                return 0;
            }
            if op == 0 {
                if local[k] == 0 {
                    local[k] = read(k)
                }
                local[k]
            } else {
                mask |= 1 << k;
                local[k] = if op == 1 {
                    i as i32 + 1
                } else {
                    -(i as i32) - 1
                };
                0
            }
        })
        .collect();
    (local, mask, results)
}
fn scope_step(before: &Cell<Env>, s: &Symbol, (input, out, names): &Slots) -> Env {
    let lines = get(input);
    let env = get(before);
    counters::add("work", lines.1.len() as u64);
    let (local, mask, results) = scan(&lines, |i| match &env {
        Env::Direct(a) => get(&a[i]),
        Env::General(h) => ht::find(h, &names[i]).unwrap(),
    });
    put(out, Rc::new(results));
    if mask == 0 {
        return env;
    }
    match env {
        Env::Direct(mut a) => {
            for (i, key) in names.iter().enumerate() {
                if mask & (1 << i) != 0 {
                    a[i] = cell(s.call(key), local[i])
                }
            }
            Env::Direct(a)
        }
        Env::General(h) => {
            use ht::Node::*;
            let name = s.tag("context");
            let Branch(mut n, l, r) = get(&h.root) else {
                unreachable!()
            };
            let mut batch = |side, old| {
                let changes = || {
                    names
                        .iter()
                        .enumerate()
                        .filter(|(i, key)| mask & (1 << i) != 0 && ht::bit(key, 0) == side)
                };
                if changes().next().is_none() {
                    return old;
                }
                let Leaf(count, mut xs) = get(&old) else {
                    unreachable!()
                };
                for (i, key) in changes() {
                    match xs.binary_search_by(|(k, _)| k.cmp(key)) {
                        Ok(p) => xs[p].1 = local[i],
                        Err(p) => xs.insert(p, (key.clone(), local[i])),
                    }
                }
                n += xs.len() - count;
                cell(
                    ht::node_name(&name, if side == 0 { "/0" } else { "/1" }),
                    Leaf(xs.len(), xs),
                )
            };
            let l = batch(0, l);
            let r = batch(1, r);
            let root = cell(ht::node_name(&name, "/"), Branch(n, l, r));
            Env::General(ht::HashTrie {
                name,
                depth: 1,
                root,
            })
        }
    }
}
fn scope(t: &Trial, width: usize, general: bool) {
    let mut rng = random::FastRandIter::new(None, t.seed);
    let mut rand = |n| rng.next().unwrap() as usize % n;
    let program: Vec<_> = (0..t.n)
        .map(|i| {
            if i < 8 {
                (i % width, 1u8)
            } else {
                let key = rand(8) % width;
                let op = if rand(8) == 0 { 1 + rand(2) as u8 } else { 0 };
                (key, op)
            }
        })
        .collect();
    let candidates: Vec<_> = (8..t.n).filter(|i| program[*i].1 != 0).collect();
    let ids: Vec<_> = (0..64)
        .map(|_| candidates[rand(candidates.len())])
        .collect();
    let names = Rc::new(
        (0..width)
            .map(|i| label(&format!("x{i}")))
            .collect::<Vec<_>>(),
    );
    let lines: Vec<_> = (1..=t.n).map(|i| label(&format!("L{i}"))).collect();
    let (ranges, owner) = chunks(&lines, t.k);
    let parts: Vec<_> = ranges
        .iter()
        .map(|&(a, b)| (a, Rc::new(program[a..b].to_vec()), usize::MAX))
        .collect();
    let omit = |i: usize| if i % 2 == 1 { ids[i / 2] } else { usize::MAX };
    let oracle = |i| {
        let mut env = [0; 8];
        program
            .iter()
            .enumerate()
            .map(|(p, &(key, op))| {
                if p == omit(i) {
                    0
                } else if op == 0 {
                    env[key]
                } else {
                    env[key] = (p as i32 + 1) * if op == 1 { 1 } else { -1 };
                    0
                }
            })
            .collect::<Vec<_>>()
    };
    if t.inc {
        t.run(
            || {
                let init = if general {
                    Env::General(ht::empty(label("context0"), 1))
                } else {
                    Env::Direct(names.iter().map(|k| cell(k.clone(), 0)).collect())
                };
                let slots: Vec<Slots> = parts
                    .iter()
                    .map(|x| {
                        (
                            cell(lines[x.0].tag("src"), x.clone()),
                            cell_at(lines[x.0].tag("out")),
                            names.clone(),
                        )
                    })
                    .collect();
                let lp = loops::Loop::new(
                    label("scope"),
                    0,
                    parts
                        .iter()
                        .zip(&slots)
                        .map(|(x, p)| (lines[x.0].clone(), p.clone()))
                        .collect(),
                    init,
                    scope_step,
                );
                (slots, lp)
            },
            |(slots, lp), i| {
                if i > 0 {
                    let j = owner[ids[(i - 1) / 2]].0;
                    let mut x = parts[j].clone();
                    x.2 = omit(i);
                    poke(&slots[j].0, x)
                }
                black_box(lp.run());
            },
            |(slots, _), i| {
                assert_eq!(
                    slots
                        .iter()
                        .flat_map(|p| peek(&p.1).unwrap().as_ref().clone())
                        .collect::<Vec<_>>(),
                    oracle(i)
                )
            },
        )
    } else {
        t.run(
            || vec![Vec::new(); parts.len()],
            |out, i| {
                let mut env = [0; 8];
                for (j, x) in parts.iter().enumerate() {
                    let mut input = x.clone();
                    input.2 = omit(i);
                    let (a, mask, r) = scan(&input, |key| env[key]);
                    for u in 0..width {
                        if mask & (1 << u) != 0 {
                            env[u] = a[u]
                        }
                    }
                    out[j] = r
                }
                black_box(out);
            },
            |out, i| assert_eq!(out.concat(), oracle(i)),
        )
    }
}
// Direct leaf handles with persistent patches; stable order is by original slot.
type Key = (u64, usize, bool);
#[derive(Clone, Debug, Eq, PartialEq, Hash)]
struct Patch(usize, u64, Option<Rc<Patch>>);
type Leaf = (Rc<Vec<Key>>, Option<Rc<Patch>>);
fn sorted_leaf((s, b, k): &(Symbol, Leaf, u64)) -> ChunkList<Key> {
    let mut values = (*b.0).clone();
    let mut patches = vec![];
    let mut it = b.1.as_ref();
    while let Some(p) = it {
        patches.push((p.0, p.1));
        it = p.2.as_ref()
    }
    for (i, x) in patches.into_iter().rev() {
        values[i].0 = x
    }
    let mut v: Vec<_> = values
        .into_iter()
        .map(|key| (key, sym(key.1 + 1)))
        .collect();
    if s.whole_level() >= *k && v[0].0 .0 != b.0[0].0 {
        let sub = (1..)
            .map(|i| s.call(&sym(i)))
            .find(|u| u.whole_level() < *k)
            .unwrap();
        v[0].1 = sub;
        let mut cut = b.0[0];
        cut.2 = true;
        v.push((cut, s.clone()))
    }
    v.sort_by_key(|x| x.0);
    Some(ChunkCell {
        chunk: Rc::new(v),
        name: s.clone(),
        next: thunk_at(label("(nilChunks)")),
    })
}
fn le(a: &Key, b: &Key) -> bool {
    a <= b
}
fn split_sort((input, k): &(Tree<Leaf>, u64)) -> ChunkList<Key> {
    match get(input) {
        Element { symbol, element } => {
            memo(symbol.tag("leafSort"), sorted_leaf, (symbol, element, *k))
        }
        Binary {
            symbol,
            left,
            right,
            ..
        } => {
            let x = memo(symbol.tag("left"), split_sort, (left, *k));
            let y = memo(symbol.tag("right"), split_sort, (right, *k));
            within_space(&symbol.tag("merge"), || {
                lt::chunk_merge_by_for(&(x, 0, y, 0, *k, thunk_at(label("(nilChunks)")), le))
            })
        }
        _ => unreachable!(),
    }
}
fn sorted(x: &(Tree<Leaf>, u64)) -> Option<Tree<OutChunk<Key>>> {
    lt::chunk_stream_tree(&split_sort(x))
}
fn input_tree<X: Data>(xs: &[(Symbol, Tree<X>)], balance: bool) -> Tree<X> {
    let n = xs.len();
    if n == 1 {
        return xs[0].1.clone();
    }
    let m = if balance { 1.max(n / 3) } else { 1 };
    let cut = (m..=n - m)
        .max_by_key(|&j| (xs[j].0.level(), if balance { j } else { n - j }))
        .unwrap();
    let symbol = xs[cut].0.clone();
    cell(
        symbol.tag("gap"),
        Binary {
            symbol: symbol.clone(),
            level: symbol.level(),
            left: input_tree(&xs[..cut], balance),
            right: input_tree(&xs[cut..], balance),
        },
    )
}
fn sort(t: &Trial) {
    let raw: Vec<Key> = random::generate_random_input(t.seed, t.n as u32)
        .into_iter()
        .map(|(i, x)| (x, i as usize - 1, false))
        .collect();
    let ids = schedule(t.n, t.seed);
    let edits: Vec<_> = random::FastRandIter::new(Some(128), t.seed + 107)
        .map(|x| x as u64 % (137 * t.n as u64))
        .collect();
    let oracle = |i: usize| {
        let mut a = raw.clone();
        for j in 0..i {
            a[ids[j]].0 = edits[j]
        }
        a.sort();
        a
    };
    if t.inc {
        let names: Vec<_> = (1..=t.n).map(sym).collect();
        t.run(
            || {
                let (ranges, owner) = chunks(&names, t.k);
                let leaves: Vec<_> = ranges
                    .iter()
                    .map(|&(a, b)| {
                        let s = names[a].clone();
                        (
                            s.clone(),
                            cell(
                                s.tag("leaf"),
                                Element {
                                    symbol: s,
                                    element: (Rc::new(raw[a..b].to_vec()), None),
                                },
                            ),
                        )
                    })
                    .collect();
                let tree = input_tree(&leaves, true);
                ls::make_nil::<Key>();
                (owner, leaves, thunk(label("sorted"), sorted, (tree, t.k)))
            },
            |(owner, leaves, root), i| {
                if i > 0 {
                    let (j, p) = owner[ids[i - 1]];
                    let c = &leaves[j].1;
                    let Element {
                        symbol,
                        element: (base, old),
                    } = peek(c).unwrap()
                    else {
                        unreachable!()
                    };
                    put(
                        c,
                        Element {
                            symbol,
                            element: (base, Some(Rc::new(Patch(p, edits[i - 1], old)))),
                        },
                    )
                }
                black_box(force(root));
            },
            |(_, _, root), i| assert_eq!(ls::peek_out_vals(&peek_thunk(root).unwrap()), oracle(i)),
        )
    } else {
        t.run(
            || (raw.clone(), vec![]),
            |(a, b), i| {
                if i > 0 {
                    a[ids[i - 1]].0 = edits[i - 1]
                }
                let mut x = a.clone();
                x.sort_by_key(|x| x.0);
                *b = black_box(x)
            },
            |(_, b), i| assert_eq!(*b, oracle(i)),
        )
    }
}
#[derive(Copy, Clone, Eq, PartialEq, Hash, Debug)]
struct Point {
    id: usize,
    x: u16,
    y: u16,
    mark: bool,
}
type Points = Rc<Vec<Point>>;
type Quad = Rc<Q>;
#[derive(Clone, Eq, PartialEq, Hash, Debug)]
enum Q {
    Bucket(usize, Points),
    Fork([Quad; 4]),
}
use Q::*;
type Region = Cell<Published>;
#[derive(Clone, Eq, PartialEq, Hash, Debug)]
enum Published {
    Points(Points),
    Children([Option<Region>; 4]),
}
fn bucket(xs: Vec<Point>) -> Quad {
    Rc::new(Bucket(xs.iter().filter(|p| p.mark).count(), Rc::new(xs)))
}
fn divide(xs: &[Point], bit: i32) -> [Vec<Point>; 4] {
    let mut a = std::array::from_fn(|_| vec![]);
    for p in xs {
        a[(((p.x >> bit) & 1) + 2 * ((p.y >> bit) & 1)) as usize].push(*p)
    }
    a
}
fn classify(xs: Vec<Point>, bit: i32) -> Quad {
    if bit < 0 || xs.iter().filter(|p| p.mark).take(2).count() < 2 {
        return bucket(xs);
    }
    Rc::new(Fork(divide(&xs, bit).map(|part| classify(part, bit - 1))))
}
fn vacant(q: &Quad) -> bool {
    matches!(q.as_ref(),Bucket(_,v) if v.is_empty())
}
fn kids(q: &Quad, bit: i32) -> [Quad; 4] {
    match q.as_ref() {
        Fork(x) => x.clone(),
        Bucket(_, v) => divide(v, bit).map(bucket),
    }
}
fn combine(a: &Quad, b: &Quad, bit: i32) -> Option<Quad> {
    if vacant(a) {
        return Some(b.clone());
    }
    if vacant(b) {
        return Some(a.clone());
    }
    if let (Bucket(i, x), Bucket(j, y)) = (a.as_ref(), b.as_ref()) {
        if i + j < 2 || bit < 0 {
            return Some(Rc::new(Bucket(
                i + j,
                Rc::new(x.iter().chain(y.iter()).copied().collect()),
            )));
        }
    }
    None
}
type Join = (String, i32, Quad, Quad);
fn partial((path, bit, a, b): &Join) -> Quad {
    if let Some(q) = combine(a, b, *bit) {
        return q;
    }
    let l = kids(a, *bit);
    let r = kids(b, *bit);
    Rc::new(Fork(std::array::from_fn(|i| {
        if vacant(&l[i]) {
            return r[i].clone();
        }
        if vacant(&r[i]) {
            return l[i].clone();
        }
        let p = format!("{path}{i}");
        memo(label(&p), partial, (p, bit - 1, l[i].clone(), r[i].clone()))
    })))
}
fn emit((path, bit, a, b): &Join) -> Region {
    let q = combine(a, b, *bit);
    let node = if let Some(Bucket(_, xs)) = q.as_deref() {
        Published::Points(xs.clone())
    } else {
        let l = kids(a, *bit);
        let r = kids(b, *bit);
        Published::Children(std::array::from_fn(|i| {
            if vacant(&l[i]) && vacant(&r[i]) {
                return None;
            }
            let p = format!("{path}{i}");
            Some(memo(
                label(&format!("emit{p}")),
                emit,
                (p, bit - 1, l[i].clone(), r[i].clone()),
            ))
        }))
    };
    cell(label(path), node)
}
type Source = Tree<(Points, usize)>;
fn qleaf((xs, skip): &(Points, usize)) -> Quad {
    counters::add("work", xs.len() as u64);
    classify(xs.iter().filter(|p| p.id != *skip).copied().collect(), 15)
}
fn sides(t: &Source) -> (Quad, Quad) {
    match get(t) {
        Element { element, .. } => (qleaf(&element), bucket(vec![])),
        Binary {
            symbol,
            left,
            right,
            ..
        } => (
            memo(symbol.tag("left"), reduce, left),
            memo(symbol.tag("right"), reduce, right),
        ),
        _ => unreachable!(),
    }
}
fn reduce(t: &Source) -> Quad {
    let (a, b) = sides(t);
    within_space(&t.name().tag("join"), || partial(&("J".into(), 15, a, b)))
}
fn publish(t: &Source) -> Region {
    let (a, b) = sides(t);
    emit(&("Q".into(), 15, a, b))
}
fn inspect(c: &Region) -> Quad {
    match peek(c).unwrap() {
        Published::Points(v) => bucket((*v).clone()),
        Published::Children(xs) => {
            Rc::new(Fork(xs.map(|v| {
                v.map(|c| inspect(&c)).unwrap_or_else(|| bucket(vec![]))
            })))
        }
    }
}
fn quad(t: &Trial, cluster: bool) {
    let mut rng = random::FastRandIter::new(None, t.seed);
    let names: Vec<_> = (0..t.n).map(sym).collect();
    let raw: Vec<_> = (0..t.n)
        .map(|id| {
            let mut coord = || (rng.next().unwrap() >> 15) as u16;
            let (mut x, mut y) = (coord(), coord());
            if cluster {
                let c = coord() >> 13;
                x = 4096 + (c % 4) * 16384 + (x >> 3);
                y = 12288 + (c / 4) * 32768 + (y >> 3)
            }
            Point {
                id,
                x,
                y,
                mark: names[id].tag("spatial").whole_level() >= t.k,
            }
        })
        .collect();
    let ids = schedule(t.n, t.seed);
    let skip = |i: usize| if i % 2 == 1 { ids[i / 2] } else { usize::MAX };
    let fresh = |i| {
        classify(
            raw.iter().filter(|p| p.id != skip(i)).copied().collect(),
            15,
        )
    };
    if t.inc {
        t.run(
            || {
                let (ranges, owner) = chunks(&names, t.k);
                let leaves: Vec<_> = ranges
                    .iter()
                    .map(|&(a, b)| {
                        let s = names[a].clone();
                        (
                            s.clone(),
                            cell(
                                s.tag("items"),
                                Element {
                                    symbol: s,
                                    element: (Rc::new(raw[a..b].to_vec()), usize::MAX),
                                },
                            ),
                        )
                    })
                    .collect();
                (
                    owner,
                    thunk(label("index"), publish, input_tree(&leaves, false)),
                    leaves,
                )
            },
            |(owner, root, leaves), i| {
                if i > 0 {
                    let c = &leaves[owner[ids[(i - 1) / 2]].0].1;
                    let Element {
                        symbol,
                        element: (v, _),
                    } = peek(c).unwrap()
                    else {
                        unreachable!()
                    };
                    put(
                        c,
                        Element {
                            symbol,
                            element: (v, skip(i)),
                        },
                    )
                }
                black_box(force(root));
            },
            |(_, root, _), i| assert_eq!(inspect(&peek_thunk(root).unwrap()), fresh(i)),
        )
    } else {
        t.run(
            || bucket(vec![]),
            |out, i| *out = black_box(fresh(i)),
            |out, i| assert_eq!(*out, fresh(i)),
        )
    }
}
