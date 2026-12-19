from pathlib import Path
s=Path('blevel.ml').read_text()
s=s.replace('let bfs_span','''let split=Sys.argv.(8)="split"
let reverse=Sys.argv.(9)="reverse"
let tracing=Sys.argv.(10)="trace"
let edit=ref 0
let bfs_span''').replace('if !left>0 && boundary u then','if !left>0 && (boundary u || (split && u=goal)) then').replace('match memo tag bfs_span (j,tag,q,t,r,c,d) with','''let before= !pops in
  let result=memo tag bfs_span (j,tag,q,t,r,c,d) in
  if tracing then Printf.eprintf "%d,%d,%d,%d,%d,%d,%d\\n" !edit j d r c (!pops-before) (match result with Done _ -> -1 | Next(u,_)->u);
  match result with''')
s=s.replace('checks:=rep=0;set_mode(if !checks then Performance','checks:=rep=0 || tracing;set_mode(if tracing then History else if !checks then Performance').replace('data.(a)<-false','data.(if reverse then b else a)<-false').replace('if rep=0 then 2 else edits','if tracing then edits else if rep=0 then 2 else edits').replace('  pops:=0;', '''  edit:=e;
  let side=(e+(if reverse then 1 else 0)) mod 2 in
  if tracing then time_begin(string_of_int e);
  pops:=0;''').replace('e mod 2=1','side=1').replace('e mod 2=0','side=0').replace('expected.(e mod 2)','expected.(side)').replace('  total:=','  if tracing then time_end(string_of_int e);\n  total:=')
s=s[:s.index('let ()=Printf.eprintf')]+'''let ()=if tracing then (run 0 1;print_endline(History.to_json(history()))) else
 for rep=0 to repeats do for i=0 to 1 do run rep ((i+rep)mod 2) done done
'''
Path('trace.ml').write_text(s)
s=s.replace('let split=Sys.argv.(8)="split"', '''let branch=Sys.argv.(8)="branch"
let split=Sys.argv.(8)<>"base"''').replace('let next=batch t tag','''let anchor=if branch && u=goal then
   (match take !q with Some(v,_),_->v|_->assert false) else u in
  let version=if branch && u=goal then Symbol.tag (Symbol.nat anchor) "seed" else tag in
  let next=batch t version''').replace('Next(u,(!q','Next(anchor,(!q')
# Distinguish a seed keyed by v from a continuation after v.
s=s.replace('Next(anchor,(!q','Next((if branch && u=goal then -2-anchor else anchor),(!q').replace('let tag=span_name j','let tag=if j< -1 then Symbol.tag(Symbol.nat(-2-j)) "front" else span_name j').replace('if j<0 then add goal','if j= -1 then add goal')
Path('trace.ml').write_text(s)
