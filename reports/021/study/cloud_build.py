from pathlib import Path
import sys
d=Path(sys.argv[1])
a=(d/'paged.ml').read_text().split('(* Input is already')[0]
a=a[:a.index('let sample')]+Path('cloud.ml').read_text()+a[a.index('let names='):]
a=a[:a.index('let cross ')]+'''let cross (x,y) (u,v) (i,j)=(xs.(u)-xs.(x))*(j-y)-(v-y)*(xs.(i)-xs.(x))
'''+a[a.index('let floor '):]
a=a.replace('let dx=u-x in','let dx=xs.(u)-xs.(x) in').replace('(v-y)*(i-x)','(v-y)*(xs.(i)-xs.(x))').replace('if not test then dx*','if dx=0 then 0>z else if not test then dx*')
a=a.replace('let classify','let first_drop=ref 0 and inspected=ref 0 and retained=ref 0 and tests=ref 0 and expansions=ref 0\nlet classify')
a=a.replace("Option.get(from_list(List.of_array(chunk_input items k)))","input_tree items").replace("let a=ref [] and b=ref [] in","let chunk=if fst(fst l)=0 && fst(snd l)=n-1 then get !inputs.(input_owner.(snd chunk.(0)))else chunk in let a=ref [] and b=ref [] in").replace("let p=pt i in let z=cross a b p in","if active.(i) then let p=pt i in let z=cross a b p in")
if sys.argv[2]=='count':
    a=a.replace('if above test l i 0 then','incr inspected; if above test l i 0 then').replace('Array.of_list(L.rev !a),Array.of_list(L.rev !b)','let keep=L.length !a+L.length !b in (if (fst(fst l)=0 && fst(snd r)=n-1 || fst(fst l)=n-1 && fst(snd r)=0) && fst(snd l)<>n-1 then first_drop:= !first_drop+Array.length chunk-keep); retained:= !retained+keep; Array.of_list(L.rev !a),Array.of_list(L.rev !b)').replace('let y = inspect i','incr tests;let y = inspect i').replace('let expand (left,right,t)=','let expand (left,right,t)=incr expansions;')
(d/'cloudbench.ml').write_text(a+Path('cloud_sample.ml').read_text()+Path('cloud_run.ml').read_text())
