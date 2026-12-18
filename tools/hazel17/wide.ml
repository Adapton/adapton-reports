(* Fixed-order environment. A site plus a consumed hash prefix names a cell.
   All layouts for a given size end at the very same hash leaves. *)
module A=Adapton
module S=A.Symbol
module P=A.Proj
module H=A.Hash_trie
type 'a node = Branch of int * int * 'a node A.cell array | Leaf of int * (S.t * 'a) list
type 'a t = 'a node A.cell
let policy=Sys.argv.(1)
let n=int_of_string Sys.argv.(4)
let depth=H.depth_for n
let mask w=(1 lsl w)-1
let width population =
  let rec grow w = if w>=6 || population <= 1 lsl (3*w) then w else grow (w+1) in
  grow 1
let keys=ref [||]
let plan program = if policy="local" then keys:=Array.map fst program
let global=if policy="global" then width n else if policy="local" then 0 else int_of_string policy
let suffix bits w=String.init w (fun i->if bits land (1 lsl i)=0 then '0' else '1')
let empty name _ =
  (* Histogram prepared once, inside setup. No later scan of the program. *)
  let counts =
    if policy<>"local" then [||] else
    let hist=Array.init (depth+1) (fun d->Array.make (1 lsl d) 0) in
    let seen=Hashtbl.create n in
    Array.iter (fun x->if not(Hashtbl.mem seen x) then (
      Hashtbl.add seen x ();
      let h=S.hash (S.text x) land mask depth in
      hist.(depth).(h)<-hist.(depth).(h)+1)) !keys;
    keys:=[||];
    for d=depth-1 downto 0 do
      Array.iteri (fun p _->hist.(d).(p)<-hist.(d+1).(p)+hist.(d+1).(p+(1 lsl d))) hist.(d)
    done;hist in
  let rec build path d code =
    let contents=
      if d=depth then Leaf(0,[]) else
      let w=min (depth-d) (if global=0 then width counts.(d).(code) else global) in
      Branch(0,w,Array.init (1 lsl w) (fun i->build (path^suffix i w) (d+w) (code lor (i lsl d)))) in
    A.cell (H.node_name name path) contents
  in build "/" 0 0
let size (root:'a t):int=A.get_at root [P.Field 0]
let find (root:'a t) x : 'a option =
  let key=S.text x in
  let rec go (c:'a t) d =
    if d=depth then (A.get_at c [P.Field 1;P.key key] : 'a option)
    else
      let w : int = A.get_at c [P.Field 1] in
      let i=(S.hash key lsr d) land mask w in
      go (A.get_at c [P.Field 2;P.Index i]) (d+w)
  in go root 0
let add root name x v =
  let key=S.text x in
  let rec go path d c =
    let node,delta = match A.get c with
    | Leaf(n,kvs) ->
        let updated=H.update key (H.Set v) kvs in
        let count=List.length updated in
        Leaf(count,updated),count-n
    | Branch(n,w,children) ->
        let i=(S.hash key lsr d) land mask w in
        let child,delta=go (path^suffix i w) (d+w) children.(i) in
        let copy=Array.copy children in
        copy.(i)<-child;
        Branch((if d=0 then n+delta else 0),w,copy),delta in
    A.cell (H.node_name name path) node,delta
  in fst (go "/" 0 root)
