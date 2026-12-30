open Adapton
module S = Standing

let select (use_b, a, b) =
  if get use_b then get b else get a

let twice quote = 2 * force quote

let () =
  let a = cell (Symbol.text "a") 100 in
  let b = cell (Symbol.text "b") 120 in
  let use_b = cell (Symbol.text "use-b") false in
  let quote = thunk (Symbol.text "quote")
      select (use_b, a, b) in
  assert (force quote = 100);

  let group = S.group () in
  let view = S.observe group quote in
  let published = ref (S.value view) in
  put a 105;
  assert (S.value view = 105);
  put b 125;
  assert (S.value view = 105);
  put use_b true;
  assert (S.value view = 125);
  assert (!published = 100);

  S.stabilize group;
  let next = S.value view in
  if next <> !published then (
    published := next;
    Printf.printf "Quote %d\n" next
  );
  S.release view;
  put b 130;
  assert (!published = 125);
  assert (force quote = 130);

  let ticket = thunk (Symbol.text "ticket")
      twice quote in
  assert (force ticket = 260);
  put a 110;
  assert (force ticket = 260);
  put use_b false;
  assert (force ticket = 220)

let () =
  let r = S.create ~clock:(Symbol.text "clock") in
  let price = S.input r 100 in
  let units = S.input r 2 in
  let dollars = S.map (S.watch price)
      ~f:(fun p -> p / 100) in
  S.set_equal dollars Int.equal;
  let total = S.map2 dollars (S.watch units)
      ~f:( * ) in
  let g = S.group () in
  let v = S.observe_local g total in
  assert (S.value v = 2);
  S.set price 105;
  S.stabilize g;
  assert (S.value v = 2);
  S.set price 200;
  S.stabilize g;
  assert (S.value v = 4);
  S.release v
