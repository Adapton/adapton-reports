"""Separate local expansion from recursive demand, retaining original queue and cuts."""
from pathlib import Path
s=Path('priority.ml').read_text()
prefix=s[:s.index('let rec run')]
body=s[s.index('let rec run'):s.index('let weighted')]
body=body.replace('let rec run','let expand').replace('(-1,-1)','Stop(-1,-1)').replace('else memo (key q) run (q,past,pending)','else More(q,past,pending)').replace('Found a->a','Found a->Stop a')
print(prefix)
print("type 'a part=Stop of (int*int)|More of 'a")
print(body)
print("""let rec run ((p,_,_) as state)=
 let result=if Sys.argv.(7)="split" && client<>"fresh" then
   memo (Symbol.tag(key p)"expand") expand state else expand state in
 match result with
 | Stop a->a
 | More(q,past,pending) ->
    if mode="history" then record q past pending;
    memo (key q) run (q,past,pending)""")
print(s[s.index('let weighted'):])
