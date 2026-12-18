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

let misses = Array.length Sys.argv>1 && Sys.argv.(1)="miss"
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

let methods = if double then [|"scan";"plainSide";"side";"plainReach";"reach";"plainMin";"minID"|] else [|"scan";"plain";"quad";"pack2";"pack3";"side";"plainSide"|]
let queries = if double then [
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
  else index (m<>"plain" && m<>"plainSide" && m<>"plainReach" && m<>"plainMin") (match m with "minID" | "plainMin" -> -2 | "reach" | "plainReach" -> -1 | "side" | "plainSide" -> 0 | "pack2" -> 2 | "pack3" -> 3 | _ -> 1) input q k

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

let test () =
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

let () =
  test ();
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
          if pattern="miss" && k=0 && q=Probe (disk 512 512 0)
          then assert (answer=[]);
          answer) in
        let methods = if double && k>0 then Array.append methods [|"short"|] else methods in
        for trial=0 to 2 do
          for i=0 to Array.length methods-1 do
            let j=(i+(if double then 3 else 2)*trial) mod Array.length methods in
            run n pattern trial query input edits answers methods.(j)
          done
        done;
        flush stdout
      ) queries
    ) (if misses then ["miss"] else if double then ["double"] else ["far";"near";"seam"])
  ) [256;1024;4096]
