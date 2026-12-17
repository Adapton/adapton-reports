"""Rebuild the independent phase view and reuse the uninstrumented crossover samples."""
import csv,json,re
from statistics import median
from pathlib import Path
from copy import deepcopy

here=Path(__file__).resolve().parent
reports=here.parents[1]/'reports'
raw=here/'raw'
root='https://github.com/Adapton/adapton-reports/blob/main/tools/ms14/'
old=(reports/'013/index.html').read_text()
previous=json.loads(old.split('const data=',1)[1].split('\n',1)[0])
keys=dict(py='Python',ts='TypeScript',ml='OCaml',swift='Swift',mo='Motoko',rs='Rust',fumola='Fumola',ex='Elixir',rkt='Racket',hs='Haskell',jl='Julia',scala='Scala',lean='Lean 4')
def read(k):
    return json.loads((raw/(k+'.json')).read_text())
def rows(k):
    with (raw/(k+'.csv')).open() as f:return list(csv.DictReader(f))
def group(k,n,c):
    records=read(k)
    values=sorted((r for r in records if r[0]==n and r[2]==c),key=lambda r:r[1])
    assert [r[1] for r in values]==list(range(11,16)),(k,n,c)
    return values
def phase(k,n,c):
    values=[r[3] for r in group(k,n,c)]
    assert all(len(v)==34 and min(v)>=0 and sum(v)>0 for v in values)
    return values
def repeats(k,n,c):
    data=rows(k+'-repeat')
    assert len(data)==320
    col='first' if c==256 else 'all' if c==n else 'tenth'
    def pair(i):
        def sample(v,f):
            rr=[r for r in data if int(r['size'])==n and int(r['pair'])==i and r['version']==v]
            assert sorted(int(r['seed']) for r in rr)==list(range(11,16))
            return median(int(r[f]) for r in rr)
        return [sample('after',f)/sample('before',f) for f in (col,'fresh')]
    ratios,control=zip(*(pair(i) for i in range(8)))
    message=f'At edit 16, After won {sum(x<1 for x in ratios)} of 8 process pairs. Median After / Before {median(ratios):.3f}×. Unchanged Fresh {median(control):.3f}×.'
    if k=='swift':
        r=[int(x['after'])/int(x['before']) for x in rows('swift-same') if int(x['size'])==n and int(x['cap'])==c]
        assert len(r)==40
        message+=f' In one executable, After won {sum(x<1 for x in r)} of 40 pairs with a median ratio of {median(r):.3f}×.'
    return message
ref={(int(r['size']),int(r['cap']),int(r['seed'])):r['after_sha256'] for r in csv.DictReader((here.parent/'ms13/raw/history.csv').open()) if r['port']=='py'}
def deep(n,c):
    a=group('py-before',n,c)
    for k in ['before','scan','guard','release','direct','detach']:
        assert [x[3] for x in group('py-'+k,n,c)]==[ref[n,c,s] for s in range(11,16)]
    return [*[round(100*median(x[4][f]/sum(x[4].values()) for x in a),2) for f in ('local','signal','repair','equality','records','other')],median(x[7] for x in a),round(100*median(x[6]/x[5] for x in a),2)]
def life(k,c):
    cases=[r for r in read('life-'+k) if r[1]==c]
    assert [r[0] for r in cases]==[11,12,13,14,15]
    return [sum(r[2] for r in cases),*[median(r[i] for r in cases) for i in [3,5,6,8,9]]]
def engine(p,k,n,c):
    if n==32768:
        p['life']=[life(v,c) for v in ['before',k]]

    label,description={
        'detach':('Break both cycles','Delete the recursive builder binding after construction and clear both graph maps after the final demand. Only the uninstrumented curve includes teardown.'),
        'direct':('Reuse thunk arguments','Store the function directly. Call it with the arguments already held in the thunk key.'),
        'scan':('Scan dirty edges','Replace generator expressions with a loop that stops at the first dirty edge.'),
        'guard':('Skip disabled logging','Check the history flag before calling recording helpers. Keep effectful link operations.'),
        'release':('Release a finished graph','Clear the node and reader maps after the last demand of this disposable graph. Only the uninstrumented curve includes teardown.')}[k]
    a,b=[rows('py-'+v) for v in ['before',k]]
    assert len(a)==len(b)==120
    def curve(sets,col):
        result=[]
        for e in p['x']:
            obs=[]
            for table in sets:
                sample=[r for r in table if int(r['size'])==n and int(r['edits'])==e]
                assert sorted(int(r['round']) for r in sample)==[1,2,3,4,5]
                obs.extend(int(r[col]) for r in sample)
            result.append(median(obs)/1e6)
        return result
    col='all_ns' if c==n else 'one_ns' if c==256 else 'tenth_ns'
    p.update(experiment=label,guide=description,phase=[phase('py',n,c),phase('py-'+k+'-phase',n,c)],
        y=dict(Fresh=curve([a,b],'sort_ns'),Before=curve([a],col),After=curve([b],col)),
        url=root+'raw/py-before.csv',after=root+'raw/py-'+k+'.csv',code=root+k+'.patch',
        evidence=root+'raw/py-'+k+'.json',repfile=root+'raw/py-'+k+'-repeat.csv',
        driver='https://github.com/Adapton/adapton-py/blob/095eafc19dac007310a82b543c1c54fb09822998/adapton/engine.py',
        probe=repeats('py-'+k,n,c),origin='New engine trial',history='Five histories match the published Python digests. Both modes passed all 85 output checks per variant.')
    return p
data={}
for k,lang in keys.items():
    current=data[lang]=[]
    for p in previous[lang]:
        if p.get('experiment'):continue
        p.pop('probe',None)
        p['origin']='Report 013 curves'
        p['experiment']='Local merge'
        p['events']=int(re.search(r'([0-9,]+) events',p['history'])[1].replace(',',''))
        p['key']=k
        if k in ('rs','fumola'):
            name=p['label'].split(' · ')[1]
            if k=='rs':
                variants=read('rust')[name]
                assert all(len(v)==21 for v in variants)
                p['phase']=[[[1000*t for i,row in enumerate(seq) for t in (row[:2] if i==0 else row[2:])] for seq in v[:16]] for v in variants]
                mem=[[r[-1] for r in v[16:]] for v in variants]
                live,alloc,realloc,shrink=[median(r[j] for r in mem[1])-median(r[j] for r in mem[0]) for j in range(4)]
                assert alloc==0 and realloc==shrink and shrink<0
                p['probe']=f'At edit 24 the candidate made {-shrink:,} fewer shrink requests and retained {live:,} more requested bytes. The allocation call count was unchanged.'
            else:
                p['phase']=[[[t*1000 for t in seq] for seq in read(f)[name]] for f in ('fumola','fumola-other')]
            assert all(len(x)==50 and min(x)>=0 for v in p['phase'] for x in v)
        else:
            n,c=p['values']['Fresh'],p['values']['After']
            a,b=phase(k,n,c),phase(k+'-other',n,c)
            p['phase']=[b,a] if k in ('ml','ts','py') else [a,b]
            if k in ('swift','mo'):
                p['probe']=repeats(k,n,c)
                p['repfile']=root+'raw/'+k+'-repeat.csv'
            if k=='py':
                p['detail']=deep(n,c)
        current.append(p)
    if k=='py':
        original=current[:]
        for change in ['scan','guard','release','direct','detach']:
            current.extend(engine(deepcopy(p),change,p['values']['Fresh'],p['values']['After']) for p in original)
assert sum(map(len,data.values()))==188
title='Where does merge sort spend its time?'
subtitle='A phase profile across thirteen languages and five Python experiments'
css=(reports/'010/index.html').read_text().split('<style>')[1].split('</style>')[0]
page=(here/'body.html').read_text().replace('TITLE',title).replace('SUBTITLE',subtitle).replace('STYLE',css)
script=(here/'plot.js').read_text().replace('DATASET',json.dumps(data,ensure_ascii=False,separators=(',',':')))
(reports/'014').mkdir(exist_ok=True)
(reports/'014/index.html').write_text(page.replace('SCRIPT',script))
path=reports/'series.json'
entries=[e for e in json.loads(path.read_text()) if e['n']!=14]
entries.append(dict(n=14,wip=True,title=title,subtitle=subtitle,date='2026-12-17',kind='Implementation study',
    blurb='Separate the first demand from later edits and repairs. Follow up on Swift, Motoko and Rust, then test changes inside the Python engine.'))
path.write_text(json.dumps(entries,indent=2,ensure_ascii=False)+'\n')
