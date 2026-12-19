open Engine
module F=Frontier
module H=Hash_trie
let arg i=int_of_string Sys.argv.(i)
let seed=arg 1 and k=arg 2 and region=Sys.argv.(3) and edits=arg 4 and repeats=arg 5
let w=14*k and h=16*k
let n=w*h
let start=w/2 and goal=6*k*w+10*k
let man a b=abs(a/w-b/w)+abs(a mod w-b mod w)
let neighbors u f=
 if u>=w then f(u-w);
 if u mod w<w-1 then f(u+1);
 if u<n-w then f(u+w);
 if u mod w>0 then f(u-1)
let mask=In_channel.with_open_text "../snapshots.txt" (fun f->
 List.find_map(fun l->match String.split_on_char ' ' l with
 |[a;"0";_;_;s] when int_of_string a=seed->Some s|_->None)(In_channel.input_lines f)|>Option.get)
let a,b=match region with
 |"remote"->(h-1)*w,(h-1)*w+1
 |"start"->start+1,start+w
 |"fork"->goal-1,goal-w
 |_->assert false
let base=Array.init n(fun i->mask.[(i/w mod 16)*14+i mod w mod 14]<>'#')
let ()=List.iter(fun u->base.(u)<-true)[start;goal;start+1;start+w;goal-1;goal-w;(h-1)*w;(h-1)*w+1]
(* Two chambers separated by a diagonal wall, connected only at the
   opposite corners. Open the perimeter to ensure two equal-length routes. *)
let ()=for u=0 to n-1 do
 let x=u mod w-start and y=u/w in
 if x<0 || x>3*k || y>6*k then base.(u)<-false
 else if x=0 || x=3*k || y=0 || y=6*k then base.(u)<-true
 else if x=min (3*k-1) ((y+1)/2) then base.(u)<-false
done
let block=32
let slots=Array.init ((n+block-1)/block)(fun i->Symbol.tag(Symbol.nat i)"map")
let pr=Array.init block(fun j->[Proj.index j])
(* A tile names a search event. Only settled tiles can end a span.
   A separate family of symbols cuts the row-major distance pages. *)
let span_level=arg 6
let page_level=arg 7
let boundary u=F.levels.(u)>=span_level*Symbol.level_unit
let page_symbol u=Symbol.tag (Symbol.nat u) "page"
let page_of=Array.make n 0
let first=
 let heads=ref [0] and page=ref 0 in
 for u=1 to n-1 do
   if Symbol.whole_level(page_symbol u)>=page_level then
    (heads:=u:: !heads;incr page);
   page_of.(u)<- !page
 done;Array.of_list(List.rev !heads)
let m=Array.length first
let length i=(if i+1=m then n else first.(i+1))-first.(i)
let keys=Array.map page_symbol first
let depth=H.depth_for m
let span_name j=if j<0 then Symbol.text "begin" else Symbol.tag (Symbol.nat j) "after"
let checks=ref false
let paths=ref 0 and pops=ref 0 and spans=ref 0
let bump r=if !checks then incr r
let flip = function
 | F.Open(k,f,F.Fingers middle,r) ->
   let rec loop m a=match F.uncons m with
    | None,_->a
    | Some(u,v),tail->loop tail ((u,lnot v)::a) in
   let m=List.fold_left(fun t x->F.snoc x t) F.Empty (loop middle []) in
   F.Open(k,r,F.Fingers m,f)
 | _->assert false
let take = function
 | F.Open(k,[],F.Fingers m,r) as q ->
   (match F.uncons m with
    | Some(_,v),tail when v<0 ->
      incr F.refills;
      (match List.rev(get(Hashtbl.find F.handles (lnot v))) with
       | x::xs->Some x,F.Open(k,xs,F.Fingers tail,r)
       | []->assert false)
    | _->F.remove_item q)
 | q->F.remove_item q
(* Keys in one batch are distinct. A packed key can replace an old mask. Descend
   shared prefixes once, retaining both counts and all untouched handles. *)
let batch (old:'a H.t) name items =
 let rec go d path node xs=match xs with []->node,0 | _->
  bump paths;
  let fresh,delta=match get node with
  | H.Leaf(n,kvs)->
    let kvs'=List.fold_left(fun l (u,v)->H.update keys.(u) (H.Set v) l)kvs xs in
    let n'=List.length kvs' in H.Leaf(n',kvs'),n'-n
  | H.Branch(n,l,r)->
    let a,b=List.partition(fun (u,_)->H.bit keys.(u) d=0)xs in
    let l',dl=go (d+1)(path^"0")l a in
    let r',dr=go (d+1)(path^"1")r b in
    H.Branch(n+dl+dr,l',r'),dl+dr in
  cell (H.node_name name path) fresh,delta in
 {old with name;root=fst(go 0 "/" old.root items)}
let name=Symbol.text "search"
let root=Symbol.text "root"
let init=Symbol.text "initial"
let map=ref [||]
let enter u : bool=get_at !map.(u/block) pr.(u mod block)
let fresh_bfs open_tile =
 let seen=Array.make n false in seen.(goal)<-true;
 let rec go d layer next=match layer,next with
 |[],[]->(-1,-1)
 |[],_->go (d+1) next []
 |u::rest,_->bump pops;if man u start=1 then d,u else (
 let acc=ref next in
 neighbors u(fun v->if not seen.(v)&&open_tile v then(seen.(v)<-true;acc:=v:: !acc));
 go d rest !acc) in go 1 [goal] []
module Q=Set.Make(struct type t=int*int*int let compare=Stdlib.compare end)
let initial_q=Q.singleton(man start goal,0,start)
(* One integer carries distance and first cell. Never update on a tie. *)
let astep open_tile read write q =
 let ((_,d,u) as elt)=Q.min_elt q in
 let q=ref(Q.remove elt q) and code=read u in
 if code/n=d then (
 bump pops;
 if u=goal then raise(Exit) else
 neighbors u(fun v->if d+1<read v/n && open_tile v then (
 write v ((d+1)*n+(if d=0 then v else code mod n));
 q:=Q.add(d+1+man v goal,d+1,v) !q)));
 !q
let fresh_a open_tile =
 let best=Array.make n max_int in best.(start)<-0;
 let step=astep open_tile (Array.get best) (Array.set best) in
 let rec go q=if Q.is_empty q then (-1,-1) else go(step q) in
 try go initial_q with Exit->best.(goal)/n,best.(goal) mod n
type 'a result=Done of (int*int) | Next of 'a
let a_span (j,tag,q0,t)=
 bump spans;
 let cache=Array.make m None and dirty=Array.make m false and changed=ref [] in
 let page i=match cache.(i) with Some a->a|None->
  let a=match H.find t keys.(i) with Some a->a|None->Array.make (length i) max_int in
  cache.(i)<-Some a;a in
 let read u=let i=page_of.(u) in (page i).(u-first.(i)) in
 let write u code=let i=page_of.(u) in
 if not dirty.(i) then (dirty.(i)<-true;changed:=i:: !changed;cache.(i)<-Some(Array.copy(page i)));
 (page i).(u-first.(i))<-code in
 if j<0 then write start 0;
 let step=astep enter read write in
 let rec go q=if Q.is_empty q then Done(-1,-1) else
 let _,d,u=Q.min_elt q in
 let cut=boundary u && read u/n=d in
 let q=step q in
 if cut then Next(u,q,batch t tag (List.map(fun i->i,page i) !changed))
 else go q in
 try go q0 with Exit->Done(read goal/n,read goal mod n)
let search_a t=
 let rec go j (q,t)=let tag=span_name j in
 match memo tag a_span (j,tag,q,t) with
 |Done a->a|Next(u,q,t)->go u (q,t) in go (-1) (initial_q,t)
let flat_span (j,tag,q0,t)=
 bump spans;
 let cache=Array.copy t and dirty=Array.make m false in
 let page i=cache.(i) in
 let read u=let i=page_of.(u) in (page i).(u-first.(i)) in
 let write u code=let i=page_of.(u) in
 if not dirty.(i) then (dirty.(i)<-true;cache.(i)<-Array.copy(page i));
 (page i).(u-first.(i))<-code in
 if j<0 then write start 0;
 let step=astep enter read write in
 let rec go q=if Q.is_empty q then Done(-1,-1) else
 let _,d,u=Q.min_elt q in
 let cut=boundary u && read u/n=d in
 let q=step q in
 if cut then Next(u,q,cache)
 else go q in
 try go q0 with Exit->Done(read goal/n,read goal mod n)
let flat_search t=
 let rec go j (q,t)=let tag=span_name j in
 match memo tag flat_span (j,tag,q,t) with
 |Done a->a|Next(u,q,t)->go u (q,t) in go (-1) (initial_q,t)
let reference rock =
 let free u=u<>rock&&base.(u) in
 let b=fresh_bfs free and a=fresh_a free in
 assert(fst a=fst b && fst b>0);
 let dist=Array.make n (-1) and pending=Queue.create() in
 dist.(goal)<-0;Queue.add goal pending;
 while not(Queue.is_empty pending) do let u=Queue.take pending in
 neighbors u(fun v->if free v&&dist.(v)<0 then(dist.(v)<-dist.(u)+1;Queue.add v pending)) done;
 List.iter(fun(d,u)->assert(d=dist.(start)&&man u start=1&&dist.(u)=d-1))[a;b];b,a
let expected=[|reference a;reference b|]
let ()=List.iter(fun proj->assert(proj expected.(0)<>proj expected.(1))) [fst;snd]
let algorithms=[|"AF";"AC";"AD"|]
let run rep id =
 let alg=algorithms.(id) in
 let astar=alg.[0]='A' and kind=alg.[1] in
 let fresh=if astar then fresh_a else fresh_bfs in
 checks:=rep=0;set_mode(if !checks then Performance else Timing);
 map:=[||];F.clear();Gc.full_major();
 let data=Array.copy base in data.(a)<-false;
 let shadow=ref [||] and task=ref None in
 let setup ()=
  shadow:=Array.init(Array.length slots)(fun i->Array.sub data (i*block) (min block (n-i*block)));
  map:=Array.mapi(fun i sym->cell sym !shadow.(i))slots;
  task:=Some(if kind='W' then thunk root (fun ()->fresh enter) ()
    else if kind='D' then thunk root flat_search (Array.init m (fun i->Array.make (length i) max_int))
    else if astar then thunk root search_a (H.empty ~name:init ~depth)
    else assert false) in
 let publish i=
  let p=Array.sub data (i*block) (Array.length !shadow.(i)) in
  !shadow.(i)<-p;put !map.(i) p in
 let total=ref 0. in
 for e=0 to (if rep=0 then 2 else edits) do
  pops:=0;spans:=0;paths:=0;
  let t=Sys.time() in
  if e=0 then (if kind<>'F' then setup()) else (
   data.(a)<-e mod 2=1;data.(b)<-e mod 2=0;
   if kind<>'F' then(publish(a/block);if b/block<>a/block then publish(b/block)));
  let ans=if kind='F' then fresh(Array.get data) else force(Option.get !task) in
  total:= !total+.(Sys.time()-.t)*.1e6;
  let rb,ra=expected.(e mod 2) in
  if ans<>(if astar then ra else rb) then failwith(Printf.sprintf "%s %d %d" alg rep e);
  Printf.printf "%d,%d,%s,%s,%d,%d,%.3f,%d,%d,%d,%d,%d\n" seed k region alg rep e !total !pops !spans !paths (fst ans)(snd ans)
 done;flush stdout
let ()=Printf.eprintf "%d,%d,%d,%d,%d,%d\n" seed k span_level page_level m depth;for rep=0 to repeats do for i=0 to 2 do run rep ((i+rep)mod 3) done done
