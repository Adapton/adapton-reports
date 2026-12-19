open Engine
type item = int * int  (* push symbol, payload *)
type cmd = Push of item | Pop of item (* pop symbol, request payload *)
let id = function Push (i,_) | Pop (i,_) -> i
type tree = E | N of tree * item * tree
type path = (item * tree) list
type ends = Empty | Ends of path * item * path
let levels=Array.init 200000 (fun i -> Symbol.level(Symbol.nat i))
let above (i,_) (j,_) = levels.(i)>levels.(j) || (levels.(i)=levels.(j) && i>j)
let rec append x = function
 | E->N(E,x,E)
 | N(l,y,r) as t -> if above x y then N(t,x,E) else N(l,y,append x r)
let rec take = function
 | E->None,E
 | N(E,y,r)->Some y,r
 | N(l,y,r)->let z,l'=take l in z,N(l',y,r)
(* Paths list the exposed end first. Left frames store a right sibling,
   right frames a left sibling. Only the pivot belongs to neither path. *)
let rec left p=function E->p | N(l,y,r)->left ((y,r)::p) l
let rec right p=function E->p | N(l,y,r)->right ((y,l)::p) r
let close_right p=List.fold_left(fun t (x,l)->N(l,x,t)) E p
let expose=function E->Empty | N(l,y,r)->Ends(left [] l,y,right [] r)
let snoc x=function
 | Empty->Ends([],x,[])
 | Ends(l,y,r) when above x y->Ends(l @ [y,close_right r],x,[])
 | Ends(l,y,r)->
   let rec gather t=function
    | (z,a)::rest when above x z->gather (N(a,z,t)) rest
    | rest->(x,t)::rest in
   Ends(l,y,gather E r)
let uncons=function
 | Empty->None,Empty
 | Ends([],y,r)->Some y,expose(close_right r)
 | Ends((z,t)::l,y,r)->Some z,Ends(left l t,y,r)

(* Suspensions are referenced by stable exact descriptors, never compared
   by forcing them. Each rotation is interned by its input front and rear.
   No dependency on a mutable Adapton input is hidden inside a suspension. *)
type front = Ready of item list | Delay of int * int
type q = Batched of item list * item list | Tree of tree | Fingers of ends
       | Bank of bool * int * front * int * item list
let empty=function
 | "lists"->Batched([],[]) | "tree"->Tree E | "ends"->Fingers Empty
 | "eager"->Bank(false,0,Ready [],0,[]) | "lazy"->Bank(true,0,Ready [],0,[])
 | _->assert false
let rotations=Hashtbl.create 32
let suspended : (int*int,(item * front) Lazy.t) Hashtbl.t=Hashtbl.create 32
let forced=ref 0 and reversed=ref 0 and peak=ref 0 and executed=ref 0
let reset_counts ()=forced:=0;reversed:=0;peak:=0;executed:=0
let clear ()=Hashtbl.reset rotations;Hashtbl.reset suspended;reset_counts()
let rev xs=let n=List.length xs in reversed:= !reversed+n;peak:=max !peak n;List.rev xs
let head=function
 | Ready(x::xs)->x,Ready xs
 | Delay(i,k)->Lazy.force(Hashtbl.find suspended (i,k))
 | Ready []->assert false
let rec delay i k f r =
 if not(Hashtbl.mem suspended (i,k)) then
   Hashtbl.add suspended (i,k) (lazy(
     incr forced;
     match f with
      | Ready []->head(Ready(rev r))
      | _->let v,f'=head f in v,delay i (k+1) f' r));
 Delay(i,k)
let rotate f r =
 let i=match Hashtbl.find_opt rotations (f,r) with
 |Some i->i |None->let i=Hashtbl.length rotations in Hashtbl.add rotations (f,r) i;i in
 delay i 0 f r
let bank lazy_ n f m r =
 if m<=n then Bank(lazy_,n,f,m,r) else
 let f'=if lazy_ then rotate f r else match f with
 |Ready l->Ready(l @ rev r) |_->assert false in
 Bank(lazy_,n+m,f',0,[])
let push x=function
 |Batched(l,r)->Batched(l,x::r)
 |Tree t->Tree(append x t)
 |Fingers t->Fingers(snoc x t)
 |Bank(b,n,f,m,r)->bank b n f (m+1) (x::r)
let pop=function
 |Batched([],[]) as q->None,q
 |Batched([],r)->(match rev r with x::xs->Some x,Batched(xs,[])|_->assert false)
 |Batched(x::xs,r)->Some x,Batched(xs,r)
 |Tree t->let v,t'=take t in v,Tree t'
 |Fingers t->let v,t'=uncons t in v,Fingers t'
 |Bank(_,0,_,_,_) as q->None,q
 |Bank(b,n,f,m,r)->let x,f'=head f in Some x,bank b (n-1) f' m r
(* The front and rear together with a FIFO of sealed spans form ONE queue.
   Sealed spans end at a push with a high enough level. Both partial chunks
   survive a command boundary. Keys of sealed spans identify their contents
   exactly within this run; the pivot priority uses only the last push name. *)
type state = Single of q | Open of int * item list * q * item list
let revisions=Hashtbl.create 1024
let versions=Hashtbl.create 1024
let handles : (int,item list cell) Hashtbl.t=Hashtbl.create 1024
let seals=ref 0 and refills=ref 0 and turns=ref 0
let seal ((last,_) as x) rear =
 incr seals;
 let xs=x::rear in
 let version=match Hashtbl.find_opt versions xs with
 |Some v->v
 |None->
    let v=Hashtbl.length versions in
    let revision=Option.value ~default:0 (Hashtbl.find_opt revisions last) in
    Hashtbl.replace revisions last (revision+1);
    let name=Symbol.call (Symbol.tag (Symbol.nat last) "span") (Symbol.nat revision) in
    let c=cell name (List.rev xs) in
    Hashtbl.add versions xs v;Hashtbl.add handles v c;v in
 last,version
let initial kind k=if k<0 then Single(empty kind) else Open(k,[],empty kind,[])
let add_item x=function
 | Single q->Single(push x q)
 | Open(k,f,q,r)->if levels.(fst x)>=k*Symbol.level_unit
   then Open(k,f,push (seal x r) q,[]) else Open(k,f,q,x::r)
let remove_item=function
 | Single q->let v,q'=pop q in v,Single q'
 | Open(k,x::xs,q,r)->Some x,Open(k,xs,q,r)
 | Open(k,[],q,r)->
   match pop q with
   |Some(_,v),q'->incr refills;
     (match get (Hashtbl.find handles v) with
      |x::xs->Some x,Open(k,xs,q',r)|_->assert false)
   |None,_->
     (match List.rev r with
      |[]->None,Open(k,[],q,[])
      |x::xs->incr turns;Some x,Open(k,xs,q,[]))

let clear_base=clear
let reset_base=reset_counts
let reset_counts ()=reset_base();seals:=0;refills:=0;turns:=0
let clear ()=clear_base();Hashtbl.reset revisions;Hashtbl.reset versions;Hashtbl.reset handles;reset_counts()
let run (q,source) =
 let commands=get source in
 executed:= !executed+Array.length commands;
 let q=ref q and out=ref [] in
 Array.iter(function Push x->q:=add_item x !q | Pop request->
   let v,q'=remove_item !q in q:=q';out:=(request,v):: !out)commands;
 !q,List.rev !out
type block=Symbol.t*cmd array
let blocks k stream =
 let emit pending acc=match List.rev pending with []->acc | x::_ as xs->
 (Symbol.tag (Symbol.nat (id x)) "fifo",Array.of_list xs)::acc in
 let rec loop pending acc=function
 |[]->Array.of_list(List.rev(emit pending acc))
 |x::xs when levels.(id x)>=k*Symbol.level_unit ->loop [x] (emit pending acc) xs
 |x::xs->loop(x::pending)acc xs in
 loop [] [] stream
let replay kind level bs =
 let q=ref(initial kind level) in
 let results=Array.map(fun (name,cmds)->
  let source=cell (Symbol.tag name "commands") cmds in
  let next,ys=memo name run (!q,source) in q:=next;ys)bs in !q,results
let fresh bs =
 let q=Queue.create() in
 let results=Array.map(fun (_,cmds)->
  let out=ref [] in Array.iter(function Push x->Queue.add x q |Pop p->out:=(p,Queue.take_opt q):: !out)cmds;
  List.rev !out)bs in q,results
let rec drain q acc=match remove_item q with None,_->List.rev acc|Some x,q'->drain q' (x::acc)
let check bs (q,out)=
 let expected,ys=fresh bs in
 assert(out=ys);assert(drain q []=List.of_seq(Queue.to_seq expected))
let kinds=["lists";"eager";"lazy";"tree";"ends"]
let workload n w edit j =
 let p i=Push(i,i mod 7) and d i=Pop(i,i mod 5) in
 let prefix=List.init w(fun i->if edit="payload"&&i=w/2&&j>0 then Push(i,100+j) else p i) in
 let body=List.init n(fun i->if i mod 2=0 then d(w+i) else p(w+i)) in
 let extra=if j=0 then [] else match edit with
 |"pair"->[p(100000+2*j);d(100001+2*j)]
 |"shift"->[p(100000+2*j)]
 |_->[] in
 prefix @ (match body with a::b::rest->a::b::extra @ rest|_->assert false) @ List.init w(fun i->d(n+w+i))
let test ()=
 let rnd=Random.State.make[|231|] in
 let random i=if Random.State.bool rnd then Push(i,i mod 4) else Pop(i,100+i) in
 let base=List.init 400 random in
 let rec insert k x xs=match xs with y::ys when k>0->y::insert(k-1)x ys|_->x::xs in
 let rec mutate i xs acc=if i=100 then List.rev acc else
 let xs=if i mod 3=0 then List.filter(fun c->id c<>i)xs else
 insert (Random.State.int rnd (List.length xs)) (random (500+i)) xs in
 mutate(i+1)xs(xs::acc) in
 let cases=[[];[Pop(999,17)];base]@mutate 0 base []@[base;[]] in
 List.iter(fun level->List.iter(fun kind->set_mode Performance;clear();
  let old=List.map(fun xs->let bs=blocks 3 xs in let r=replay kind level bs in check bs r;bs,r)cases in
  List.iter(fun (bs,r)->check bs r)old)kinds)[-1;0;2;5;15];
 (* Structural equality of the two-ended view against the plain tree. *)
 List.iter(fun xs->ignore(List.fold_left(fun (t,e) c->
  let t,e=match c with Push x->append x t,snoc x e |Pop _->snd(take t),snd(uncons e) in
  assert(expose t=e);t,e)(E,Empty)xs))cases
let clock=Unix.gettimeofday
let experiment n w k level edit =
 let streams=Array.init 9 (fun j->blocks k (workload n w edit j)) in
 let phases=[|0;1;0;2;0;3;0;4;0;5;0;6;0;7;0;8;0|] in
 let valid=Array.map fresh streams in
 List.iter(fun kind->
 for rep=0 to 5 do
  set_mode (if rep=0 then Performance else Timing);clear();Gc.full_major();
  let rows=Array.mapi(fun step j->
   reset_counts();reset_stats();
   let bs=streams.(j) in
   let before=Gc.allocated_bytes() in let t=clock() in
   let result=if kind="fresh" then Either.Left(fresh bs) else Either.Right(replay kind level bs) in
   let us=(clock()-.t)*.1e6 in let bytes=Gc.allocated_bytes()-.before in
   let s=stats() in
   let work=if kind="fresh" then n+2*w+(if j=0||edit="payload" then 0 else if edit="pair" then 2 else 1) else !executed in
   let row=Printf.sprintf "%s,%d,%d,%d,%s,%d,%d,%d,%d,%d,%d,%d,%d,%d,%.3f,%.0f,%d,%d,%d,%d,%d,%d" edit n w k kind rep step (Array.length bs) work s.reuses s.misses !forced !reversed !peak us bytes (Hashtbl.length suspended) level !seals !refills !turns (Hashtbl.length versions) in
   let expected,ys=valid.(j) in
   (match result with
   |Either.Left(q,a)->assert(a=ys && Queue.length q=Queue.length expected)
   |Either.Right(q,a)->assert(a=ys);if rep=0 then assert(drain q []=List.of_seq(Queue.to_seq expected)));
   row) phases in Array.iter print_endline rows
 done)(if level<0 then "fresh"::kinds else kinds)
(* Explicit command cuts for the illustrated history. Item level is 2.
   A change to push 2 is followed by undo. *)
let example ()=
 set_mode History;clear();
 let pass value =
  let p i=Push(i,if i=2 then value else i) and d i=Pop(i,i) in
  let groups=[[p 1;p 0];[p 2;p 12];[p 4;p 16];[p 5;p 22];[p 7;d 8];
              [d 9;d 10;d 11;d 13];[d 14;d 15;d 18;d 19;d 20]] in
  let bs=Array.of_list(List.map(fun xs->
    Symbol.tag(Symbol.nat(id(List.hd xs))) "fifo",Array.of_list xs)groups) in
  let q,answers=replay "ends" 2 bs in
  check bs (q,answers);
  assert(List.map snd (Array.to_list answers |> List.concat)=
    List.map (fun i->Some(i,if i=2 then value else i))[1;0;2;12;4;16;5;22;7] @ [None])
 in pass 2;pass 42;pass 2; History.to_json(history())
let ()=
 test();
 let a=example() in assert(a=example());
 Out_channel.with_open_text "example.json" (fun f->output_string f a);
 if Array.length Sys.argv>1 then exit 0;
 print_endline "edit,body,width,level,queue,rep,step,blocks,executed,hits,misses,lazy_bodies,reversed,largest_reverse,us,allocated_bytes,suspensions,item_level,seals,refills,turns,versions";
 List.iter(fun edit->List.iter(fun level->List.iter(fun k->
 experiment 16384 256 k level edit)[5;7])[-1;3;5;7])["pair";"payload";"shift"]
