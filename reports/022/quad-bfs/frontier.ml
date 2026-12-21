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

