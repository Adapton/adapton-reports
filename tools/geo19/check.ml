(* Additional cases for updates to a previously empty bucket and
   replacements within a bucket. Run after the benchmark definitions. *)
let () =
  A.set_mode A.Performance;
  let s = empty 8 in
  let box i x = i,x,40,x+2,42 in
  add s (box 0 3000);
  add s (box 1 3200);
  let update,ask = tracked_search s 1 40 40 in
  let expect i reused =
    A.reset_stats ();
    assert (ask () = [|i|]);
    assert (((A.stats ()).reuses=1)=reused)
  in
  expect 0 false;
  update 2 (Some (box 2 60000)); expect 0 true;
  update 2 (Some (box 2 48)); expect 2 false;
  update 3 (Some (box 3 50)); expect 2 false;
  update 3 (Some (box 3 44)); expect 3 false;
  update 2 (Some (box 2 44)); expect 2 false;
  update 2 None; expect 3 false;
  update 3 None; expect 0 false

(* Inspect the entire build, including the intermediate prefix values.
   Last-chunk edits must leave the first two cached trees intact. *)
let () =
  A.set_mode A.Performance;
  let rng = Random.State.make [|19;123|] in
  let blocks = Array.init 130 (fun j ->
    Array.init width (fun i -> random_item rng (j*width+i))) in
  let root,write = sequence blocks in
  let loop = construction root in
  let validate steps =
    replayed:=0;
    ignore (A.Loop.run loop);
    assert (!replayed=steps);
    let expected = Array.make 8192 [] in
    Array.iteri (fun j items ->
      Array.iter (fun x ->
        let p = home x in expected.(p)<-x::expected.(p)) items;
      if (j+1) mod blocks_per_step=0 || j+1=Array.length blocks then (
        let i=j/blocks_per_step in
        let prefix,heads = A.get (A.Loop.value_after loop i) in
        assert (heads=expected);
        assert (List.rev prefix=Array.to_list (Array.sub blocks 0 (j+1))))) blocks
  in
  validate 3;
  validate 0;
  let replace j steps =
    let a = Array.copy blocks.(j) in
    a.(0)<-random_item rng (id a.(0));
    write j a; validate steps
  in
  replace 129 1; replace 64 2; replace 0 3;
  let saved = blocks.(0) in
  write 0 (Array.append [|random_item rng 9000|] saved);
  validate 3; write 0 saved; validate 3;
  let a,b=blocks.(0),blocks.(129) in
  write 0 b; write 129 a; validate 3
