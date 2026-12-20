"""Run with PORT pointing to adapton-ml/src at 2c62f8f766c1a0fae20022a06c857676d2e9dc0f, OCaml 5.3."""
import os, pathlib, tempfile, shutil, subprocess, statistics, json
P=pathlib.Path
tmp=tempfile.TemporaryDirectory()
wd=P(tmp.name)
for module in 'adapton engine symbol siphash history proj level_tree list list_tree hash_trie loop random counters'.split():
    shutil.copy(P(os.environ['PORT'])/(module+'.ml'),wd)
shutil.copy('scope.ml',wd)
engine=wd/'engine.ml'
original=engine.read_text()
def build(code):
    engine.write_text(code)
    subprocess.run('ocamlopt -o bench $(ocamldep -sort *.ml)',cwd=wd,shell=True,check=True)
def run(mode,n,k,seed,client):
    return subprocess.run(['./bench',mode,str(n),str(k),str(seed),client],cwd=wd,check=True,capture_output=True,text=True)
build(original+'\nlet signals=ref 0\n')
for client in ['bespoke','general']:
    h=run('history',9,0,42,client)
    trace=json.loads(h.stdout)
    frames=[list(map(int,row.split())) for row in h.stderr.splitlines()]
    edges={r['edgeId']:[r['edge']['source'][0],r['edge']['target'][0],r['edge']['action']['type'],r['edge']['action'].get('projection')] for r in trace['edges']}
    P(client+'.json').write_text(json.dumps(dict(edges=edges,events=trace['events'],frames=frames),indent=1))
rows=[]
clients=['fresh','bespoke','general']
for n in [10000,50000,100000]:
    for k in [4,6,8,9,10]:
        curves={c:[] for c in clients}
        for seed in [17,42,73]:
            for i in range(3):
                for client in clients[i:]+clients[:i]:
                    curves[client].append(list(map(int,run(client,n,k,seed,client).stdout.split())))
        f,*rest=[[statistics.median(col) for col in zip(*runs)] for runs in curves.values()]
        for client,a in zip(clients[1:],rest):
            cross=1+max([-1]+[i for i in range(len(a)) if a[i]>=f[i]])
            rows.append(dict(client=client,n=n,k=k,f=f,a=a,cross=cross if cross<len(a) else None))
        print(n,k,flush=True)
build(original.replace('let set_signaled','let signals=ref 0\nlet set_signaled').replace('x.signaled <- b;', 'if b then incr signals; x.signaled <- b;'))
for r in rows:
    samples=[]
    for seed in [17,42,73]:
        run('check',r['n'],r['k'],seed,r['client'])
        samples.extend([list(map(int,x.split())) for x in run('counts',r['n'],r['k'],seed,r['client']).stdout.splitlines()[1:]])
    r['worst']=[max(col) for col in list(zip(*samples))[2:]]
    print(r['client'],r['n'],r['k'],round(r['a'][0]/r['f'][0],2),r['cross'],r['worst'])
P('results.json').write_text(json.dumps(rows))
