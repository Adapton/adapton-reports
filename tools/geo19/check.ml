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
