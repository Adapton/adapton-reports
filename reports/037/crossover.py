"""Build cumulative models from paired browser measurements, with an independent validation pass."""
from collections import defaultdict
from html import escape
from pathlib import Path
from statistics import median
import gzip
import json
import math

NAMES = {'Fresh':'Fresh', 'NestedDS':'Nested DefStatics*', 'Prefix':'Prefix', 'Standing':'Standing',
         'PrefixScan':'Prefix scan', 'StandingScan':'Standing scan'}
STYLE = {'Fresh':('#5a5269','6 5'), 'NestedDS':('#22599a',''), 'Prefix':('#b4471e',''),
         'Standing':('#007263','9 3'), 'PrefixScan':('#94366a','3 3'), 'StandingScan':('#645206','11 4')}
DIGITS = ['2','3','4']
UNDO, REDO = 'Control+z', 'Control+Shift+z'
SHAPES = ['near','later','one','two','shadow','end','rename99','rename199']


def load(path=None):
    data=json.loads(gzip.decompress((path or Path(__file__).with_name('crossover.json.gz')).read_bytes()))
    groups=defaultdict(dict)
    for run in data:
        key=run['shape'],run['engine']
        assert run['trial'] not in groups[key]
        samples=run['samples']
        assert samples[0]['path']==['selected','linear']
        keys = (['2','3',UNDO,REDO,'4'] if key[0]=='end' else
                ['Backspace',UNDO,REDO,'x',UNDO,REDO] if key[0].startswith('rename') else
                DIGITS+['Control+v',UNDO,REDO,UNDO])
        assert [s['keys'] for s in samples[1:]]==[[k] for k in keys]
        for s in samples:
            assert len(s['sha'])==64 and s['frame']>0
            assert [(c['method'],c['pass']) for c in s['calls']]==[(key[1].split('D',1)[0] if 'w' in key[1] else key[1].removesuffix('Scan').rstrip('0135'),p) for p in (1,2)]
            assert all(c['ms']>=0 for c in s['calls'])
        groups[key][run['trial']]=samples
    return groups


def validate(groups,shape):
    accepted={}
    rejected={}
    for engine in list(NAMES)+[k for sh,k in groups if sh==shape and k not in NAMES]:
        if (shape,engine) not in groups:
            continue
        trials=groups[shape,engine]
        assert set(trials)=={0,1,2}
        errors=[]
        for trial,seq in trials.items():
            reference=groups[shape,'Fresh'][trial]
            for i,(s,ref) in enumerate(zip(seq,reference,strict=True)):
                if i and shape.startswith('rename'):
                    assert ('scan' in s)==engine.endswith('Scan')
                assert s['sha']==ref['sha']==groups[shape,'Fresh'][1][i]['sha']
                if s['diagnostic']!=ref['diagnostic']:
                    errors.append((trial,i,'counts'))
                if trial==0 and i:
                    assert set(s['audit'])=={'1','2'}
                    if not all(all(pair) for pair in s['audit'].values()):
                        errors.append((trial,i,'answer'))
                    assert all(all(check.values()) for check in s['parse'])
        if errors:
            rejected[engine]=errors
        else:
            accepted[engine]=trials
    assert 'Fresh' in accepted
    return accepted,rejected


def cost(s):
    # Discovery runs once per edit, before either pass consumes its result.
    return sum(c['ms'] for c in s['calls'])+s.get('scan',0)


def model(trials,indices):
    runs=[trials[t] for t in (1,2)]
    b=median(cost(seq[0]) for seq in runs)
    a=median(cost(seq[i]) for seq in runs for i in indices)
    return b,a


def cross(line,base):
    # First integer with a strict, sustained lead under the two linear models.
    b,a=(round(v*10**9) for v in line)
    d,c=(round(v*10**9) for v in base)
    if a>c or (a==c and b>=d):
        return None
    if b<d:
        return 0
    x=(b-d)//(c-a)+1
    assert b+a*x < d+c*x+1e-8 and b+a*(x-1)>=d+c*(x-1)-1e-8
    return x


def panels(shape):
    if shape=='end':
        return [('end','Final expression', range(1,6))]
    if shape.startswith('rename'):
        return [('rename','Changing the nearest binder',range(1,7))]
    return [('digits','Same type',range(1,4)),('type','Type changes',range(4,8)),
            ('mixed','All seven edits',range(1,8))]


if __name__ == '__main__':
    data=load()
    for shape in SHAPES:
        if not data.get((shape,'Fresh'),{}).get(0): continue
        if any(len(v)!=3 for (sh,k),v in data.items() if sh==shape): continue
        accepted,rejected=validate(data,shape)
        print(shape,'failed checks',rejected)
        accepted.update({k:data[shape,k] for k in rejected})
        for key,title,idx in panels(shape):
            lines={k:model(v,idx) for k,v in accepted.items()}
            print(key,[(k,round(b,1),round(a,2),cross((b,a),lines['Fresh'])) for k,(b,a) in lines.items()])


def plot(slug,title,lines,horizon=10,failed=False,baseline='Fresh',zoom=False):
    """Static chart plus a compact legend showing the inputs to every line."""
    note='NestedDS' in lines
    height=394+31*len(lines)+(34 if note else 0)
    out=[f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 560 {height}" role="img" aria-labelledby="{slug}-title" data-model="{slug}">',
         f'<title id="{slug}-title">{escape(title)}. Modeled cumulative checking time in milliseconds.</title>',
         f'<rect width="560" height="{height}" fill="#fbfaf5" rx="10"/>',
         '<g font-family="system-ui,sans-serif" font-size="16" fill="#16323a" style="font-variant-numeric:tabular-nums">']
    def text(x,y,label,anchor='start',extra=''):
        out.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}" {extra}>{escape(str(label))}</text>')
    text(22,32,title,extra='font-weight="700" font-size="19"')
    text(22,58,'Cumulative ms · expanded scale' if zoom else 'Cumulative ms')
    top=max(b+a*horizon for b,a in lines.values())
    bottom=0
    if zoom:
        low=min(b for b,a in lines.values())
        margin=max((top-low)*.05,.01)
        unit=10**math.floor(math.log10(margin))
        bottom=max(0,math.floor((low-margin)/unit)*unit)
        top+=margin
    unit=10**math.floor(math.log10((top-bottom)/4))
    step=next(n*unit for n in (1,1.5,2,2.5,3,4,5,6,8,10) if n*unit*4>=top-bottom)
    y=lambda cost:284-206*(cost-bottom)/(4*step)
    x=lambda n:68+461*n/horizon
    for i in range(5):
        v=y(bottom+step*i)
        out.append(f'<path d="M68,{v}H529" stroke="#c7d5d2"/>')
        text(56,v+5,f'{bottom+i*step:g}','end')
    for i in range(0,horizon+1,max(1,horizon//8)):
        text(x(i),307,i,'middle')
    text(298,331,'Edits','middle')
    for xx,t in [(20,'Engine'),(264,'Initial B'),(389,'Median A'),(536,'Beat Fresh' if baseline=='Fresh' else 'Beat DS')]:
        text(xx,366,t,'start' if xx==20 else 'end','font-weight="650"')
    for i,(name,(b,a)) in enumerate(lines.items()):
        col,dash=STYLE[name]
        stroke=f'stroke="{col}" stroke-width="3.2" stroke-dasharray="{dash or "none"}"'
        row=393+i*31
        out.append(f'<g data-engine="{name}" data-b="{b:.10f}" data-a="{a:.10f}">')
        out.append(f'<path d="M68,{y(b):.3f}L529,{y(b+horizon*a):.3f}" {stroke}/>')
        out.append(f'<circle cx="68" cy="{y(b):.3f}" r="4" fill="{col}"/>')
        out.append(f'<path d="M20,{row-5}h29" {stroke}/>')
        label_size=13 if name=='NestedDS' or name.endswith(('Shared','Tagged','Edge','Batch','Short','Tags')) else 16
        text(58,row,NAMES[name],extra=f'font-size="{label_size}" fill="{col}" font-weight="600"')
        text(264,row,f'{b:.2f}','end')
        text(389,row,f'{a:.2f}','end')
        beat=cross((b,a),lines[baseline])
        text(536,row,'—' if name==baseline else 'never' if beat is None else str(beat),'end')
        out.append('</g>')
    if note:
        message=('* Missing warning here. Timing only.' if failed else '* Passed this trace. Misses warnings on other inputs.')
        text(20,height-12,message,extra='font-size="15" font-weight="600" fill="#913a21"')
    out.append('</g></svg>')
    return '\n'.join(out)


def render():
    data=load()
    fields,charts={},[]
    for shape in SHAPES:
        engines,excluded=validate(data,shape)
        assert len(engines)>=2 and set(excluded)<= {'NestedDS'}
        engines={name:data[shape,name] for name in NAMES if (shape,name) in data}
        series=[]
        for key,title,idx in panels(shape):
            slug=f'cost-{shape}-{key}'
            lines={k:model(v,idx) for k,v in engines.items()}
            svg=plot(slug,title,lines,failed=bool(excluded))
            Path(slug+'.svg').write_text(svg+'\n')
            charts.append((slug,svg))
            series.append(f'![{shape}, {title}. Cumulative milliseconds by edit count.]({slug}.svg)')
        fields["CROSS"+shape.upper()]='\n\n'.join(series)+'\n\n'+evidence(engines,excluded)
    return fields,charts


def observed(runs,baseline,trial):
    """Return first and sustained lead on one actual chronological sequence."""
    from itertools import accumulate
    seq=[cost(s) for s in runs[trial]]
    fresh=[cost(s) for s in baseline[trial]]
    totals=list(accumulate(seq))
    ref=list(accumulate(fresh))
    wins=[a<b for a,b in zip(totals,ref,strict=True)]
    first=next((i for i,v in enumerate(wins) if v),None)
    sustained=next((i for i in range(len(wins)) if all(wins[i:])),None)
    return first,sustained,seq[0]/fresh[0],median(fresh[1:])/median(seq[1:]),ref[-1]/totals[-1]


def evidence(engines,excluded=()):
    rows=['| Hidden engine | Initial / Fresh | First | Sustained | Repair gain | Final gain | Crossover band |',
          '| --- | ---: | ---: | ---: | ---: | ---: | --- |']
    for name,runs in engines.items():
        if name=='Fresh': continue
        metrics=[observed(runs,engines['Fresh'],t) for t in (1,2)]
        first,held,over,repair,final=zip(*metrics)
        band='Component only'
        if name in excluded: band='Missing warning'
        def pair(v): return ' / '.join('none' if x is None else str(x) for x in v)
        def gains(v): return ' / '.join(f'{x:.2f}×' for x in v)
        rows.append('| '+' | '.join([NAMES[name],gains(over),pair(first),pair(held),
                                      gains(repair),gains(final),band])+' |')
    return '\n'.join(rows)
