"""Validate and reduce complete, within-job replays. Raw units are ns and bytes."""
import base64,json,zlib,sys
from pathlib import Path
from statistics import median
from collections import defaultdict
root=Path(__file__).resolve().parents[1]
def cols(a):return list(map(median,zip(*a,strict=True)))
def decode(path):return json.loads(zlib.decompress(base64.b64decode(path.read_bytes())))
def load(lang):
    return [r for f in sorted((root/'paired').glob(lang+'*.b64')) for r in decode(f)]
def aggregate(lang,data):
    rust=lang=='rs'
    tags=['sortfirst','sort10','scope1','scope8'] if rust else ['sortfirst','sort10','sort25','sort50','sort100','general1','bespoke1','general8','bespoke8','reverse','disk','gaussian','uniform','clustered','matrixA','matrixB']
    g=defaultdict(lambda:defaultdict(lambda:defaultdict(dict)))
    for t,s,i,c,h,a in data:
        assert i not in g[t][c][s] and (i==-1)==(h is not None)
        assert a[0]>0 and a==sorted(a) and len(a)==(33 if t.startswith('matrix') or t in ('disk','gaussian') else 129)
        g[t][c][s][i]=(a,h)
    assert set(g)==set(tags),set(tags)^set(g)
    labels={'scope1':'scope · 1 name','scope8':'scope · 8 names','reverse':'reversal','disk':'QuickHull · disk','gaussian':'QuickHull · Gaussian','matrixA':'matrix · A','matrixB':'matrix · B','uniform':'quadtree · uniform','clustered':'quadtree · clustered'}
    for client in ('general','bespoke'):
        for width in ('1','8'):labels[client+width]=client.title()+' · '+width+(' name' if width=='1' else ' names')
    out=[]
    for t in tags:
        sort=t.startswith('sort')
        seeds=range(12345,12352) if sort else ([17,42,73] if t.startswith(('general','bespoke')) else range(12345,12348))
        methods=['current','before','fresh']
        if sort:methods+=['incremental','salsa' if rust else 'structural']
        elif rust:methods=['bespoke','general','fresh','peer','incremental']
        else:methods+=['ordinary' if t in ('disk','gaussian') else 'peer']
        assert set(g[t])==set(methods)
        names=dict(current='Adapton',before='Adapton · before',fresh='Fresh',incremental='Incremental',salsa='Salsa',peer='Salsa' if rust else 'Incremental',ordinary='Incremental',structural='Incremental · structural',general='Adapton · General',bespoke='Adapton · Bespoke')
        if sort and not rust: names['incremental']='Incremental · physical'
        time={};alloc={};details={};ends={}
        for c in methods:
            k=names[c];r=g[t][c]
            assert set(r)==set(seeds) and all(set(a)==set(range(-1,len(methods))) for a in r.values())
            runs=[[r[s][i][0] for i in range(len(methods))] for s in seeds]
            curves=[cols(a) for a in runs]
            ends[k]=[v[-1] for v in curves]
            time[k]=[x/1e6 for x in cols(curves)]
            alloc[k]=[x/1e6 for x in cols([r[s][-1][0] for s in seeds])]
            details[k]=[median(median(v[-1]-v[0] for v in a) for a in runs)/1e6,
                        median(y-x for a in runs for v in a for x,y in zip(v,v[1:]))/1000,
                        median(r[s][-1][1] for s in seeds)/1e6]
        label=('Rust' if rust else 'OCaml')+' · '+(('sort · '+('first chunk' if t=='sortfirst' else t[4:]+'%')) if sort else labels[t])
        for metric,lines in [('ms',time),('MB',alloc)]:
            out.append(dict(label=label,file='paired/'+(lang if rust else lang+'-'+t)+'.b64',metric=metric,lines=lines,extra=details,ends=ends,lang=lang,tag=t))
    return out
def all_cases():return [c for lang in ('rs','ml') for c in aggregate(lang,load(lang))]
if __name__=='__main__':
    lang=sys.argv[1]
    if len(sys.argv)>2:
        rows=[json.loads(l) for f in sys.argv[2:] for l in Path(f).read_text().splitlines() if l]
        aggregate(lang,rows)
        for t in sorted({r[0] for r in rows}) if lang=='ml' else [None]:
            part=[r for r in rows if not t or r[0]==t]
            name=lang+'-'+t if t else lang
            (root/'paired'/(name+'.b64')).write_bytes(base64.encodebytes(zlib.compress(json.dumps(part,separators=(',',':')).encode(),9)))
    for c in aggregate(lang,load(lang))[::2]:
        a=next(iter(c['lines'].values()))
        print(c['tag'])
        for k,v in c['lines'].items():
            first=next((i for i,(x,y) in enumerate(zip(a,v)) if x<y),None)
            start=1+max((i for i,(x,y) in enumerate(zip(a,v)) if x>=y),default=-1)
            print(k,round(v[0],3),round(v[-1],3),first,start if start<len(a) else None,sum(x<y for x,y in zip(next(iter(c['ends'].values())),c['ends'][k])))
