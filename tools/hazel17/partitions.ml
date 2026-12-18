(* A continuum of versioned environments. A router handles p of the D hash
   bits, a persistent trie the remaining D-p. Exact spelling is a separate
   endpoint. Fixed-order, one exported name per step. *)
module A=Adapton
module S=A.Symbol
module H=A.Hash_trie
module L=A.Loop
module Sites=Set.Make(Int)
module M=Map.Make(String)
let bits=int_of_string Sys.argv.(1)
let exact=bits=(-1)
let depth=if exact then 0 else 12-bits
type group=Bucket of int | Spelling of string
let group x=if exact then Spelling x else if bits=0 then Bucket 0
  else Bucket ((S.hash (S.text x) lsr depth) land ((1 lsl bits)-1))
let find t k=Option.value (Hashtbl.find_opt t k) ~default:Sites.empty
let add t k i=Hashtbl.replace t k (Sites.add i (find t k))
let remove t k i=
  let left=Sites.remove i (find t k) in
  if Sites.is_empty left then Hashtbl.remove t k else Hashtbl.replace t k left
type expr=Lit of int | Use of string
type input={site:int; name:string; rhs:expr; prev:int option; source:int option}
let sym=S.text
let tag i=sym ("def"^string_of_int i)
let export i=S.tag (tag i) "ctx"
let version i : int H.t =
  let name=match i with None->sym "ctx" | Some j->export j in
  {name;depth;root=A.cell_at (H.node_name name "/")}
let steps=ref 0 and checks=ref 0 and redirects=ref 0
let check (rhs,source)=
  incr checks;
  match rhs,source with
  | Lit v,_->v
  | Use _,None->0
  | Use _,Some j when exact->A.get (A.cell_at (export j))
  | Use y,_->Option.value (H.find (version source) (sym y)) ~default:0
let step _before id input =
  incr steps;
  let v=A.memo (S.tag id "analysis") check (input.rhs,input.source) in
  if exact then ignore(A.cell (export input.site) v)
  else ignore(H.add (version input.prev) ~name:(export input.site) (sym input.name) v);
  v
let make program =
  let writers=Hashtbl.create 32 and readers=Hashtbl.create 32 in
  let prior k i=if bits=0 then (if i=0 then None else Some (i-1))
    else Sites.find_last_opt (fun j->j<i) (find writers k) in
  let route site (name,rhs)=
    let prev=if exact then None else prior (group name) site in
    let source=match rhs with Lit _->None | Use x->prior (group x) site in
    {site;name;rhs;prev;source} in
  let use f i=function Lit _->() | Use x->if bits<>0 then f readers (group x) i in
  let items=Array.mapi (fun site ((x,e) as item)->
    let input=route site item in
    if bits<>0 then add writers (group x) site;
    use add site e;input) program in
  if not exact then ignore(H.empty ~name:(sym "ctx") ~depth);
  let lp=L.make ~name:(sym "defs") ~k:0 (Array.mapi (fun i t->tag i,t) items) ~init:0 step in
  ignore (L.run lp);
  let replace i t=items.(i)<-t;L.replace lp i t in
  let edit i (name,rhs) =
    let old=items.(i) in
    let a=group old.name and b=group name in
    use remove i old.rhs; use add i rhs;
    if a<>b then (remove writers a i;add writers b i);
    replace i (route i (name,rhs));
    if a<>b then begin
      (* A new or removed writer changes the predecessor of readers up to and
         including the next writer, and the next writer's input map. *)
      let refresh j=
        let t=items.(j) in
        let t'=route j (t.name,t.rhs) in
        if t<>t' then (incr redirects;replace j t') in
      let fix k=
        let stop=Sites.find_first_opt (fun j->j>i) (find writers k) in
        let stop=Option.value stop ~default:(Array.length items) in
        let _,_,later=Sites.split i (find readers k) in
        let users,_,_=Sites.split stop later in
        Sites.iter refresh users;
        if stop<Array.length items then refresh stop in
      fix a;fix b
    end;
    ignore(L.run lp) in
  edit,(fun j->A.get (L.value_after lp j))
let verify program get =
  let env=ref M.empty in
  Array.iteri (fun j (name,rhs)->
    let v=match rhs with Lit x->x | Use x->Option.value (M.find_opt x !env) ~default:0 in
    if get j<>v then failwith (Printf.sprintf "mismatch at %d" j);
    env:=M.add name v !env) program
let test () =
  let p=Array.init 32 (fun i->"x"^string_of_int (i mod 9),if i mod 2=0 then Lit 1 else Use "x0") in
  let edit,get=make p in
  let r=Random.State.make [|17|] in
  let key ()="x"^string_of_int (Random.State.int r 20) in
  for _=1 to 500 do
    let i=Random.State.int r 32 in
    let rhs=if Random.State.bool r then Lit (1+Random.State.int r 3) else Use (key ()) in
    p.(i)<-(key (),rhs);edit i p.(i);verify p get
  done
let bytes ()=Gc.compact (); (Gc.stat ()).live_words * (Sys.word_size/8)
let bench shape =
  let n=5000 in
  let x i="x"^string_of_int i in
  let p=Array.init n (fun i ->
    x i, if i=0 then Lit 1 else match shape with
    | "dense"->Use (x (i/2)) | "fan"->Use (x 0)
    | _->if i=1 then Use (x 0) else Lit 1) in
  let base=bytes () in
  let t=Sys.time () in
  let edit,get=make p in
  let setup=(Sys.time ()-.t)*.1000. in
  let before=bytes ()-base in
  steps:=0;checks:=0;redirects:=0;A.reset_stats ();
  let start=Sys.time () in
  for j=1 to 100 do
    let i=2+(1877*j mod (n-2)) in
    let item="z"^string_of_int j,snd p.(i) in
    p.(i)<-item;edit i item
  done;
  let ms=(Sys.time ()-.start)*.1000. in
  let stats=A.stats () in
  let after=bytes ()-base in
  verify p get;
  Printf.printf "%s,%d,%.6f,%d,%.6f,%d,%d,%d,%d,%d,%d\n%!"
    shape bits setup before ms after !steps !checks !redirects stats.gets stats.puts;
  let _keep=Sys.opaque_identity edit in ()
let ()=match Sys.argv.(2) with "test"->test () | shape->bench shape
