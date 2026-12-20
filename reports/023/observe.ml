(* Fixture-only outer observer. These two runs use immutable stored values.
   Compare values directly before history printing can truncate them. *)
open Engine
let previous = ref SM.empty
let capture () =
 assert (!e.stack=[]);
 let current=ref SM.empty in
 ST.iter(fun (s:slot)->
  match s.node with
  | N_cell v | N_thunk {result=Some v;_}->current:=SM.add s.name v !current
  | _->()) !g.slots;
 let changed=SM.fold(fun k v xs->
   match SM.find_opt k !previous with
   | Some old when not(same_value v old)->Symbol.to_string k::xs
   | _->xs) !current [] in
 if not(SM.is_empty !previous)then(
   let file=open_out_gen [Open_creat;Open_append;Open_text] 0o644 "values.txt" in
   output_string file(String.concat " " (Stdlib.List.sort String.compare changed)^"\n");
   close_out file);
 previous:= !current
