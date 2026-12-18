open Geo
let sample = disk 512 224 0
let fixtures () =
  (* Compare distance order against a separate floating reference on small inputs. *)
  for d=0 to 128 do for e=0 to 128 do
    for r=0 to 5 do for t=0 to 5 do
      if d>=r*r && e>=t*t then (
        let c=order (d,r) (e,t) in
        let f a b = sqrt (float a) -. float b in
        let diff=f d r -. f e t in
        assert (c=(if abs_float diff < 1e-10 then 0 else compare diff 0.)))
    done done
  done done;
  assert (distance (disk 3 4 5) (disk 0 0 0)=(0,0));
  assert (distance (rect 0 0 8 8) (disk 11 3 3)=(0,0));
  let points = [|disk 10 10 1;disk 15 10 1;disk 10 14 1;disk 900 900 1|] in
  List.iter (fun mode ->
    List.iter (fun w ->
      A.set_mode mode;
      let s = build true w points in
      let first = nearest s (Probe (disk 10 10 0)) in
      assert (take 1 first=[0]);
      move s 3 (disk 910 910 1);
      A.reset_stats ();
      assert (take 1 first=[0]);
      assert ((A.stats ()).gets=0);
      assert (take 2 first=[0;2]);
      move s 1 (disk 12 10 1);
      assert (take 2 first=[0;1]);
      move s 3 (disk 10 10 1);
      assert (take 6 first=[0;3;1;2]);
      move s 0 (disk 980 980 2);
      assert (take 1 first=[3]);
      assert (intersects s (Object 3)=[1]);
      assert (intersects s (Probe (disk 10 10 1))=[1;3])
    ) [-2;-1;0;1;2;3]
  ) [A.History;A.Performance]

let gen rng seam =
  let next n = Random.State.int rng n in
  let x = if seam then 512 else 16+next 992 in
  let y = 16+next 992 in
  let r = 1+next 7 in
  if next 2=0 then disk x y r
  else rect (x-r) (y-r) (x+r) (y+1+next 7)

let make n pattern =
  let rng = Random.State.make [|1802;n|] in
  let seam = pattern="seam" in
  let input = Array.init n (fun _ -> gen rng seam) in
  input.(0)<-disk 512 224 6;
  input.(1)<-disk 920 900 4;
  let edits = Array.init 1024 (fun i ->
    match pattern with
    | "far" -> 1,disk (920+i mod 5) (900+i mod 7) 4
    | "near" -> 1,(if i mod 2=0 then disk 512 224 4 else disk 920 900 4)
    | _ -> 2+Random.State.int rng (n-2),gen rng true) in
  input,edits

let membership = Array.length Sys.argv>1 && Sys.argv.(1)="membership"
let cursors = membership || Array.length Sys.argv>1 && Sys.argv.(1)="buckets"
let head_only = Array.length Sys.argv>1 && Sys.argv.(1)="gap-head"
let gap_run = cursors || head_only || Array.length Sys.argv>1 && Sys.argv.(1)="gap"
let misses = gap_run || Array.length Sys.argv>1 && Sys.argv.(1)="miss"
let double = misses || (Array.length Sys.argv>1 && Sys.argv.(1)="double")

(* @miss *)
let check_miss d =
  let x = d.box.x-512 and y = d.box.y-512 in
  assert (abs x < d.r && abs y < d.r);
  assert (x*x+y*y > d.r*d.r)

let missed n =
  let rng = Random.State.make [|1819;n|] in
  let pick n = Random.State.int rng n in
  let shape () =
    let r = 4+pick 253 in
    let offset () = pick (2*r-1) - (r-1) in
    let rec draw () =
      let x = offset () in
      let y = offset () in
      if x*x+y*y <= r*r then draw ()
      else disk (512+x) (512+y) r in
    draw () in
  let input = Array.init n (fun _ -> shape ()) in
  let edits = Array.init 1024 (fun _ ->
    let id = pick n in id,shape ()) in
  Array.iter check_miss input;
  Array.iter (fun (_,v) -> check_miss v) edits;
  input,edits
(* @end *)

let crowded n =
  let rng = Random.State.make [|1818;n|] in
  let pick n = Random.State.int rng n in
  let shape () =
    if pick 2=0 then
      rect (511-pick 512) (511-pick 512) (513+pick 512) (513+pick 512)
    else
      let r = 1+pick 256 in
      let center () = 513-r+pick (2*r-1) in
      disk (center ()) (center ()) r in
  let input = Array.init n (fun _ -> shape ()) in
  let edits = Array.init 1024 (fun _ -> pick n,shape ()) in
  input,edits

let methods = if membership then [|"scan";"plainCursor";"cursor";"plainSet";"setOnly"|] else if cursors then [|"scan";"plainGap";"gap";"plainCursor";"cursor"|] else if gap_run then [|"scan";"plainReach";"reach";"plainGap";"gap"|] else if double then [|"scan";"plainSide";"side";"plainReach";"reach";"plainMin";"minID"|] else [|"scan";"plain";"quad";"pack2";"pack3";"side";"plainSide"|]
let queries = if cursors then [
  "first",Probe pivot,1; "ties",Probe pivot,8;
  "dozens",Probe pivot,32; "long",Probe pivot,128;
  "step",Probe (disk 513 512 0),8;
  "east",Probe (disk 520 512 0),8;
  "top",Probe (disk 896 896 0),8
] else if head_only then ["first",Probe pivot,1] else if gap_run then [
  "center",Probe (disk 512 512 0),0;
  "ties",Probe (disk 512 512 0),8;
  "step",Probe (disk 513 512 0),8;
  "east",Probe (disk 520 512 0),8;
  "corner",Probe (disk 896 896 0),0;
  "top",Probe (disk 896 896 0),8
] else if double then [
  "corner",Probe (disk 896 896 0),0;
  "top",Probe (disk 896 896 0),8;
  "center",Probe (disk 512 512 0),0;
  "ties",Probe (disk 512 512 0),8
] else [
  "point",Probe sample,0;
  "rect",Probe (rect 492 200 532 248),0;
  "object",Object 0,0;
  "one",Probe sample,1;
  "eight",Probe sample,8;
  "many",Probe sample,32;
  "from",Object 0,8
]
let prepare m input q k =
  if m="scan" || m="short" then
    let a=Array.copy input in
    (fun i v -> a.(i)<-v),(fun ()->scan ~stop:(m="short") a q k)
  else index (m<>"plain" && m<>"plainSide" && m<>"plainReach" && m<>"plainMin" && m<>"plainGap" && m<>"plainCursor" && m<>"plainSet") (match m with "plainSet" | "setOnly" -> -5 | "cursor" | "plainCursor" -> -4 | "gap" | "plainGap" -> -3 | "minID" | "plainMin" -> -2 | "reach" | "plainReach" -> -1 | "side" | "plainSide" -> 0 | "pack2" -> 2 | "pack3" -> 3 | _ -> 1) input q k

(* Check every cached bound, including empty branches and both move paths. *)
let verify_minima s =
  let rec visit p =
    let n = read (Hashtbl.find s.nodes p) in
    let ids = List.concat_map (fun (_,_,ids) -> ids) n.groups in
    let below = List.concat_map (fun (child,_,m) ->
      let sub = visit child in
      assert (least sub=m); sub) n.children in
    let all = ids @ below in
    assert (least all=n.minimum); all
  in
  assert (List.sort compare (visit 1)=Array.to_list (Array.mapi (fun i _ -> i) s.objects))

let check_ties mode =
  A.set_mode mode;
  let a,_ = crowded 48 in
  let s = build true (-2) a in
  let q = Probe (disk 512 512 0) in
  let stream = nearest s q in
  let check () =
    verify_minima s;
    List.iter (fun k -> assert (take k stream=scan a q k)) [1;8;49] in
  check ();
  List.iter (fun (i,v) ->
    a.(i)<-v; move s i v; check ())
    [0,rect 0 0 1024 1024;1,disk 512 512 1;0,disk 515 515 4;
     0,disk 512 512 2;1,disk 300 300 4;1,disk 512 512 1]

let check_gaps mode =
  A.set_mode mode;
  let a = [|disk 515 515 4;disk 518 518 8;disk 740 740 240|] in
  let s = build true (-3) a in
  let q = Probe pivot in
  let t = nearest s q in
  let hits = A.thunk (name "gapHits") (intersects s) q in
  let rec exact p =
    let n = read (Hashtbl.find s.nodes p) in
    let local = List.fold_left (fun lo (_,_,ids) ->
      List.fold_left (fun d i ->
        smaller d (Some (distance pivot a.(i)))) lo ids) None n.groups in
    let expected = List.fold_left (fun lo (child,_,_) ->
      smaller lo (exact child)) local n.children in
    (match expected,best s p with
     | None,None -> ()
     | Some d,Some e -> assert (order d e=0)
     | _ -> assert false);
    expected in
  let verify () =
    ignore (exact 1);
    assert (take 1 t=scan a q 1);
    assert (take 8 t=scan a q 8);
    assert (A.force hits=scan a q 0);
    List.iter (fun probe ->
      Array.iter (fun obj ->
        assert (order (gap_bound probe (distance pivot obj))
          (distance probe obj) <= 0)) a;
      assert (intersects s (Probe probe)=scan a (Probe probe) 0)
    ) [disk 515 516 2;rect 511 509 513 514;disk 517 517 0] in
  verify ();
  List.iter (fun (i,v) ->
    a.(i)<-v; move s i v; verify ())
    [0,disk 521 521 10;1,disk 512 512 2;1,disk 518 518 8;
     2,disk 512 512 1;0,disk 1 1 1;1,disk 1 1 1;2,disk 1 1 1;
     2,disk 515 515 4]

let verify_links s =
  Hashtbl.iter (fun _ summary ->
    let ptr = ref (read (Option.get summary.head)) in
    Keys.iter (fun ((_,id) as expected) ->
      assert (!ptr = Some expected);
      ptr := read s.links.(id)) summary.local;
    assert (!ptr=None)) s.summaries

let check_cursor width mode =
  A.set_mode mode;
  let disk_at d = disk (512+d) (512+d) (d+1) in
  let a = Array.init 24 (fun i -> disk_at (3+i)) in
  let s = build true width a in
  let t = nearest s (Probe pivot) in
  let edit i v =
    a.(i)<-v; move s i v; verify_links s;
    List.iter (fun q -> assert (intersects s q=scan a q 0))
      [Object i;Probe pivot;Probe (rect 0 0 1024 1024)]
  in
  assert (take 1 t=[0]);
  edit 20 (disk_at 4);
  A.reset_stats ();
  assert (take 1 t=[0]);
  assert ((A.stats ()).gets=0);
  let verify () = List.iter (fun k ->
    assert (take k t=scan a (Probe pivot) k)) [1;2;8;25] in
  verify ();
  List.iter (fun (i,v) -> edit i v; verify ())
    [23,disk_at 3;0,disk_at 12;3,pivot;4,pivot;4,disk 800 800 5;
     23,disk 800 800 5;0,pivot;3,disk_at 4];
  List.iter (fun q ->
    A.set_mode mode;
    let b = Array.copy a in
    let change,ask = index true width b q 26 in
    Array.iteri (fun i _ ->
      b.(i)<-disk_at (3+(i mod 6));
      change i b.(i);
      assert (ask ()=scan b q 26)) b
  ) [Object 0;Probe (rect 500 504 517 518);Probe (disk 516 511 2)]

let test () =
  List.iter (fun w -> List.iter (check_cursor w) [A.History;A.Performance]) [-4;-5];
  List.iter check_gaps [A.Performance;A.History];
  List.iter check_ties [A.History;A.Performance];
  fixtures ();
  assert (List.length (with_seams (disk 512 512 4) (route (disk 512 512 4)))=1);
  assert (List.length (with_seams (disk 512 224 4) (route (disk 512 224 4)))>1);
  assert (List.length (with_seams (disk 224 512 4) (route (disk 224 512 4)))>1);
  let miss=disk 515 515 4 in
  assert (distance miss (disk 512 512 0)<>(0,0));
  assert (List.length (with_reach miss (route miss))=9);
  let rng=Random.State.make [|811|] in
  let initial=Array.init 96 (fun i->gen rng (i mod 3=0)) in
  initial.(0)<-miss;
  initial.(1)<-disk 256 256 7;
  initial.(2)<-rect 0 0 1024 1024;
  let edits=Array.init 128 (fun i->i mod 96,gen rng (i mod 4=0)) in
  List.iter (fun (_,q,k) ->
    Array.iter (fun m->
      A.set_mode A.Performance;
      let a=Array.copy initial in
      let edit,ask=prepare m initial q k in
      assert (ask ()=scan a q k);
      Array.iter (fun (i,v)->a.(i)<-v;edit i v;assert (ask ()=scan a q k)) edits
    ) methods
  ) queries

let run n pattern trial (label,q,k) input edits answers m =
  A.set_mode A.Performance;
  Gc.full_major ();
  A.reset_stats ();
  let start=Sys.time () in
  let edit,ask=prepare m input q k in
  let first=ask () in
  let cpu=ref (Sys.time ()-.start) in
  assert (first=answers.(0));
  let report j =
    Printf.printf "%d,%s,%s,%d,%s,%d,%.6f,%d\n" n pattern label trial m j (!cpu*.1000.) (A.stats ()).gets
  in
  report 0;
  let prev=ref 0 in
  let got=Array.make (Array.length edits) [] in
  List.iter (fun stop ->
    let start=Sys.time () in
    for i= !prev to stop-1 do
      let id,v=edits.(i) in edit id v;got.(i)<-ask ()
    done;
    cpu:= !cpu+.(Sys.time ()-.start);
    report stop;
    for i= !prev to stop-1 do
      assert (got.(i)=answers.(i+1)); got.(i)<-[]
    done;
    prev:=stop
  ) [1;4;16;64;256;1024]

(* Count list visits by replaying just the logical bucket sizes. *)
let visits input edits =
  let home v = let p,_,_ = List.hd (with_reach v (route v)) in p in
  let homes = Array.map home input and sizes = Hashtbl.create 64 in
  let count p = Option.value ~default:0 (Hashtbl.find_opt sizes p) in
  let add p d = Hashtbl.replace sizes p (count p + d) in
  Array.iter (fun p -> add p 1) homes;
  let changed = ref 0 and visited = ref 0 in
  Array.iter (fun (i,v) ->
    let p = homes.(i) and q = home v in
    if p<>q then (
      incr changed; visited := !visited + count p;
      add p (-1); add q 1; homes.(i)<-q)) edits;
  !changed,!visited

let update_input n trace =
    let small i =
      let d = 4 + i mod 47 in disk (512+d) (512+d) (d+1) in
    let packed = Array.init n small in
    let same = Array.init 1024 (fun i -> i mod n,small (i+7)) in
    let cross = Array.init 1024 (fun j ->
      let id = (j/2) mod n in
      id,(if j mod 2=0 then disk 702 702 191 else small id)) in
    match trace with
    | "same" -> packed,same
    | "cross" -> packed,cross
    | "mixed" -> missed n
    | _ -> invalid_arg "trace"

let writers = [|"plainCursor",false,-4;"plainSet",false,-5;
                 "cursor",true,-4;"setOnly",true,-5|]

let time_updates n trace trial (m,tracked,w) (input,edits) =
  let moves,seen = visits input edits in
  let final = Array.copy input in
  Array.iter (fun (i,v) -> final.(i)<-v) edits;
  A.set_mode A.Performance;
  let s = build tracked w input in
  Gc.full_major ();
  let bytes = Gc.allocated_bytes () in
  let start = Sys.time () in
  Array.iter (fun (i,v) -> move s i v) edits;
  let elapsed = Sys.time () -. start in
  let allocated = Gc.allocated_bytes () -. bytes in
  Printf.printf "%d,%s,%d,%s,%d,%d,%.6f,%.0f\n"
    n trace trial m moves seen (elapsed*.1000.) allocated;
  verify_links s;
  assert (Array.map read s.objects=final);
  assert (intersects s (Probe (rect 0 0 1024 1024))=List.init n Fun.id);
  assert (take 32 (nearest s (Probe pivot))=scan final (Probe pivot) 32)

let update_only () =
  print_endline "n,trace,trial,method,moves,visits,ms,bytes";
  List.iter (fun n ->
    List.iter (fun trace ->
      let data = update_input n trace in
      for trial=0 to 7 do
        for j=0 to 3 do
          time_updates n trace trial writers.((j+trial) mod 4) data
        done
      done;
      flush stdout
    ) ["mixed";"same";"cross"]
  ) [256;1024;4096]

(* Run one scale trial per process. Compare full answer files outside timing. *)
let scale_trial () =
  let n = int_of_string Sys.argv.(2) and k = int_of_string Sys.argv.(3) in
  let m = Sys.argv.(4) and trial = int_of_string Sys.argv.(5) in
  let label = match k with 1 -> "first" | 8 -> "ties" | 32 -> "dozens"
    | 128 -> "long" | _ -> invalid_arg "prefix" in
  let input,edits = missed n in
  A.set_mode A.Performance;
  let got = Array.make 1025 [] in
  Gc.full_major ();
  A.reset_stats ();
  let start = Sys.time () in
  let edit,ask = prepare m input (Probe pivot) k in
  got.(0) <- ask ();
  let total = ref (Sys.time () -. start) in
  let report j =
    Printf.printf "%d,scale,%s,%d,%s,%d,%.6f,%d\n%!"
      n label trial m j (!total*.1000.) (A.stats ()).gets in
  report 0;
  let prev = ref 0 in
  List.iter (fun stop ->
    let start = Sys.time () in
    for i= !prev to stop-1 do
      let id,v = edits.(i) in edit id v; got.(i+1)<-ask ()
    done;
    total := !total +. (Sys.time () -. start);
    report stop; prev:=stop
  ) [1;4;16;64;256;1024];
  let f = open_out Sys.argv.(6) in
  Array.iter (fun ids ->
    assert (List.length ids=k);
    List.iter (Printf.fprintf f "%d ") ids; output_char f '\n') got;
  close_out f

let () =
  if Array.length Sys.argv>1 && Sys.argv.(1)="write" then (
    let n = int_of_string Sys.argv.(2) and trace = Sys.argv.(3) in
    let trial = int_of_string Sys.argv.(4) and j = int_of_string Sys.argv.(5) in
    time_updates n trace trial writers.(j) (update_input n trace);
    exit 0);
  if Array.length Sys.argv>1 && Sys.argv.(1)="scale" then (scale_trial ();exit 0);
  test ();
  if Array.length Sys.argv>1 && Sys.argv.(1)="updates" then (
    update_only (); exit 0);
  if Array.length Sys.argv>1 && Sys.argv.(1)="bucket-check" then (
    let input,_ = missed 4096 in
    List.iter (fun (x,y) ->
      let q = Probe (disk x y 0) in
      List.iter (fun w ->
        A.set_mode A.Performance;
        let s = build true w input in
        if w= -4 then verify_links s;
        A.reset_stats ();
        let head = nearest s q in
        List.iter (fun k ->
          assert (take k head=scan input q k);
          Printf.printf "%d,%d,%d,%d,%d\n" x y w k (A.stats ()).gets
        ) [1;2;3;4;8;32;128]
      ) [-3;-4]
    ) [512,512;513,512;520,512;896,896];
    exit 0);
  if Array.length Sys.argv>1 && Sys.argv.(1)="gap-check" then (
    let input,edits = missed 4096 in
    let home d = let p,_,_ = List.hd (with_reach d (route d)) in p in
    let near a = scan a (Probe pivot) 8 in
    let bucket_size i =
      let p = home input.(i) in
      Array.fold_left (fun n v -> if home v=p then n+1 else n) 0 input in
    List.iteri (fun j i ->
      Printf.printf "rank,%d,id,%d,home,%d,size,%d\n"
        (j+1) i (home input.(i)) (bucket_size i)) (near input);
    let a = Array.copy input in
    let last = ref (near a) and first = ref 0 and eight = ref 0 in
    Array.iter (fun (id,v) ->
      a.(id)<-v;
      let ids = near a in
      if List.hd ids <> List.hd !last then incr first;
      if ids <> !last then incr eight;
      last := ids) edits;
    Printf.printf "changes,%d,%d\n" !first !eight;
    List.iter (fun (x,y) ->
      let q = Probe (disk x y 0) in
      List.iter (fun w ->
        A.set_mode A.Performance;
        let s = build true w input in
        A.reset_stats ();
        let t = nearest s q in
        List.iter (fun k ->
          assert (take k t=scan input q k);
          Printf.printf "%d,%d,%d,%d,%d\n" x y w k (A.stats ()).gets
        ) [1;8];
        A.reset_stats ();
        assert (intersects s q=scan input q 0);
        Printf.printf "%d,%d,%d,all,%d\n" x y w (A.stats ()).gets
      ) [-1;-3]
    ) [512,512;513,512;520,512;896,896];
    exit 0);
  if Array.length Sys.argv>1 && Sys.argv.(1)="miss-check" then (
    List.iter (fun n ->
      let input,edits = missed n in
      List.iter (fun x ->
        let a = Array.copy input in
        let q = Probe (disk x x 0) in
        let hits () = List.length (scan a q 0) in
        let counts = Array.init 1025 (fun j ->
          if j>0 then (let id,v=edits.(j-1) in a.(id)<-v);
          hits ()) in
        Printf.printf "%d,%d,hits,%d,%d,states-below-eight,%d\n" n x
          (Array.fold_left min n counts) (Array.fold_left max 0 counts)
          (Array.fold_left (fun t c -> if c<8 then t+1 else t) 0 counts);
        List.iter (fun w ->
          A.set_mode A.Performance;
          let s = build true w input in
          A.reset_stats ();
          let head = nearest s q in
          List.iter (fun k ->
            let ids = take k head in
            assert (ids=scan input q k);
            Printf.printf "%d,%d,%s,%d,%d\n" n x
              (if w= -2 then "minID" else "reach") k (A.stats ()).gets
          ) [1;8;32]
        ) [-1;-2]
      ) [512;896]
    ) [256;1024;4096];
    exit 0);
  if Array.length Sys.argv>1 && Sys.argv.(1)="hits" then (
    List.iter (fun n ->
      let a,edits=crowded n in
      let count x = List.length (scan a (Probe (disk x x 0)) 0) in
      Printf.printf "%d,%d,%d,%d\n" n 0 (count 512) (count 896);
      Array.iteri (fun i (id,v) ->
        a.(id)<-v;
        Printf.printf "%d,%d,%d,%d\n" n (i+1) (count 512) (count 896)
      ) edits
    ) [256;1024;4096];
    exit 0);
  if Array.length Sys.argv>1 && Sys.argv.(1)="prefix" then (
    let input,edits = crowded 4096 in
    List.iter (fun x ->
      let a = Array.copy input in
      let q = Probe (disk x x 0) in
      let depth () = 1 + List.nth (scan a q 0) 7 in
      let lo = ref (depth ()) and hi = ref (depth ()) in
      Array.iter (fun (id,v) ->
        a.(id)<-v;
        let d = depth () in
        lo := min !lo d; hi := max !hi d) edits;
      Printf.printf "scan,%d,%d,%d\n" x !lo !hi
    ) [512;896];
    let q = Probe (disk 512 512 0) in
    List.iter (fun w ->
      A.set_mode A.Performance;
      let s = build true w input in
      A.reset_stats ();
      let head = nearest s q in
      List.iter (fun k ->
        let ids = take k head in
        assert (ids=scan input q k);
        Printf.printf "%s,%d,%d\n" (if w= -2 then "minID" else "reach")
          k (A.stats ()).gets
      ) [1;8;32]
    ) [-1;-2];
    exit 0);
  print_endline "n,pattern,query,trial,method,edits,ms,gets";
  List.iter (fun n ->
    List.iter (fun pattern ->
      let input,edits=if misses then missed n else if double then crowded n else make n pattern in
      List.iter (fun ((_,q,k) as query) ->
        let a=Array.copy input in
        let answers = Array.init 1025 (fun j ->
          if j>0 then (let i,v=edits.(j-1) in a.(i)<-v);
          if misses then Array.iter check_miss a;
          let answer = scan a q k in
          if misses && k=0 && q=Probe (disk 512 512 0)
          then assert (answer=[]);
          answer) in
        let methods = if membership then [|"scan";"plainCursor";"cursor";"plainSet";"setOnly"|] else if cursors then [|"scan";"plainGap";"gap";"plainCursor";"cursor"|] else if gap_run then [|"scan";"plainReach";"reach";"plainGap";"gap"|] else if double && not gap_run && k>0 then Array.append methods [|"short"|] else methods in
        for trial=0 to 2 do
          for i=0 to Array.length methods-1 do
            let j=(i+(if gap_run then 2 else if double then 3 else 2)*trial) mod Array.length methods in
            run n pattern trial query input edits answers methods.(j)
          done
        done;
        flush stdout
      ) queries
    ) (if membership then ["membership"] else if cursors then ["buckets"] else if gap_run then ["gap"] else if misses then ["miss"] else if double then ["double"] else ["far";"near";"seam"])
  ) [256;1024;4096]
