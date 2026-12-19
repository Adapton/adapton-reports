from pathlib import Path
s=Path('blevel.ml').read_text()
s=s[:s.index('let a,b=')]+s[s.index('let base='):]
s=s[:s.index('(* Two chambers')]+'''let track=Array.make (edits+1) (-1)
let ()=
 let center=3*k*w+17*k/2 in
 let valid u=base.(u) && man u center<=2*k && u<>start && u<>goal in
 let used=Array.make n false and rng=Random.State.make [|seed;k;20|] in
 let rec visit i u=
   used.(u)<-true;track.(i)<-u;
   if i=edits then true else (
    let opts=ref [] in
    neighbors u(fun v->if valid v && not used.(v) then opts:=(Random.State.bits rng,v):: !opts);
    if List.exists(fun (_,v)->visit (i+1) v)(List.sort compare !opts) then true
    else (used.(u)<-false;false)) in
 let rec start_at r=let ok=ref false in
  for u=0 to n-1 do if not !ok && valid u && man u center=r then ok:=visit 0 u done;
  if not !ok then (assert(r<2*k);start_at(r+1)) in
 start_at 0;
 assert(List.length(List.sort_uniq compare(Array.to_list track))=edits+1);
 Array.iteri(fun i u->assert(valid u && (i=0 || man track.(i-1) u=1)))track
'''+s[s.index('let block='):]
s=s[:s.index('let expected=')]+'''let expected=Array.map reference track
'''+s[s.index('let algorithms='):]
s=s.replace('data.(a)<-false','data.(track.(0))<-false').replace('(if rep=0 then 2 else edits)','edits').replace('data.(a)<-e mod 2=1;data.(b)<-e mod 2=0;', 'let a=track.(e-1) and b=track.(e) in data.(a)<-true;data.(b)<-false;').replace('expected.(e mod 2)','expected.(e)')
s=s.replace('let bfs_span','''let edit=ref 0
let active=Hashtbl.create 256
let popped=ref []
let prior=Hashtbl.create 256
let bfs_span''').replace(' bump spans;',' bump spans;if !checks then popped:=[];').replace('rest->bump pops;', 'rest->bump pops;if !checks then popped:=u:: !popped;')
s=s.replace(' try go q0 with',' try go q0 with')
s=s.replace('else loop()) in loop ()','''else loop()) in
 let out=loop() in
 if !checks then Hashtbl.replace active j (!edit,List.rev !popped,(match out with Done _->None|Next(u,_)->Some u));
 out''')
s=s.replace('  pops:=0;', '  edit:=e;pops:=0;')
s=s.replace('  let rb,ra=', '''  if rep=0 && kind='C' then (
    let rec collect j=
     let last,xs,next=Hashtbl.find active j in
     let prev=Hashtbl.find_opt prior j in
     Printf.eprintf "%d,%d,%d,%d,%d,%d,%d,%d\\n" e track.(e) j last (List.length xs) (List.hd xs) (List.hd(List.rev xs)) (if prev=Some xs then 1 else 0);
     (j,xs)::(match next with None->[]|Some u->collect u) in
    let blocks=collect (-1) in
    Hashtbl.clear prior;List.iter(fun(j,xs)->Hashtbl.replace prior j xs)blocks);
  let rb,ra=''')
s=s.replace('let ()=Printf.eprintf "%d,%d,%d,%d,%d,%d\\n" seed k span_level page_level m depth;','let ()=')
Path('unique.ml').write_text(s)
# An independent, untimed layer-list traversal checks every popped tile.
s=s.replace('let expected=Array.map reference track','''let expected=Array.map reference track
let fresh_order rock =
 let seen=Array.make n false in seen.(goal)<-true;
 let rec loop layer next acc=match layer,next with
 |[],[]->List.rev acc
 |[],_->loop next [] acc
 |u::rest,_->let acc=u::acc in
 if man u start=1 then List.rev acc else (
  let more=ref next in
  neighbors u(fun v->if not seen.(v) && v<>rock && base.(v)
   then(seen.(v)<-true;more:=v:: !more));
  loop rest !more acc) in
 loop [goal] [] []''').replace('let blocks=collect (-1) in','''let blocks=collect (-1) in
    assert(List.concat_map snd blocks=fresh_order track.(e));''')
Path('unique.ml').write_text(s)
