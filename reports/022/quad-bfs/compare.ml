let prior=Hashtbl.create 32
let record p past pending=
 let norm=List.map (List.sort Int.compare) in
 (match Hashtbl.find_opt prior p with
 | None->()
 | Some(a,b)->Printf.eprintf "args %d recent %b sets %b pending %b sets %b\n" p (a=past) (norm a=norm past) (b=pending) (norm(Array.to_list b)=norm(Array.to_list pending)));
 Hashtbl.replace prior p (past,pending)
