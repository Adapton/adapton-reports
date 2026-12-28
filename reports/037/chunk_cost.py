"""Compare the K minimizing sustained crossover with the K minimizing cumulative time."""
from pathlib import Path
from itertools import accumulate
import gzip, json
from statistics import median
from crossover import NAMES, STYLE, load, validate, observed, cross, cost, model, panels, plot

LEVELS=(0,1,3,5)
PATH=Path(__file__).with_name('sweep.json.gz')


def audit():
    runs=json.loads(gzip.decompress(PATH.read_bytes()))
    groups=load(PATH)
    shapes={}
    for r in runs:
        name=r['engine']
        if name in ('NestedDS','Fresh'):continue
        k=int(name[-1])
        assert k in LEVELS and r['shape']=='two'
        lanes=r['bounds']
        assert len(lanes)==2
        for chunks in lanes:
            assert chunks[0][0]==0 and chunks[-1][1]==400
            assert all(a<b for a,b in chunks)
            assert all(x[1]==y[0] for x,y in zip(chunks,chunks[1:]))
        assert shapes.setdefault(k,lanes)==lanes
    assert set(shapes)==set(LEVELS)
    accepted,failed=validate(groups,'two')
    assert len(groups)==10
    return accepted,failed,shapes


def spans(runs,ref):
    return tuple(observed(runs,ref,t)[1] for t in (1,2))


def fmt(seq):
    return ' / '.join('none' if x is None else str(x) for x in seq)


def summarize(engines,method):
    rows=[]
    names=[method+str(k) for k in LEVELS if method+str(k) in engines]
    for name in names:
        runs=engines[name]
        totals=[sum(map(cost,runs[t])) for t in (1,2)]
        b,a=model(runs,range(1,8))
        first=[observed(runs,engines['Fresh'],t)[0] for t in (1,2)]
        rows.append([method,name[-1],f'{b:.2f}',f'{a:.2f}',fmt(first),
                     fmt(spans(runs,engines['Fresh'])),fmt([round(v,1) for v in totals]),
                     f'{b+31*a:.1f}',f'{b+100*a:.1f}'])
    return rows


def best(dict_):
    return [k for k,v in dict_.items() if v==min(dict_.values())]


def winners(engines,method):
    names=[method+str(k) for k in LEVELS if method+str(k) in engines]
    for trial in (1,2):
        metrics={}
        for name in names:
            seq=engines[name][trial]
            b=cost(seq[0])
            a=median(map(cost,seq[1:]))
            sustained=observed(engines[name], engines['Fresh'],trial)[1]
            metrics[name]=(sustained if sustained is not None else float('inf'),a,
                           sum(map(cost,seq)),b+31*a,b+100*a)
        print(method,trial,metrics)
        print('Held, slope, measured 7, modeled 31 and 100',
              [best({n:m[i] for n,m in metrics.items()}) for i in range(5)])


def render():
    engines,failed,shapes=audit()
    table=[]
    charts=[]
    for method in ('Prefix','Standing'):
        table.extend(summarize(engines,method))
        for k,(color,dash) in zip(LEVELS,[('#22599a',''),('#b4471e',''),('#007263','8 3'),('#94366a','3 3')]):
            name=method+str(k)
            NAMES[name]='K'+str(k)
            STYLE[name]=color,dash
        for key,title,idx in panels('two'):
            lines={n:model(engines[n],idx) for n in ['Fresh']+[method+str(k) for k in LEVELS] if n in engines}
            slug=f'cost-chunk{method.lower()}-{key}'
            svg=plot(slug,method+' · D9 w1 · '+title,lines)
            Path(slug+'.svg').write_text(svg+'\n')
            charts.append((slug,svg))
    return table,charts


if __name__=='__main__':
    engines,failed,shapes=audit()
    print('Rejected',failed)
    for k,lanes in shapes.items():print(k,[(len(xs),xs[0][1],max(b-a for a,b in xs)) for xs in lanes])
    for method in ('Prefix','Standing'):
        for row in summarize(engines,method):print(*row)
        winners(engines,method)
