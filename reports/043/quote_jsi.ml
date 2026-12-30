module I = Incremental.Make ()
module V = I.Var
module O = I.Observer

let () =
  let a = V.create 100 in
  let b = V.create 120 in
  let use_b = V.create false in

  let market_a = V.watch a in
  let market_b = V.watch b in
  let quote = I.bind (V.watch use_b)
      ~f:(fun pick_b ->
        if pick_b then market_b else market_a) in

  let view = I.observe quote in
  O.on_update_exn view ~f:(function
    | O.Update.Initialized p -> assert (p = 100)
    | O.Update.Changed (_, p) ->
        Printf.printf "Quote %d\n" p
    | O.Update.Invalidated -> assert false);
  I.stabilize ();
  assert (O.value_exn view = 100);
  V.set a 105;
  assert (O.value_exn view = 100);
  V.set b 125;
  assert (O.value_exn view = 100);
  V.set use_b true;
  assert (O.value_exn view = 100);

  I.stabilize ();
  assert (O.value_exn view = 125);
  O.disallow_future_use view;
  V.set b 130;
  let receipt = I.observe quote in
  I.stabilize ();
  assert (O.value_exn receipt = 130);
  O.disallow_future_use receipt;

  let ticket = I.map quote ~f:(fun p -> 2 * p) in
  let t = I.observe ticket in
  I.stabilize ();
  assert (O.value_exn t = 260);
  V.set a 110;
  I.stabilize ();
  assert (O.value_exn t = 260);
  V.set use_b false;
  I.stabilize ();
  assert (O.value_exn t = 220);
  O.disallow_future_use t

let () =
  let price = V.create 100 in
  let units = V.create 2 in
  let dollars = I.map (V.watch price)
      ~f:(fun p -> p / 100) in
  I.set_cutoff dollars (I.Cutoff.of_equal Int.equal);
  let total = I.map2 dollars (V.watch units)
      ~f:( * ) in

  let v = I.observe total in
  I.stabilize ();
  assert (O.value_exn v = 2);
  V.set price 105;
  I.stabilize ();
  assert (O.value_exn v = 2);
  V.set price 200;
  I.stabilize ();
  assert (O.value_exn v = 4);
  O.disallow_future_use v
