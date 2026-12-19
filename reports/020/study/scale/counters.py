import sys
from pathlib import Path
d=Path(sys.argv[1])
def patch(s,old,new):
 assert s.count(old)==1,old
 return s.replace(old,new)
s=Path('unique.ml').read_text()
s=patch(s,'edit:=e;pops:=0;', 'reset_stats();edit:=e;pops:=0;')
i=s.index('  Printf.printf "%d,%d,%s,%s,')
s=s[:i]+'''  if kind='C' then (
    Printf.printf "%d,%d" seed e;
    Array.iter (Printf.printf ",%d") (Array.append (count_vector_v8()) [|(stats()).readers_scanned|]);
    Printf.printf ",%d,%d\\n" !paths !pops)
'''+s[s.index(' done;flush stdout',i):]
(d/'counted.ml').write_text(s)
s=patch(s,'let search_b t=', '''let oldargs=Hashtbl.create 512
let buckets=Array.make 5 0
let search_b t=''')
s=patch(s,'match memo tag bfs_span (j,tag,q,t,r,c,d) with','''let before=(stats()).misses in
  let v=memo tag bfs_span (j,tag,q,t,r,c,d) in
  if (stats()).misses>before then (
    let i=match Hashtbl.find_opt oldargs j with
    |None->0
    |Some(q0,t0,r0,c0,d0)->
     let a=q<>q0 || r<>r0 || c<>c0 || d<>d0 and b=t<>t0 in
     if a && b then 3 else if a then 1 else if b then 2 else 4 in
    buckets.(i)<-buckets.(i)+1);
  Hashtbl.replace oldargs j (q,t,r,c,d);
  match v with''')
s=patch(s,'reset_stats();','reset_stats();Array.fill buckets 0 5 0;time_begin "publish";')
s=patch(s,'  let ans=if kind=', '''  time_end "publish";
  let pub=Array.append (count_vector_v8()) [|(stats()).readers_scanned|] in
  time_begin "demand";
  let ans=if kind=''')
s=patch(s,'  total:=','  time_end "demand";total:=')
s=patch(s,'(Array.append (count_vector_v8()) [|(stats()).readers_scanned|]);','(Array.concat [Array.append (count_vector_v8()) [|(stats()).readers_scanned|];pub;buckets]);')
(d/'counted.ml').write_text(s)
s=patch(s,'let buckets=Array.make 5 0','''let buckets=Array.make 6 0
let contents=Hashtbl.create 512
let logical=function
 |F.Open(_,f,F.Fingers m,r)->
  let rec go m=match F.uncons m with
  |None,_->List.rev r
  |Some(_,v),tail->
   let id=if v<0 then lnot v else v in
   if not(Hashtbl.mem contents id) then Hashtbl.iter(fun xs i->Hashtbl.replace contents i xs)F.versions;
   let xs=Hashtbl.find contents id in
   (if v<0 then xs else List.rev xs) @ go tail in
  f @ go m
 |_->assert false''')
s=s.replace('buckets 0 5','buckets 0 6').replace('if a && b then 3','''if a && (r,c,d)=(r0,c0,d0) && logical q=logical q0 then buckets.(5)<-buckets.(5)+1;
     if a && b then 3''')
(d/'counted.ml').write_text(s)
