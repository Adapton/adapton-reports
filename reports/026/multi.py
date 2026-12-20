"""Run with PORT pointing to adapton-ml/src at 2c62f8f766c1a0fae20022a06c857676d2e9dc0f, OCaml 5.3."""
import os, pathlib, tempfile, shutil, subprocess, statistics, json
P=pathlib.Path
tmp=tempfile.TemporaryDirectory()
wd=P(tmp.name)
for module in 'adapton engine symbol siphash history proj level_tree list list_tree hash_trie loop random counters'.split():
    shutil.copy(P(os.environ['PORT'])/(module+'.ml'),wd)
shutil.copy('multi.ml',wd)
engine=wd/'engine.ml'
original=engine.read_text()
def build(code):
    engine.write_text(code)
    subprocess.run('ocamlopt -o bench $(ocamldep -sort *.ml)',cwd=wd,shell=True,check=True)
def run(mode,n,k,seed,client,width):
    return subprocess.run(['./bench',mode,str(n),str(k),str(seed),client,str(width)],cwd=wd,check=True,capture_output=True,text=True)
build(original+'\nlet signals=ref 0\n')
rows=[]
clients=['fresh','bespoke','general']
seeds=[17,42,73]
def cross(f,a):
    c=1+max([-1]+[i for i in range(len(a)) if a[i]>=f[i]])
    return c if c<len(a) else None
for n in [10000,50000,100000]:
    for k in [4,6,8,9,10]:
        curves={(w,c):[] for w in [1,8] for c in clients}
        for seed in seeds:
            for i in range(3):
                for w in ([1,8] if (seed+i)%2 else [8,1]):
                    for client in clients[i:]+clients[:i]:
                        curves[w,client].append(list(map(int,run('time',n,k,seed,client,w).stdout.split())))
        for w in [1,8]:
            f,*rest=[[statistics.median(col) for col in zip(*curves[w,c])] for c in clients]
            for client,a in zip(clients[1:],rest):
                rows.append(dict(client=client,n=n,k=k,w=w,f=f,a=a,cross=cross(f,a)))
        print(n,k,[r['cross'] for r in rows[-4:]],flush=True)
build(original.replace('let set_signaled','let signals=ref 0\nlet set_signaled').replace('x.signaled <- b;', 'if b then incr signals; x.signaled <- b;'))
for r in rows:
    samples=[]
    for seed in seeds:
        raw=run('counts',r['n'],r['k'],seed,r['client'],r['w']).stdout.splitlines()[1:]
        samples.extend([list(map(int,x.split())) for x in raw])
    r['worst']=[max(col) for col in list(zip(*samples))[2:]]
    r['byEdit']=[[max(col) for col in list(zip(*samples[i::2]))[2:]] for i in range(2)]
    print(r['client'],r['n'],r['k'],r['w'],r['cross'],r['worst'])
for r in rows:
    for seed in seeds:
        run('check',r['n'],r['k'],seed,r['client'],r['w'])
        if r['client']=='general':run('check',r['n'],r['k'],seed,'fresh',r['w'])
P('multi.json').write_text(json.dumps(rows,separators=(',',':')))
