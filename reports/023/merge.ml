(* Small tree-input example for the design guide. Choose stable symbols
   whose actual whole levels match the worked example. *)
open Engine
open Level_tree
let name = Symbol.text
let symbol i =
 let level = match i with 2|8|14|19 -> 2 | 5|16 -> 3 | 11 -> 4 | _ -> 0 in
 let rec find j =
  let s=name (Printf.sprintf "%c%d" (Char.chr(65+i)) j) in
  if Symbol.whole_level s=level then s else find(j+1)
 in find 0
let le (x:int) y = x<=y
let rec sort (t,nil) = match get t with
 | Empty -> None
 | Element(s,xs) -> leaf_sort (s,xs,nil,le)
 | Binary{symbol=s;left;right;_} ->
    let l=memo (Symbol.tag s "CL") sort (left,nil) in
    let r=memo (Symbol.tag s "CR") sort (right,nil) in
    within_space (Symbol.tag s "merge") (fun () -> chunk_merge_by(l,0,r,0,2,nil,le))
let convert h=Option.get(from_list(get h))
let answer (tree,nil)=chunk_stream_tree(memo (name "sort") sort (force tree,nil))
(* Outside demand. Read the actual pointers and full chunks, which the
   history printer can abbreviate. No force or get is needed. *)
let inspect h tree result =
 let show=Symbol.to_string in
 let label c=show(cell_name c) in
 let ids a=String.concat "" (Array.to_list(Array.map(fun s->String.sub(show s)0 1)a))in
 let log=Printf.eprintf in
 log "@\n";
 let rec input c=match Option.get(peek c)with
 |None->log "list %s -\n"(label c)
 |Some (v:int in_chunk List.list_cell)->log "list %s %s %s\n"(label c)(ids(Array.map fst v.element))(label v.next);input v.next in
 let rec stream (t:int chunk_list thunk)=match Option.get(peek_thunk t)with
 |None->()
 |Some v->log "stream %s %s %s\n"(show(thunk_name t))(ids(Array.map snd v.chunk))(show(thunk_name v.next));stream v.next in
 let rec walk layer symbols t sortName=
   Option.iter(fun s->stream(thunk_at s))sortName;
   match Option.get(peek t)with
   |Empty->assert false
   |Element(_,a)->log "%s %s %s\n" layer(label t)(ids(symbols a))
   |Binary{left;right;symbol;_}->
    log "%s %s - %s %s\n" layer(label t)(label left)(label right);
    let side tag=Option.map(fun _->Symbol.tag symbol tag)sortName in
    walk layer symbols left(side "CL");walk layer symbols right(side "CR") in
 input h;
 walk "input" (Array.map fst) (Option.get(peek_thunk tree)) (Some(name "sort"));
 walk "output" (Array.map snd) (Option.get result) None
let () =
 set_mode History;
 let a=Array.mapi(fun i x->symbol i,x)[|8;2;5;1;7;3;4;6;15;21;12;9;22;17;11;23;14;10;18;13;20;16;19|] in
 let h=cell(name "head")(List.of_array(chunk_input a 2)) in
 let tree=thunk(name "convert") convert h in
 let nil=thunk(name "end") nil_chunks () in
 let root=thunk(name "demand") answer (tree,nil) in
 let check expected =
   let result=force root in inspect h tree result;
   let rec walk t = match Option.get(peek t) with
   | Element(_,a)-> Array.to_list(Array.map snd a)
   | Binary{left;right;_}->walk left @ walk right
   | Empty->[] in
   let ids=Array.of_list(walk(Option.get result)) in
   assert(Array.length ids=23); Array.iteri(fun i c->assert(Symbol.equal ids.(i)(symbol(Char.code c-65))))(Array.init 23(String.get expected))
 in
 check "DBFGCHEALROKTQIVNSWUJMP";
 let c=Option.get(Option.get(peek h)) in
 let xs=Array.copy c.element in xs.(1)<-symbol 1,6;
 put h (Some {c with element=xs});
 check "DFGCBHEALROKTQIVNSWUJMP";
 print_endline(History.to_json(history()))
