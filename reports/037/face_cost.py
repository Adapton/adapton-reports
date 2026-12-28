"""Compare visible-cell repair across six policies and two timing orders."""
from pathlib import Path
from statistics import median
import gzip
import json
import sys
from crossover import SHAPES, NAMES, STYLE, panels, plot, cost, model, observed, cross

PATH = Path(__file__).with_name('face.json.gz')
METHODS = ['Fresh', 'Ordinary', 'Prefix', 'Standing']
NAMES['Ordinary'] = 'DefStatics'
STYLE['Ordinary'] = ('#22599a', '')
TITLES = dict(near='Nearby sum', later='Second use', one='Distant sum', two='Two inputs',
              shadow='Shadowing', end='Final expression', rename99='Rename at 199',
              rename199='Rename at 399')


def reduce_run(r,shared=False):
    method = r['policy'].split('-')[0]
    if method == 'Cold':
        method = 'Fresh'
    assert method in METHODS and r['level'] == 0 and r['name'] == 'chain400'
    assert r['initial']['path'] == ['selected', 'linear']
    seq = []
    for i, row in enumerate([r['initial']] + r['rows']):
        cells=row['cells']
        hidden,visible=cells[::2],cells[1::2]
        assert len(hidden)==len(visible)>0
        assert all(c['hidden']==1 and c['ds'] for c in hidden)
        assert all(c['hidden']==0 and c['ds']==(shared or method in METHODS[:2]) for c in visible)
        assert [(x['method'], x['pass']) for x in row['nested']] == [('Fresh',1),('Fresh',2)]
        refresh = [e for e in row['events'] if e['name']=='refresh']
        assert len(visible)==len(refresh)
        diag = refresh[-1]['args'][:4]
        sample = dict(calls=[dict(ms=c['ms']) for c in visible], hidden=[c['ms'] for c in hidden], counts=diag,
                      sha=row['sha'] if i else r['original'], keys=row.get('keys', []))
        if not visible[0]['ds']:
            # A cell can call bZ$ more than once, so the last call's timers
            # are not a decomposition of the complete visible cell.
            if i:
                sample['completion'] = row['identity'].get('snapshotMs')
                assert sample['completion'] is not None and 0 <= sample['completion'] <= cost(sample)+0.5
        if i:
            assert diag == row['diag']
            if method in METHODS[:2]:
                phase = row['phases'][-1]
                sample['analyzed'] = phase['analyzed']
                if method == 'Fresh':
                    assert sample['analyzed'] == 401
            else:
                sample.update(evaluated=row['evaluated'], hits=row['reuses'])
        if r['trial'] == 0:
            if shared and i==0:
                assert row['snapshot']
                sample['snapshot']=True
            sample['audit'] = row['audit']
            if i:
                sample['parse'] = row['parseChecks']
        seq.append(sample)
    return [r['shape'],method+('Shared' if shared else ''),r['trial'],seq]


def collect(folders,shared=False):
    data=[]
    for folder in map(Path, folders):
        power=[l for l in (folder/'browser.log').read_text().splitlines() if l.startswith('POWER ')]
        rows=list(map(json.loads,(folder/'rows.jsonl').read_text().splitlines()))
        assert len(power)==2*len(rows)
        for i,r in enumerate(rows):
            run=reduce_run(r,shared)
            data.append(run+[power[2*i:2*i+2]])
    return data


SHARED = ['PrefixShared','StandingShared']
for policy,label,style in [('PrefixShared','Prefix shared',('#94366a','4 3')),
                            ('StandingShared','Standing shared',('#725616','12 3'))]:
    NAMES[policy]=label
    STYLE[policy]=style

def check(data, shape):
    shared=any(k==shape and m in SHARED for k,m,*_ in data)
    methods = {m:{} for m in METHODS+(SHARED if shared else [])}
    order = {t:[] for t in (1,2,0)}
    for key,method,t,seq,power in data:
        if key != shape:
            continue
        assert t not in methods[method]
        order[t].append(method)
        methods[method][t] = seq
    expected=METHODS+(SHARED if shared else [])
    assert order == {1:expected, 2:METHODS[::-1]+(SHARED[::-1] if shared else []), 0:expected},order
    keys = (['2','3','Control+z','Control+Shift+z','4'] if shape=='end' else
            ['Backspace','Control+z','Control+Shift+z','x','Control+z','Control+Shift+z'] if shape.startswith('rename')
            else ['2','3','4','Control+v','Control+z','Control+Shift+z','Control+z'])
    base = methods['Fresh'][0]
    assert [s['keys'] for s in base]==[[]]+[[k] for k in keys]
    for method,runs in methods.items():
        for t,seq in runs.items():
            for i,(s,ref) in enumerate(zip(seq,base,strict=True)):
                assert len(s['sha'])==64 and s['sha']==ref['sha'] and s['keys']==ref['keys']
                assert cost(s)>0 and s['counts']==ref['counts'], (shape,method,t,i,s['counts'],ref['counts'])
                if t==0:
                    assert set(s['audit'])=={'1','2'}
                    for lane,a in s['audit'].items():
                        assert a['elab']['ok'] and a['root']==16 and a['hasType'], (shape,method,i,lane,a)
                        if not a['diag']['ok']:
                            assert lane=='1' and method not in METHODS[:2] and (shape=='later' or shape.startswith('rename')), (shape,method,i,lane,a)
                        assert a['n']==a['expected']==sum(s['counts'][2:] if lane=='1' else s['counts'][:2])
                    if i:
                        assert all(all(x.values()) for x in s['parse'])
    return methods


def pair(xs):
    return ' / '.join('none' if x is None else str(x) for x in xs)


def summarize(shape, methods):
    idx=range(1,len(methods['Fresh'][1]))
    lines={m:model(v,idx) for m,v in methods.items()}
    rows=[]
    for m,runs in methods.items():
        b,a=lines[m]
        totals=[sum(map(cost,runs[t])) for t in (1,2)]
        held=[observed(runs,methods['Fresh'],t)[1] for t in (1,2)]
        vs_ds=cross(lines[m],lines['Ordinary'])
        rows.append([NAMES[m],f'{b:.2f}',f'{a:.2f}',pair(held) if m!='Fresh' else '—',
                     pair(f'{x:.1f}' for x in totals),
                     '—' if m=='Ordinary' else 'never' if vs_ds is None else str(vs_ds)])
    return rows


def mismatch(runs):
    return any(not s['audit']['1']['diag']['ok'] for s in runs[0])


def fmt(v):
    return f'{v:.2f}'


def repair_record(runs, ref, indices):
    medians=[]
    wins=0
    for t in [1,2]:
        times=[cost(runs[t][i]) for i in indices]
        baseline=[cost(ref[t][i]) for i in indices]
        medians.append((median(times),median(baseline)))
        wins+=sum(a<b for a,b in zip(times,baseline))
    return medians,wins


def classes(methods_by_shape):
    cases=[]
    for label,panel in [('Digit','digits'),('Type change','type'),('Final expression','end'),('Rename','rename')]:
        for m in METHODS[2:]+SHARED:
            n=paired=both=orders=wins=skipped=0
            for shape,methods in methods_by_shape.items():
                for key,title,indices in panels(shape):
                    if key!=panel:continue
                    if mismatch(methods[m]):
                        skipped+=1
                        continue
                    ms,w=repair_record(methods[m],methods['Ordinary'],indices)
                    paired+=len(indices)*2
                    n+=1
                    wins+=w
                    orders+=sum(a<b for a,b in ms)
                    both+=int(all(a<b for a,b in ms))
            cases.append([label,NAMES[m],str(skipped),f'{both} / {n}' if n else '—',
                          f'{orders} / {2*n}' if n else '—',f'{wins} / {paired}' if n else '—'])
    return cases


def render(table):
    data=json.loads(gzip.decompress(PATH.read_bytes()))
    assert len(data)==144
    from warning_detail import check as verify_warnings
    verify_warnings(json.loads(gzip.decompress(PATH.with_name('warning-detail.json.gz').read_bytes())),data)
    fields,charts={},[]
    datasets={shape:check(data,shape) for shape in SHAPES}
    fields['FACECLASSES']=table(['Edit','Adapton','Cases flagged','Cases won twice','Medians won','Edits won'],classes(datasets))
    summary=[]
    primer=plot('cost-primer-two','Two inputs · mixed edits',
                {m:model(datasets['two'][m],range(1,8)) for m in METHODS})
    charts.append(('cost-primer-two',primer))
    for shape,methods in datasets.items():
        panels_md=[]
        flagged=[m for m,v in methods.items() if mismatch(v)]
        for key,title,idx in panels(shape):
            slug=f'cost-face{shape}-{key}'
            lines={m:model(v,idx) for m,v in methods.items()}
            svg=plot(slug,title,lines)
            for m in flagged:
                svg=svg.replace('>'+NAMES[m]+'</text>','>'+NAMES[m]+'†</text>')
            charts.append((slug,svg))
            panels_md.append(f'![Visible cell, {TITLES[shape]}, {title}.]({slug}.svg)')
        if flagged:
            panels_md.append('**† Timing only.** The [warning detail](#which-answers-agree) differs from Fresh. We exclude these lines from rankings.')
        rows=summarize(shape,methods)
        for m,row in zip(methods,rows):
            if m in flagged: row[0]+='†'
        totals={m:[sum(map(cost,v[t])) for t in (1,2)] for m,v in methods.items() if m not in flagged}
        best=[min(totals,key=lambda m: totals[m][i]) for i in range(2)]
        summary.append([TITLES[shape],*[pair(f'{v:.1f}' for v in totals[m]) if m in totals else '†' for m in methods],
                        pair(NAMES[m] for m in best)])
        panels_md.append(table(['Visible engine','Initial B','Median A','Held vs Fresh','Measured total','Model vs DefStatics'], rows))
        individual=[]
        for key,title,idx in panels(shape):
            if key=='mixed':continue
            values=[]
            for name,runs in methods.items():
                ms,w=repair_record(runs,methods['Ordinary'],idx)
                values.append(pair(fmt(a) for a,b in ms)+('†' if name in flagged else ''))
            individual.append([title]+values)
        panels_md.append(table(['Repair medians (ms)']+[NAMES[k] for k in methods],individual))
        fields['FACE'+shape.upper()]='\n\n'.join(panels_md)
    fields['FACESUM']=table(['Visible case']+[NAMES[k] for k in METHODS+SHARED]+['Lowest total'],summary)
    return fields,charts


def report(data):
    assert len(data)==144
    datasets={shape:check(data,shape) for shape in SHAPES}
    for shape,engines in datasets.items():
        print(shape,'flagged', [m for m,r in engines.items() if mismatch(r)])
        for row in summarize(shape,engines):
            print(*row)
        for panel,title,idx in panels(shape):
            if panel=='mixed':continue
            for m,runs in engines.items():
                ms,w=repair_record(runs,engines['Ordinary'],idx)
                print(panel,m,pair(fmt(a) for a,b in ms),w,'/',2*len(idx))
    for row in classes(datasets):print(*row)


if __name__=='__main__':
    if len(sys.argv)>1:
        assert len(sys.argv)==5
        data=collect(sys.argv[1:3])+collect(sys.argv[3:],shared=True)
        report(data)
        PATH.write_bytes(gzip.compress(json.dumps(data,separators=(',',':')).encode(),mtime=0))
    else:
        report(json.loads(gzip.decompress(PATH.read_bytes())))
