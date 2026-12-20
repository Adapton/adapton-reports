(* Outer inspection after the demand returns. No gets or forces. *)
let snapshot t reservations =
 let key s=if Symbol.equal s (Symbol.tag names.(0)"close") then "0-close"
  else string_of_int(Option.get(Array.find_index(Symbol.equal s)names))in
 let rec walk node=match Option.get(peek node)with
 |Empty->assert false
 |Element(s,a)->Printf.eprintf "leaf %s" (key s);
   Array.iter(fun(i,_)->Printf.eprintf " %d" i)a;Printf.eprintf "\n"
 |Binary{symbol;level;left;right}->Printf.eprintf "fork %s %d\n"(key symbol)level;walk left;walk right in
 Printf.eprintf "answer\n";
 L.iter(fun(a,p,b)->Printf.eprintf "reserve %d %d %d\n" a p b)(L.rev reservations);
 let rec stream (h:int chunk_list thunk)=match Option.get(peek_thunk h)with
 |None->()
 |Some c->Printf.eprintf "chunk %s"(key c.name);
   Array.iter(fun(i,_)->Printf.eprintf " %d" i)c.chunk;Printf.eprintf "\n";stream c.next in
 stream(thunk_at(Symbol.text "head"));walk(Option.get t)
