"""Build the adjacent-move extension from the exact two-position driver."""
from pathlib import Path
s=Path('scale.ml').read_text().replace('|"remote"->','|"walk"|"remote"->')
i=s.index('let expected=')
s=s[:i]+'''let track=Array.make (edits+1) 0
let ()=
 let rng=Random.State.make [|seed;k;20|] in
 let valid u=base.(u) && u<>goal && u<>start in
 let center=3*k*w+(17*k/2) in
 let choices u=
   let opts=ref [] in
   neighbors u (fun v->if valid v && man v center<=max 3 (2*k) then opts:=v:: !opts);
   !opts in
 let best=ref (-1) in
 for u=0 to n-1 do
   if valid u && (!best<0||man u center<man !best center) && choices u<>[] then best:=u
 done;
 track.(0)<- !best;
 for step=1 to edits do
   let opts=choices track.(step-1) in
   let unvisited=List.filter(fun v->not(Array.mem v (Array.sub track 0 step)))opts in
   let ahead=List.filter(fun v->step<2||v<>track.(step-2))opts in
   let pool=if unvisited<>[] then unvisited else if ahead<>[] then ahead else opts in
   track.(step)<-List.nth pool (Random.State.int rng (List.length pool))
 done;
 let ch=open_out(Printf.sprintf "runs/%d-%d.path" seed k) in
 Array.iter(fun u->Printf.fprintf ch "%d\\n" u)track;close_out ch
let expected=Array.map reference track
'''+s[s.index('let algorithms='):]
s=s.replace('data.(a)<-false','data.(track.(0))<-false').replace('(if rep=0 then 2 else edits)','edits').replace('data.(a)<-e mod 2=1;data.(b)<-e mod 2=0;', 'let a=track.(e-1) and b=track.(e) in data.(a)<-true;data.(b)<-false;').replace('expected.(e mod 2)','expected.(e)')
Path('walk.ml').write_text(s)
