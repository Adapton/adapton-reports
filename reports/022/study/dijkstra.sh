#!/bin/bash
set -eu
cd "$(dirname "$0")"
d=$(mktemp -d)
trap 'rm -rf "$d"' EXIT
cp "$ML"/src/{siphash,symbol,proj,history,engine}.ml "$d"
sed '/^let run n seed/,$d' ../../020/study/dijkstra/study.ml >"$d/bench.ml"
cat >>"$d/bench.ml" <<'ML'
let run seed rep trace =
 let g,edges=graph 1000 seed false in
 set_mode Timing;Gc.full_major();
 let times=Array.make 129 0. in
 let t=Sys.time() in
 let update=if trace then(let _,u,_=build g in u) else (
   ignore(Sys.opaque_identity(fresh g));fun _ _->ignore(Sys.opaque_identity(fresh g))) in
 times.(0)<-Sys.time()-.t;
 for i=0 to 63 do
   let u,v=edges.(i)in let a=g.(u)and b=g.(v)in
   g.(u)<-List.remove_assoc v a;g.(v)<-List.remove_assoc u b;update u v;
   times.(2*i+1)<-Sys.time()-.t;
   g.(u)<-a;g.(v)<-b;update u v;
   times.(2*i+2)<-Sys.time()-.t
 done;
 Printf.printf "%d,%d,%b" seed rep trace;Array.iter(Printf.printf ",%.0f")(Array.map(fun x->x*.1e6)times);print_newline()
let ()=List.iter(fun s->for r=1 to 4 do run s r (r mod 2=0);run s r (r mod 2=1)done)[12345;12346;12347]
ML
(cd "$d";ocamlopt -o bench siphash.ml symbol.ml proj.ml history.ml engine.ml bench.ml;./bench)
