"""Untimed teaching histories. Run with the same PORT as record.py."""
import os, subprocess, tempfile, shutil, json
from pathlib import Path
from traces import save, write
here=Path.cwd()
port=Path(os.environ['PORT']).resolve()
def run(args,key,labels,**env):
    r=subprocess.run(args,cwd=d,env=dict(os.environ,**env),capture_output=True,text=True,check=True)
    stops=[];edits=[]
    for line in r.stderr.splitlines():
        if line.startswith('@'):
            _,t,k=line.split()
            stops.append(int(t))
            if len(stops)>1:edits.append(labels[len(stops)%2]+k)
    save(key,json.loads((d/'trace.json').read_text()),stops,edits)
output='let ()=let f=open_out "trace.json" in output_string f (History.to_json(history()));close_out f'
def mark(k):return 'Printf.eprintf "@ %d %d\\n" (Stdlib.List.length(history()).events) '+k
with tempfile.TemporaryDirectory() as tmp:
    d=Path(tmp)
    for m in 'adapton engine symbol siphash history proj level_tree list list_tree hash_trie loop random counters'.split():
        shutil.copy(port/(m+'.ml'),d)
    def build(body,extra=''):
        (d/'main.ml').write_text('let signals=ref 0\n'+body+'\n'+output+'\n')
        subprocess.run('ocamlopt -o capture '+extra+' $(ocamldep -sort *.ml)',cwd=d,shell=True,check=True)
    code=Path('../026/multi.ml').read_text().replace('if mode="counts" then Performance else Timing','History').replace('Array.make 129','Array.make 7').replace('ask();times','ask();'+mark('(line+1)')+';times')
    build(code)
    for client in ['general','bespoke']:
        run(['./capture','check','128','3','12345',client,'8'],client,['Remove L','Restore L'])
    body=subprocess.check_output(['python3','hull.py','time'],cwd='../022/polish',text=True)
    body=body.replace('if mode="count"then Performance else Timing','History').replace('let tree=ask()in','let tree=ask()in '+mark('(if j=0 then -1 else picks.((j-1)/2))')+';').replace('done)picks','done)(Array.sub picks 0 3)')
    shutil.copy('../021/study/scaling/orientation.c',d)
    build(body.replace('Random.State','Stdlib.Random.State').replace('walk node=match get node','walk node=match Option.get(peek node)'),'orientation.c')
    for dist in ('gaussian','disk'):
        run(['./capture','12345','256',dist,'3','isolate','check','pivot'],dist,['Remove P','Restore P'])
    os.chdir('../027/ports')
    for first in [True,False]:
        builder=Path('capbuild.py').read_text()
        script=Path('firstbuild.py' if first else 'guardbuild.py').read_text()
        script=script[script.rindex("script=Path('replay.py')"):]
        if first:
            defer=Path('defer.py').read_text()
            exec(defer[defer.index(' ml='):defer.index(' rs=')].strip())
            script=script.replace("Path('first.ml').read_text()","ml")
            exec(script[:script.rindex("subprocess.run(['bash'")])
        else:
            exec(script[:script.index('exec(builder')])
            s=s.replace('assert(!pos=n);','assert(!pos>0);').replace('cp engine.ml base',"cat >>level_tree.ml <<'RANK'\n"+Path('rank.ml').read_text()+Path('sizes.ml').read_text()+Path('limited.ml').read_text().replace('assert(rest=0);Some tree','if rest=0 then Some tree else None')+"\nRANK\ncp engine.ml base")
        a=s.index('  if trace then('); b=s.index(' done;\n if mode="time"',a)
        s=s[:a]+'  if trace then '+mark('p')+'\n'+s[b:]
        s=s.replace('\nDRIVER\n','\n'+output+'\nDRIVER\n').replace('if check then(','if check || trace then(')
        subprocess.run(['bash','-ec',s+'\ncp bench '+str(d/'sort')],check=True)
        for percent in ([0] if first else [10,25,50]):
            run(['./sort','history','anchor','12345','random','1','4','256'],'sort'+str(percent),['Replace slot ']*2,END='3',DEMAND=str(percent))
    os.chdir(here)
    write('variants')
