open Engine
let inf=1000000
type board={seed:int;start:int;hazel:int;tiles:string}
let boards=List.map(fun s->Scanf.sscanf s "%d %d %d %d %s"(fun seed _ start hazel tiles->{seed;start;hazel;tiles}))
 (In_channel.with_open_text "../snapshots.txt" In_channel.input_lines)
let width=ref 14 and size=ref 224
let neighbors u f=
 let w= !width in
 if u>=w then f(u-w) 0;
 if u mod w<w-1 then f(u+1) 1;
 if u< !size-w then f(u+w) 2;
 if u mod w>0 then f(u-1) 3
let near u v=abs(u mod !width-v mod !width)+abs(u/ !width-v/ !width)=1
(* 0 blocked, 1 open, 2 source *)
let decode strict=function '#'->0|'s' when strict->0|'G' when strict->0|'g'|'G'->2|_->1
let grid b=Array.init !size(fun i->decode false b.tiles.[i])
let sources g=let r=ref [] in Array.iteri(fun i v->if v=2 then r:=i:: !r)g;List.rev !r
let fresh g src start=
 let seen=Array.make !size false in
 List.iter(fun i->seen.(i)<-true)src;
 let rec loop d xs acc=match xs with
 |[]->if acc=[] then (-1,-1) else loop (d+1) acc []
 |u::us->if near u start then (d,u) else (
   let out=ref acc in neighbors u(fun v _->if not seen.(v)&&g.(v)>0 then (seen.(v)<-true;out:=v:: !out));
   loop d us !out) in loop 1 src []
let field g src=
 let d=Array.make !size inf and q=Queue.create() in
 List.iter(fun i->d.(i)<-0;Queue.add i q)src;
 while not(Queue.is_empty q)do let u=Queue.take q in
   neighbors u(fun v _->if g.(v)>0&&d.(v)=inf then(d.(v)<-d.(u)+1;Queue.add v q)) done;d
module Q=Set.Make(struct type t=int*int let compare=compare end)
let counted=ref false
let counters=Array.make 10 0
let inc i=if !counted then counters.(i)<-counters.(i)+1
(* Open new paths first, then process removals. Lose a distance only when no old shortest
   predecessor remains. Seed the invalidated region at its live boundary. *)
let updater g d publish =
 let old=Array.make !size (-1) in
 fun changes->
 let dirty=ref [] and holes=ref [] and q=Queue.create() and pending=ref Q.empty in
 let set u x=if old.(u)<0 then(old.(u)<-d.(u);dirty:=u:: !dirty);d.(u)<-x in
 let lose u=if d.(u)<inf then (Queue.add(u,d.(u))q;set u inf;holes:=u:: !holes;inc 0) in
 let offer u x=if x<d.(u) then(set u x;pending:=Q.add(x,u) !pending) in
 let seed u=if g.(u)=2 then offer u 0 else if g.(u)>0 then neighbors u(fun v _->offer u (d.(v)+1)) in
 let drain()=
while not(Q.is_empty !pending)do
   let ((x,u) as a)=Q.min_elt !pending in pending:=Q.remove a !pending;
   if x=d.(u) then(inc 1;neighbors u(fun v _->if g.(v)>0 then offer v (x+1))) done in
 List.iter(fun(u,t)->if t>g.(u) then(g.(u)<-t;seed u))changes;
 drain();
 List.iter(fun(u,t)->if t=0 || g.(u)=2 && t<>2 then(g.(u)<-0;lose u))changes;
 while not(Queue.is_empty q)do let u,x=Queue.take q in
   neighbors u(fun v _->if d.(v)=x+1 then(
     let ok=ref false in neighbors v(fun z _->if d.(z)=x then ok:=true);
     if not !ok then lose v)) done;
 List.iter(fun(u,t)->g.(u)<-t)changes;
 List.iter seed !holes;List.iter(fun(u,_)->seed u)changes;
 drain();
 List.iter(fun u->if old.(u)<>d.(u) then(inc 2;publish u);old.(u)<- -1) !dirty
type layout={page:int array;starts:int array;names:Symbol.t array}
let layout k=
 let p=Array.make !size 0 and a=ref [] and j=ref (-1) in
 for i=0 to !size-1 do
   if i=0||Symbol.level(Symbol.nat i)>=k*Symbol.level_unit then(incr j;a:=i:: !a);
   p.(i)<- !j done;
 let starts=Array.of_list(List.rev(!size:: !a))in
 {page=p;starts;names=Array.init (!j+1)(fun i->Symbol.nat starts.(i))}
let dn=Symbol.text "distance" and hn=Symbol.text "hop" and jn=Symbol.text "pair"
let locs=Array.init 224(fun i->Symbol.tag(Symbol.nat i)"position")
let make mode l g src =
 let named=mode="named" in let mode=if named then "test" else mode in
 let d=field g src in
 let plain=mode="field" and test=mode="test"||mode="both" in
 let split=mode="split"||mode="test" in
 let copy j=Array.sub d l.starts.(j)(l.starts.(j+1)-l.starts.(j))in
 let pages=if plain then [||] else Array.mapi(fun j name->cell name(copy j))l.names in
 let touched=Array.make(Array.length pages)false and batch=ref [] in
 let update=updater g d (fun i->if not plain then(
   let j=l.page.(i)in if not touched.(j)then(touched.(j)<-true;batch:=j:: !batch)))in
 let edit changes=update changes;
   List.iter(fun j->inc 3;put pages.(j)(copy j);touched.(j)<-false) !batch;batch:=[] in
 let read i path=let j=l.page.(i)in get_at pages.(j)(Proj.index(i-l.starts.(j))::path)in
 let exact i=if plain then d.(i) else (inc 4;read i []) in
 let equal i x=if test then(inc 5;read i [Proj.Test_int(Proj.Eq,x)])else exact i=x in
 let distance start=
   inc 6;
   if test then (
     let winner=ref (-1) in
     neighbors start(fun i _->inc 7;if !winner<0||d.(i)<d.(!winner)then winner:=i);
     let best=exact !winner in
     neighbors start(fun i _->if i<> !winner then(inc 5;if read i [Proj.Test_int(Proj.Lt,best)]then failwith "winner"));
     best)
   else (let best=ref inf in neighbors start(fun i _->best:=min !best(exact i));!best) in
 (* At layer r, first discovery minimizes (parent rank, direction).
    Prepending reverses that order. Negate the whole key at every layer. *)
 let hop start best=
   inc 8;
   if best=inf then -1 else
   let choices=ref [] in neighbors start(fun i _->if equal i best then choices:=i:: !choices);
   match !choices with [u]->u|us->
   inc 9;
   let cache=Hashtbl.create 16 in
   let rec rank u r=if r=0 then [u] else match Hashtbl.find_opt cache u with
     |Some key->key
     |None->
       let least=ref None in
       neighbors u(fun v dir->if equal v (r-1)then(
         let k=rank v (r-1),(dir+2)mod 4 in
         if !least=None||k<Option.get !least then least:=Some k));
       let key,dir=Option.get !least in
       let result=List.rev_append(List.rev_map (~-) key)[-dir]in
       Hashtbl.add cache u result;result in
   snd(List.fold_left(fun acc u->min acc(rank u best,u))([max_int],-1)us) in
 let pair start=let b=distance start in b,hop start b in
 let pick (start,b)=hop start b in
 let query start=
   let x,u=if plain then pair start else if split then(
     let b=memo dn distance start in b,memo hn pick (start,b))
   else memo jn pair start in
   (if x=inf then -1 else x+1),u in
 let ask s=if named then within_space locs.(s)(fun()->query s)else query s in
 edit,ask,d
type job={init:int array;src:int list;start0:int;steps:((int*int)list*int*int list)list;expected:(int*int)array;space:Symbol.t}
let job id init start0 steps=
 let g=Array.copy init in let src=sources g in
 let steps=List.map(fun(c,s)->List.iter(fun(i,x)->g.(i)<-x)c;c,s,sources g)steps in
 Array.blit init 0 g 0 !size;
 let expected=Array.of_list(fresh g src start0::List.map(fun(c,s,t)->List.iter(fun(i,x)->g.(i)<-x)c;fresh g t s)steps)in
 {init;src;start0;steps;expected;space=Symbol.tag(Symbol.nat id)"board"}
let replay id b=
 let g=grid b and c=ref [] in
 Array.iteri(fun i x->if x<>decode true b.tiles.[i]then c:=(i,0):: !c)g;
 let j=job id g b.start [!c,b.start;List.map(fun(i,_)->i,g.(i)) !c,b.start] in
 assert(snd j.expected.(0)=b.hazel);j
let live seed=
 let bs=List.filter(fun b->b.seed=seed)boards in
 let a=List.hd bs in let last=grid a in
 let steps=List.map(fun b->let c=ref [] in
   Array.iteri(fun i x->if last.(i)<>x then(c:=(i,x):: !c;last.(i)<-x))(grid b);
   !c,b.start)(List.tl bs) in
 let j=job seed (grid a) a.start steps in
 List.iteri(fun i b->assert(snd j.expected.(i)=b.hazel))bs;j
let scaled k region seed=
 let w= !width and h=16*k in
 let start=w/2 and goal=6*k*w+10*k in
 let mask=(List.find(fun b->b.seed=seed)boards).tiles in
 let a,b=match region with "start"->start+1,start+w|"goal"->goal-1,goal-w|_->(h-1)*w,(h-1)*w+1 in
 let g=Array.init !size(fun i->if mask.[(i/w mod 16)*14+i mod w mod 14]='#'then 0 else 1)in
 List.iter(fun i->g.(i)<-1)[start;start+1;start+w;goal-1;goal-w;(h-1)*w;(h-1)*w+1];
 g.(goal)<-2;g.(a)<-0;
 job seed g start (List.init 64(fun i->(if i mod 2=0 then [a,1;b,0] else [b,1;a,0]),start))
let run label jobs rep (mode,k,l)=
 counted:=rep=0;set_mode(if !counted then Performance else Timing);
 Gc.full_major();Array.fill counters 0 10 0;
 let t0=Sys.time() in
 let runs=List.map(fun j->
   let g=Array.copy j.init in
   let edit,ask,d=if mode="fresh" then
     (fun c->List.iter(fun(i,x)->g.(i)<-x)c),(fun _->assert false),[||]
   else within_space j.space(fun()->make mode l g j.src)in
   let demand s src=if mode="fresh" then fresh g src s else within_space j.space(fun()->ask s)in
   let initial=demand j.start0 j.src in
   if !counted then assert(initial=j.expected.(0));
   fun()->List.iteri(fun i(c,s,src)->
     edit c;let ans=demand s src in
     if !counted then (
       if ans<>j.expected.(i+1) then failwith(Printf.sprintf "%s %s %d" label mode i);
       if mode<>"fresh" then assert(d=field g src)))j.steps)jobs in
 let init=Sys.time()-.t0 in
 let nodes,edges=if !counted then graph_size()else 0,0 in
 reset_stats();Array.fill counters 0 10 0;
 let t=Sys.time() in List.iter(fun f->f())runs;
 let updates=Sys.time()-.t in let st=stats() in
 Printf.printf "%s,%d,%s,%d,%d,%.0f,%.0f,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d"
 label !width mode k rep (init*.1e6)(updates*.1e6)nodes edges st.gets st.forces st.edge_signals st.repair_checks st.reevaluations st.misses st.readers_scanned st.puts;
 Array.iter(Printf.printf ",%d")counters;print_newline()
let bench k label jobs=
 let levels=List.map(fun l->l,layout l)[0;3;5;7;9]in
 let variants=Array.of_list(["fresh",(-1),snd(List.hd levels);"field",(-1),snd(List.hd levels)]@
 List.concat_map(fun(l,p)->List.map(fun m->m,l,p)(if l=5 then (if label="live" then ["joint";"both";"split";"test";"named"]else ["joint";"both";"split";"test"])else["test"]))levels)in
 let cases=Array.make 4 0 in
 List.iter(fun j->Array.iteri(fun i(d,h)->if i>0 then(let x,y=j.expected.(i-1) in
   let a=2*Bool.to_int(d<>x)+Bool.to_int(h<>y) in cases.(a)<-cases.(a)+1))j.expected)jobs;
 Printf.eprintf "%s,%d,%d,%d,%d,%d,%d\n%!"label !width(List.length jobs)cases.(0)cases.(1)cases.(2)cases.(3);
 let n=Array.length variants in
 let phase=Sys.getenv_opt "PHASE" in
 for r=(if phase=Some "timing" then 1 else 0) to (if phase=Some "check" then 0 else int_of_string Sys.argv.(1)) do for i=0 to n-1 do run label jobs r variants.((i+r)mod n)done done
let ()=
 if Sys.argv.(2)="actual"then(
   bench 1 "policy" (List.mapi replay boards);
   bench 1 "live" (List.init 16(fun i->live(12345+i))))
 else List.iter(fun k->width:=14*k;size:=224*k*k;
   List.iter(fun r->bench k r (List.map(scaled k r)[12345;12346;12347]))(if k=16 then ["start";"remote"] else ["start";"goal";"remote"]))[1;2;4;8;16]
