"""A controlled two-route variant of the same tiling."""
from pathlib import Path
s=Path("scale.ml").read_text().replace('|"goal"->','|"fork"->')
i=s.index('let block=')
s=s[:i]+'''(* Two chambers separated by a diagonal wall, connected only at the
   opposite corners. Open the perimeter to ensure two equal-length routes. *)
let ()=for u=0 to n-1 do
 let x=u mod w-start and y=u/w in
 if x<0 || x>3*k || y>6*k then base.(u)<-false
 else if x=0 || x=3*k || y=0 || y=6*k then base.(u)<-true
 else if x=min (3*k-1) ((y+1)/2) then base.(u)<-false
done
''' +s[i:]
s=s.replace('let algorithms=', '''let ()=List.iter(fun proj->assert(proj expected.(0)<>proj expected.(1))) [fst;snd]
let algorithms=''')
Path('fork.ml').write_text(s)
