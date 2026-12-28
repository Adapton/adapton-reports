"""Audit longer editor replays and compute prefix costs without extrapolation."""
import gzip
from itertools import accumulate
import json
from pathlib import Path
from statistics import mean


def check(run, expected, count):
    method = run['method']
    assert run['original'] == 'e1a4358d2240e7f37ea4f007c4fbb66d15ceee6bf715c999a487fbc814ab0cd4'
    samples = run['samples']
    assert len(samples) == count + 1
    for i, s in enumerate(samples):
        key, edit, refresh = s['events']
        assert [x['name'] for x in s['events']] == ['key','edit','refresh']
        assert refresh['frame'] - key['t'] == s['elapsed']
        a,b = s['cells']
        assert a['hidden'] == 1 and b['hidden'] == 0
        points = [key['t'], edit['t'], a['start'], a['end'], b['start'],
                  b['end'], refresh['t'], refresh['frame']]
        assert points == sorted(points)
        nested = s['nested']
        assert [(c['method'], c['pass']) for c in nested] == [(method,1), (method,2)]
        assert sum(c['ms'] for c in nested) <= a['end'] - a['start'] + .2
        if not i:
            continue
        kind = 'preserve' if i <= 3 else 'float' if i % 2 == 0 else 'int'
        assert s['kind'] == kind and s['sha'] == expected[min(i, 5 if i%2 else 6)]['sha']
        assert s['keys'] == expected[min(i, 5 if i%2 else 6)]['keys']
        assert s['diag'] == refresh['args'][:4] == ([2,0,1,0] if kind=='float' else [1,0,0,0])
        n = 1 if kind == 'preserve' else 3
        if method == 'NestedDS':
            assert all(c['visited']==401 and c['analyzed']==n and c['warm'] for c in nested)
        else:
            assert s['evaluated'] == s['cuts'] == 2*n and s['tails'] == 2
        if run['trial'] == 0:
            assert set(s['audit']) == {'1','2'}
            for lane in s['audit'].values():
                assert lane['diag']['ok'] and lane['elab']['ok'] and lane['hasType']
                assert lane['sameType'] == (kind!='float')
        else:
            assert 'audit' not in s


def load():
    root = Path(__file__).parent
    records = json.loads(gzip.decompress((root/'extended.json.gz').read_bytes()))
    short = json.loads(gzip.decompress((root/'browser-cost.json.gz').read_bytes()))[0]['samples']
    methods = ['NestedDS','Prefix','Standing']
    order = [(t,m) for t in (1,2,0) for m in (methods[::-1] if t==2 else methods)]
    runs = {}
    for run, key in zip(records['runs'],order,strict=True):
        assert (run['trial'],run['method']) == key
        check(run,short,31)
        if run['trial']:
            runs[key] = run['samples']
    check(records['probe'],short,7)
    check(records['empty'],short,7)
    before, after = (records[k]['samples'] for k in ('probe','empty'))
    for session in (before, after):
        for edit in session[1:]:
            marks = {k:(t,v) for k,t,v in edit['marks']}
            assert marks['arm'][1] == marks['fire'][1] == 225
            assert marks['arm'][0] < marks['fire'][0] <= edit['cells'][0]['start']
    direct, clear = [{k:(t,v) for k,t,v in s[0]['marks']} for s in (before,after)]
    assert 'merge with a token' in direct['fallback'][1]
    assert direct['zipper'][0] < direct['finish'][0] and 'linear' not in direct
    assert clear['parse'][0] < clear['parsed'][0] < clear['linear'][0] and 'fallback' not in clear
    return runs, (before,after)


def lead(delta):
    start = 1 + max([i for i,x in enumerate(delta) if x<=0],default=-1)
    return str(start) if start<len(delta) else 'none'


def compare(runs):
    totals, costs, curves = [], [], {}
    for (order,method), ss in runs.items():
        label = 'DefStatics' if method=='NestedDS' else method
        base = runs[order,'NestedDS']
        frame = list(accumulate(a['elapsed']-b['elapsed'] for a,b in zip(base,ss)))
        if method!='NestedDS':
            curves[order,method]=frame
        times=[s['elapsed'] for s in ss]
        totals.append([str(order),label]+[f'{x:,.0f}' for x in
                       (times[0],sum(times[1:]),sum(times))]+[lead(frame) if method!='NestedDS' else '—'])
        phases=[]
        for s in ss[4:]:
            key, edit, refresh = s['events']
            a,b=s['cells']
            inside=sum(c['ms'] for c in s['nested'])
            phases.append([edit['t']-key['t'],a['start']-edit['t'],inside,
                           a['end']-a['start']-inside,b['end']-b['start'],
                           refresh['frame']-refresh['t'],s['elapsed']])
        costs.append([str(order),label]+[f'{mean(col):.1f}' for col in zip(*phases)])
    return totals,costs,curves


if __name__ == '__main__':
    data, probe = load()
    totals, costs, _ = compare(data)
    for row in totals+costs:
        print(*row)


def chart(curves, warm=False):
    """Show the cumulative frame advantage at each prefix on one common scale."""
    import math
    if warm:
        curves = {key: [x-v[0] for x in v] for key,v in curves.items()}
    values = [0] + [v for series in curves.values() for v in series]
    unit = 100 * max(1,math.ceil((max(values)-min(values))/600))
    bottom = unit * math.floor(min(values)/unit)
    top = unit * math.ceil(max(values)/unit)
    colors = {'Prefix':'#08746e','Standing':'#a13f16'}
    label = 'Edits only' if warm else 'Paste and edits'
    key = 'warm' if warm else 'session'
    lines = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 620 516" role="img" aria-labelledby="{key}-title">',
             f'<title id="{key}-title">{label}. Cumulative milliseconds saved against DefStatics, by run order</title>',
             '<rect width="620" height="516" rx="10" fill="#f6f9f8"/>',
             '<g font-family="sans-serif" font-size="15" fill="#16323a">',
             f'<text x="18" y="27" font-weight="bold" font-size="18">{label} · cumulative milliseconds saved</text>',
             '<text x="18" y="50">Above zero favors the trie. Below zero favors DefStatics.</text>']
    for index,(method,color) in enumerate(colors.items()):
        x=20+index*150
        dash='stroke-dasharray="6 4"' if index else ''
        lines.append(f'<path d="M{x},71h35" stroke="{color}" stroke-width="3" {dash}/>')
        lines.append(f'<text x="{x+41}" y="76" fill="{color}">{method}</text>')
    for order in (1,2):
        y0 = 120+201*(order-1)
        title = 'DefStatics first' if order==1 else 'DefStatics last'
        lines.append(f'<text x="73" y="{y0-13}" font-weight="bold">Order {order} · {title}</text>')
        for tick in range(bottom,top+1,unit):
            y=y0+143*(top-tick)/(top-bottom)
            color='#61777c' if tick==0 else '#d6e0de'
            lines.append(f'<path d="M73,{y:.1f}H595" stroke="{color}"/>')
            lines.append(f'<text text-anchor="end" x="65" y="{y+5:.1f}">{tick:,}</text>')
        for i in (0,3,7,15,23,31):
            lines.append(f'<text text-anchor="middle" x="{73+522*i/31:.1f}" y="{y0+164}">{i}</text>')
        for method,color in colors.items():
            dash='stroke-dasharray="6 4"' if method=='Standing' else ''
            pts=' '.join(f'{73+522*i/31:.1f},{y0+143*(top-v)/(top-bottom):.1f}'
                         for i,v in enumerate(curves[order,method]))
            lines.append(f'<polyline fill="none" points="{pts}" stroke="{color}" stroke-width="3" {dash}/>')
    lines.append('<text x="330" y="507" text-anchor="middle">Edits completed</text></g></svg>')
    return '\n'.join(lines)
