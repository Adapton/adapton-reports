"""Specialize the two-pass experiment to a balanced 16-way rotation."""
from pathlib import Path
import sys
d=Path(sys.argv[1])
for mode in ('timed','count'):
    f=d/(mode+'.ml')
    s=f.read_text()
    def change(a,b):
        global s
        assert s.count(a)==1,a
        s=s.replace(a,b)
    change('let methods=[|"scan";"leaf";"t5";"leaf5";"segment"|]', '''let methods=Array.init 16(fun i->
   (if i mod 2=0 then "scan" else "peek") ^ string_of_int(i/2))''')
    change('method_id:=alg;', '''method_id:=(if alg.[0]='p' then "leaf" else "scan");''')
    change('if alg="t5" || alg="leaf5" then 5 else -1','let k=int_of_string(String.sub alg 4 1) in if k=7 then -1 else k')
    change('rep=1 to 10 do for j=0 to 4','rep=1 to 16 do for j=0 to 15')
    change('mod 5)','mod 16)')
    change('if not counted then (\n   Printf.eprintf','if false then (\n   Printf.eprintf')
    f.write_text(s)
