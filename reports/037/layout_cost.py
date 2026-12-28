"""Binary depth and branch width at one definition per loop chunk."""
from pathlib import Path
from crossover import STYLE, NAMES, load, validate, panels, plot, model, cost, observed
from chunk_cost import fmt
from statistics import median
import gzip,json

PATH=Path(__file__).with_name('layout.json.gz')
LAYOUTS=('D3w1','D6w1','D9w1','D9w3','D9w6')
COLORS=[('#94366a','4 3'),('#886018','8 3'),('#22599a',''),('#b4471e',''),('#007263','9 3')]

def audit():
    data=load(PATH)
    engines,failed=validate(data,'two')
    assert not failed,failed
    expected={'Fresh'}|{m+t for m in ('Prefix','Standing') for t in LAYOUTS}
    assert set(engines)==expected
    for row in json.loads(gzip.decompress(PATH.read_bytes())):
        if row['engine']!='Fresh':
            assert row['bounds']==[[[i,i+1] for i in range(400)]]*2
    return engines

def render(draw=True):
    engines=audit()
    rows,charts=[],[]
    for method in ('Prefix','Standing'):
        for tag,style in zip(LAYOUTS,COLORS):
            name=method+tag
            STYLE[name]=style
            NAMES[name]=tag.replace('w',' w')
            runs=engines[name]
            b,a=model(runs,range(1,8))
            held=[observed(runs,engines['Fresh'],t)[1] for t in (1,2)]
            totals=[round(sum(map(cost,runs[t])),1) for t in (1,2)]
            slopes=[round(median(map(cost,runs[t][1:])),2) for t in (1,2)]
            rows.append([method,NAMES[name],f'{b:.2f}',f'{a:.2f}',fmt(slopes),fmt(held),fmt(totals),f'{b+100*a:.1f}'])
        if draw:
            for key,title,idx in panels('two'):
                lines={n:model(engines[n],idx) for n in ['Fresh']+[method+t for t in LAYOUTS]}
                slug=f'cost-layout{method.lower()}-{key}'
                svg=plot(slug,method+' · K0 · '+title,lines)
                Path(slug+'.svg').write_text(svg+'\n')
                charts.append((slug,svg))
    return rows,charts

if __name__=='__main__':
    for row in render(False)[0]: print(*row)
