(* Point identity is independent of coordinate and encounter order. *)
let tau=2.*.Float.pi
let random ()=Random.State.float rng 1.
let round x=int_of_float(Float.round x)
let phase=random()
let cloud=Array.init n(fun i->
 let a=tau*.(if scenario="circle"then
    phase+.(float i+.0.15+.0.70*.random())/.float n else random())in
 let radius=match scenario with
 |"gaussian"->100000000.*.sqrt(-2.*.log(1.-.random()))
 |"disk"->500000000.*.sqrt(random())
 |"circle"->500000000.
 |_->invalid_arg scenario in
 let x=round(radius*.cos a) and y=round(radius*.sin a) in
 assert(abs x<=700000000 && abs y<=700000000);x,y)
let swap a b=let v=cloud.(a)in cloud.(a)<-cloud.(b);cloud.(b)<-v
let ()=
 for i=n-1 downto 1 do swap i (Random.State.int rng(i+1)) done;
 let extreme op=let j=ref 0 in
   for i=1 to n-1 do if op cloud.(i) cloud.(!j) then j:=i done;!j in
 swap 0(extreme (<));swap(n-1)(extreme (>))
let xs=Array.map fst cloud and initial=Array.map snd cloud
let active=Array.make n true
let changes=
 let gen=Random.State.make[|seed;17|] in
 let pool=Array.init(n-2)(fun i->i+1)in
 Array.init (edits/2)(fun i->let j=i+Random.State.int gen(n-2-i)in
 let x=pool.(j)in pool.(j)<-pool.(i);x)
let inputs:int in_chunk cell array ref=ref [||]
let originals:int in_chunk array ref=ref [||]
let input_owner=Array.make n 0
let input_tree items=
 let a=chunk_input items k in
 originals:=Array.map snd a;
 inputs:=Array.mapi(fun j(s,c)->Array.iter(fun(_,i)->input_owner.(i)<-j)c;cell(Symbol.tag s "members")c)a;
 Option.get(from_list(List.of_array a))
let remove i restore=
 let j=input_owner.(i)in
 let original= !originals.(j) in
 let value=if restore then original else
 Array.of_list(L.filter(fun(_,v)->v<>i)(Array.to_list original)) in
 put !inputs.(j) value
