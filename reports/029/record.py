"""Generate dense product scenes from the history-mode OCaml benchmark."""
import json, os, shutil, subprocess, tempfile
from pathlib import Path

source = Path('../022/polish/scaled.ml').read_text()
source = source.replace('if mode="count"then Performance else Timing','History')
source = source.replace('for i=0 to 32 do','for i=0 to 6 do').replace('signals:=0;', '')
source = source.split('  let z=stats()in')[0] + '''
  Printf.eprintf "%d " (List.length (history()).events)
 done;
 Printf.printf "\\n%s\\n" (History.to_json (history()));
 Array.iter (Printf.printf "%d ") starts;
 print_newline ();
 Array.iteri(fun i (r,c,h)->if i<3 then Printf.printf "%d %d %d " r c h) edits
'''
def capture(n,side):
    run = subprocess.run(['./capture','12345','dense','3',side,'inc','check',str(n)],
                         cwd=tmp,check=True,capture_output=True,text=True)
    raw, cuts, edits = run.stdout.strip().rsplit("\n",2)
    hist=json.loads(raw)
    stops=list(map(int,run.stderr.split()))
    return hist,stops,cuts,edits

with tempfile.TemporaryDirectory() as tmp:
    modules='siphash symbol proj history engine'.split()
    for m in modules:
        shutil.copy(Path(os.environ['PORT'])/(m+'.ml'),tmp)
    Path(tmp,'main.ml').write_text(source)
    subprocess.run(['ocamlopt','-o','capture',*[m+'.ml' for m in modules],'main.ml'],cwd=tmp,check=True)
    from traces import save,write,out
    for n in (32,64,128,256):
        for side in 'AB':
            h,stops,c,e=capture(n,side)
            triples=list(map(int,e.split()))
            edits=[f'{verb} {side}[{r},{col}]' for r,col in zip(triples[::3],triples[1::3]) for verb in ('Remove','Restore')]
            save(str(n)+side,h,stops,edits,cuts=list(map(int,c.split()))+[n],blocks=triples[2::3],side=side)
            write(str(n)+side)
            out.clear()
