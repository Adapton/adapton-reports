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
            else:keys['structural']='Incremental · structural'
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
