"""Build each comparison from a single job. All curves start at opening."""
import json
from pathlib import Path
from collections import defaultdict
from itertools import accumulate
from statistics import median
root=Path(__file__).resolve().parents[1]
def columns(rows):return list(map(median,zip(*rows,strict=True)))
def generate():
    cases=[]
    def add(label,file,records,unit=1e6,metric='ms'):
        groups=defaultdict(lambda:defaultdict(list))
        for c,s,a in records:
            assert len(a) in (33,129) and sorted(a)==a
            groups[c][s].append(a)
        curves={}
        for c,g in groups.items():
            assert len(g) in (3,7)
            y=columns([columns(r) for r in g.values()])
            curves[c]=[x/unit for x in y]
        cases.append(dict(label=label,file=file,metric=metric,lines=curves))
    def old(label,k,keys,unit=1e6):
        file='polished/'+k+'.json'
        d=json.loads((root/file).read_text())
        d=d.get('times',d)
        add(label,file,[(keys[c],s,d[key]) for key in d for s,r,c in [key.split('/')] if c in keys],unit)
    for lang in ['rs','ml']:
        for level in (['10','first'] if lang=='rs' else ['10','first','25','50','100']):
            keys=dict(adapton='Adapton',fresh='Fresh',incremental='Incremental')
            if lang=='rs':keys['salsa']='Salsa'
            else:keys.update(incremental='Incremental · physical',structural='Incremental · structural')
            old(('Rust' if lang=='rs' else 'OCaml')+' · sort · '+('first chunk' if level=='first' else level+'%'),'demand-'+lang+'-'+level,keys)
    for lang in ['rust','original']:
        keys=dict(bespoke='Adapton · Bespoke',general='Adapton · General',fresh='Fresh',peer='Incremental')
        if lang=='rust': keys.update(peer='Salsa',incremental='Incremental')
        old(('Rust' if lang=='rust' else 'OCaml')+' · scope · 50K',lang+'-50000-8',keys,1e6 if lang=='rust' else 1000)
    old('OCaml · disk hull · readback','quickhull-50000-disk-pivot',{'isolate-read':'Adapton','fresh-read':'Fresh','ordered':'Incremental · ordered','twice':'Incremental · twice'})
    for name in ('fusion','storage'):
        file='../031/work/'+name+'.jsonl'
        rows=list(map(json.loads,(root/file).read_text().splitlines()))
        for metric in ('ms','MB'):
            if name=='fusion':
                keys=dict(adapton='Adapton',separate='Adapton · Separate',fused='Adapton · Fused',peer='Incremental')
                for side in 'AB':
                    data=[]
                    for n,b,s,c,r,a in rows:
                        if n!=512 or b!=side or (r<0)!=(metric=='MB'):continue
                        data.append((keys[c],s,a[2:] if r>=0 else list(accumulate(x[4] for x in a))))
                    add('OCaml · matrix · '+side,file,data,metric=metric)
            else:
                keys=dict(original='Adapton',bounded='Adapton · bounded',incremental='Incremental')
                data=[]
                chunks=defaultdict(list)
                for kind,c,s,r,a in rows:
                    if c not in keys:continue
                    if kind=='ns':data.append((keys[c],s,a))
                    else:chunks[c,s].append((r,a))
                if metric=='MB':
                    data=[(keys[c],s,list(accumulate(sum(x[-1][:6]) for _,part in sorted(ch) for x in part))) for (c,s),ch in chunks.items()]
                add('Rust · sort · buffers',file,data,metric=metric)
    file='../032/input.jsonl'
    rows=list(map(json.loads,(root/file).read_text().splitlines()))
    for lang in ('Rust','OCaml'):
        trial='spans' if lang=='Rust' else 'overlay'
        add(lang+' · sort · input '+trial,file,[('Adapton' if v=='base' else 'Adapton · '+trial,s,a) for l,d,s,i,v,a in rows if l==lang and d=='first' and i>=0])
    from paired import all_cases
    for d in cases:d['label']='Earlier · '+d['label']
    return cases+all_cases()
if __name__=='__main__':
    for c in generate():
        print(c['label'],c['metric'],[(n,round(a[0],3),round(a[-1],3)) for n,a in c['lines'].items()])


def endpoints(cases):
    """Use the same unrounded last observations as the interactive table."""
    from html import escape
    from collections import Counter
    groups = {True: {}, False: {}}
    totals = Counter()
    for i, case in enumerate(cases):
        recent = 'extra' in case
        metric = case['metric']
        lines = case['lines']
        end, = {len(series)-1 for series in lines.values()}
        best = min(series[-1] for series in lines.values())
        names = [n for n, series in lines.items() if series[-1] == best]
        if recent:
            assert len(names) == 1
            totals[metric, names[0].split(' · ')[0]] += 1
            assert all(v[-1] < lines['Fresh'][-1] for n, v in lines.items()
                       if n.startswith('Adapton'))
        key = (case['label'].removeprefix('Earlier · '), end)
        row = groups[recent].setdefault(key, {})
        assert metric not in row
        row[metric] = f'<button data-tour="{i}">{escape(" / ".join(names))} · {best:.3f}</button>'
    assert totals == {('ms','Adapton'):8, ('ms','Incremental'):12,
                      ('MB','Adapton'):8, ('MB','Incremental'):9, ('MB','Salsa'):3}
    out = []
    for recent, rows in groups.items():
        title = 'Current workloads' if recent else 'Earlier experiments'
        out.append(f'<details><summary>{title} · winners at the last edit</summary>')
        out.append('<p>Select a winner to inspect its plot at the last edit. A blank cell means this comparison has no plot for that measure.</p>')
        out.append('<div class="scroll"><table><thead><tr><th>Workload</th><th>Last edit</th><th>Lowest total (ms)</th><th>Least allocated (MB)</th></tr></thead><tbody>')
        for (label, end), cells in rows.items():
            out.append(f'<tr><th>{escape(label)}</th><td>{end}</td><td>{cells.get("ms","")}</td><td>{cells.get("MB","")}</td></tr>')
        out.append('</tbody></table></div></details>')
    return '\n'.join(out)


def margins(cases):
    """Keep the Adapton client fixed across measures. Compare within a job."""
    from html import escape
    current = [c for c in cases if 'extra' in c]
    rows = []
    for time, alloc in zip(current[::2], current[1::2], strict=True):
        assert time['label'] == alloc['label']
        assert (time['metric'], alloc['metric']) == ('ms', 'MB')
        client = 'Adapton' if 'Adapton' in time['lines'] else 'Adapton · Bespoke'
        peers = [n for n in time['lines'] if n != 'Fresh' and not n.startswith('Adapton')]
        def values(n):
            return time['lines'][n][-1], alloc['extra'][n][2], alloc['lines'][n][-1]
        best = [min(column) for column in zip(*(values(n) for n in peers))]
        ratios = [a/b for a,b in zip(values(client), best)]
        rows.append((time['label'], ratios))
    sorting = [r for label, r in rows if label.startswith("OCaml · sort ·")]
    assert len(sorting) == 5
    assert [round(max(v), 2) for v in zip(*sorting)] == [1.25, 1.30, 1.11]
    assert round(max(1/r[0] for r in sorting), 2) == 3.83
    assert len(rows) == 20
    for language, expected in [("OCaml", (16, 15, 11)), ("Rust", (4, 3, 4))]:
        times = [r[0] for label, r in rows if label.startswith(language)]
        assert (len(times), sum(x <= 1.5 for x in times),
                sum(1/x <= 1.5 for x in times)) == expected
    assert [sum(r[j] <= 1.5 for _, r in rows) for j in range(3)] == [18, 18, 16]
    assert sum(max(r[:2]) <= 1.25 for _, r in rows) == 11
    assert sum(max(r[:2]) <= 1.5 for _, r in rows) == 17
    assert sum(max(r) <= 1.5 for _, r in rows) == 15
    assert [round(median(r[j] for _, r in rows), 3) for j in range(3)] == [1.044,1.047,1.093]
    out = ['<details><summary>Adapton divided by the best incremental peer at the last edit</summary>',
           '<p>Lower is better. A ratio of 0.80 means Adapton used 20% less. A ratio of 1.50 means it used 50% more. Each column uses the lowest peer value for that measure. Counts use unrounded ratios.</p>',
           '<div class="scroll"><table><thead><tr><th>Workload</th><th>Cumulative time</th><th>Final live memory</th><th>Cumulative allocation</th></tr></thead><tbody>']
    for label, ratios in rows:
        out.append('<tr><th>'+escape(label)+'</th>'+''.join(f'<td>{r:.3f}×</td>' for r in ratios)+'</tr>')
    return '\n'.join(out+['</tbody></table></div></details>'])


def coverage(cases):
    """Compare each current system with the field minimum on each measure."""
    current = [c for c in cases if 'extra' in c]
    counts = defaultdict(list)
    for t, b in zip(current[::2], current[1::2], strict=True):
        language = t['label'].split(' · ')[0]
        systems = defaultdict(list)
        for name, curve in t['lines'].items():
            if name in ('Adapton · General', 'Adapton · before', 'Fresh'):
                continue
            systems[name.split(' · ')[0]].append(
                (curve[-1], b['extra'][name][2], b['lines'][name][-1]))
        costs = {n: list(map(min, zip(*runs))) for n, runs in systems.items()}
        best = list(map(min, zip(*costs.values())))
        for name, values in costs.items():
            counts[language, name].append([x/y for x,y in zip(values,best)])
    out = ['<div class="scroll"><table><thead><tr><th>Language</th><th>System</th><th>Time</th><th>Time + live memory</th><th>Time + live memory + allocation</th></tr></thead><tbody>']
    for lang in ['OCaml', 'Rust']:
        for (language, name), rows in counts.items():
            if lang != language:
                continue
            cells = [sum(max(r[:k]) <= 1.5 for r in rows) for k in (1,2,3)]
            out.append(f'<tr><th>{lang}</th><th>{name}</th>'+
                       ''.join(f'<td>{n} of {len(rows)}</td>' for n in cells)+'</tr>')
    assert max(r[0] for r in counts['Rust', 'Incremental']) <= 1.1
    return '\n'.join(out+['</tbody></table></div>'])
