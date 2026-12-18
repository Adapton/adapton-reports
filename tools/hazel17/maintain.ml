(* Same K0 loop, version namespace and spread sequence as scale.py. *)
module A=Adapton
module L=A.Loop
module H=A.Hash_trie
module M=Map.Make(String)
let sym=A.Symbol.text
let variant=Sys.argv.(1)
let n=5000
let calls=ref 0
let checks=ref 0
type rhs = Lit of int | Var of string
let bytes () = Gc.compact (); (Gc.stat ()).live_words * (Sys.word_size/8)
module type ENV = sig
  type 'a t
  val empty : A.Symbol.t -> int -> 'a t
  val add : 'a t -> A.Symbol.t -> string -> 'a -> 'a t
  val find : 'a t -> string -> 'a option
  val size : 'a t -> int
end
module Hash = struct
  type 'a t='a H.t
  let empty name depth=H.empty ~name ~depth
  let add env name k v=H.add env ~name (sym k) v
  let find env k=H.find env (sym k)
  let size=H.size
end
module Run(E:ENV) = struct
  let analyze (env,(x,rhs)) =
    incr checks;
    x,(match rhs with Lit v -> v | Var k -> Option.value (E.find env k) ~default:0)
  let step before id input =
    incr calls;
    let env=A.get before in
    let x,v=A.memo (A.Symbol.tag id "analysis") analyze (env,input) in
    E.add env (A.Symbol.tag id "ctx") x v
  let make k depth program =
    L.make ~name:(sym "defs") ~k
      (Array.mapi (fun i entry -> sym ("def" ^ string_of_int i),entry) program)
      ~init:(E.empty (sym "ctx") depth) step
  let verify lp program =
    let expected=Array.fold_left (fun env (x,rhs) ->
      let v=match rhs with Lit v->v | Var k->Option.value (M.find_opt k env) ~default:0 in
      M.add x v env) M.empty program in
    let final=L.run lp in
    assert (M.cardinal expected=E.size final);
    M.iter (fun x v -> assert (E.find final x=Some v)) expected
  (* Rebuild a reference map at every program point. Check every key, including
     absent ones, after edits that can redirect dependencies without changing types. *)
  let test depth =
    let names=[|"";"a";"ab";"abc";"aba";"abcde";"aé";"aè";"y";"z";"z123";"z124"|] in
    let rng=Random.State.make [|1708|] in
    let pick ()=names.(Random.State.int rng (Array.length names)) in
    List.iter (fun k ->
      A.reset ();
      let program=[|"a",Lit 1;"ab",Var "a";"abc",Lit 1;"z",Var "a";
        "abcde",Var "abc";"y",Var "missing";"aé",Var "ab";"z124",Var "aé"|] in
      let lp=make k depth program in
      let check () =
        ignore (L.run lp);
        let reference=ref M.empty in
        Array.iteri (fun i (x,rhs) ->
          let value=match rhs with Lit v->v | Var y->Option.value (M.find_opt y !reference) ~default:0 in
          reference:=M.add x value !reference;
          let env=A.get (L.value_after lp i) in
          assert (E.size env=M.cardinal !reference);
          Array.iter (fun key-> assert (E.find env key=M.find_opt key !reference)) names) program in
      let edit i item =
        program.(i)<-item; L.replace lp i item; check () in
      check ();
      edit 2 ("a",Lit 1); edit 0 ("a",Lit 2);
      edit 2 ("abc",Lit 1); edit 0 ("",Lit 2); edit 0 ("a",Lit 1);
      for _=1 to 500 do
        let rhs=if Random.State.bool rng then Lit (Random.State.int rng 3+1) else Var (pick ()) in
        edit (Random.State.int rng (Array.length program)) (pick (),rhs)
      done
    ) [0;2;4]
  let benchmark shape depth =
    let prefix=if shape="prefix" then "Editor.Statics.Shared." else "" in
    let x i=prefix^"x"^string_of_int i in
    let initial i=if i=0 then Lit 1 else if shape="chain" then Var (x (i-1))
      else if i=1 then Var (x 0) else Lit 1 in
    A.set_mode A.Performance;
    let program=Array.init n (fun i->x i,initial i) in
    let base=bytes () in
    let start=Sys.time () in
    let lp=make 0 depth program in
    ignore (L.run lp);
    let report j t =
      let elapsed=(Sys.time ()-.t)*.1000. in
      let s=A.stats () in
      Printf.printf "%s,%s,%d,%d,%d,%d,%d,%d,%d,%.6f\n%!" variant shape depth j !calls !checks s.gets s.puts (bytes ()-base) elapsed
    in
    report 0 start;
    let prev=ref 0 in
    List.iter (fun stop ->
      A.reset_stats (); calls:=0;checks:=0;
      let t=Sys.time () in
      for j= !prev+1 to stop do
        let i=if shape="chain" then 0 else 2+1877*j mod (n-2) in
        let item=match shape with
        | "chain" -> x 0,Lit 2
        | "suffix" -> x i ^ "_new",Lit 1
        | "shadow" -> x 0,Lit 2
        | _ -> prefix^"z"^string_of_int j,Lit 1 in
        program.(i)<-item; L.replace lp i item;ignore(L.run lp)
      done;
      report stop t;
      assert (!checks=(if shape="chain" then n else stop - !prev));
      prev:=stop
    ) (match shape with "spread"->[1;10;25;50;100] | "prefix"|"suffix"->[10] | "shadow"|"chain"->[1] | _->failwith "shape");
    verify lp program
end
module RH=Run(Hash)
module RR=Run(Radix)
let () =
  let chars=variant="byte" || variant="radix" in
  let depth=int_of_string Sys.argv.(3) in
  if Sys.argv.(2)="test" then (if chars then RR.test else RH.test) depth
  else (if chars then RR.benchmark else RH.benchmark) Sys.argv.(2) depth
