"""Render the one-MiB replay. A missing tail is an unmeasured size."""
from collections import defaultdict
import csv
import io
from statistics import median
import subprocess


def load(repo, rev, study):
    raw = subprocess.check_output(['git','-C',repo,'show',
        f'{rev}:docs/anderson/psac/list-{study}.csv'], text=True)
    return csv.DictReader(io.StringIO(raw))


def render(repo, rev, draw, session, steps, cumulative, cross, ratio):
    scale = (262144,1048576)
    common = (1024,4096,16384,65536)
    queries = (0,1,16,64,256,1024)
    def empty():
        return defaultdict(lambda: defaultdict(lambda: [[] for _ in range(5)]))

    data, fixed = empty(), empty()
    answers = {}
    for study in ('scale','large','fixed'):
        for row in load(repo, rev, study):
            n, q, i, trial, build = (int(row[k]) for k in ('nodes','queries','step','trial','run'))
            # All one-MiB histories share the same byte boundaries.
            key = n if study == "fixed" else 0, q, i
            assert answers.setdefault(key,row['answer']) == row['answer']
            if build == 1:
                source = fixed if study == 'fixed' else data
                run = source[n,q][row['mode']][trial]
                assert i == len(run) and int(row['ns']) > 0
                run.append(int(row['ns']))

    def sizes(q):
        return common + scale if q in (0,1024) else common

    def modes(n,q):
        labels = {'seq':'Baseline/Seq'}
        if n <= 262144:
            labels['psac'] = 'PSAC/sequence'
        labels['rounds'] = 'Adapton/contraction'
        if n <= 65536:
            labels['dd'] = 'Adapton/suffix' if q else 'Adapton/prefix'
        return labels

    for q in queries:
        for n in sizes(q):
            assert data[n,q].keys() == modes(n,q).keys(), (n,q)
            assert all(len(t)==33 for runs in data[n,q].values() for t in runs)

    def label(q):
        return 'One prefix' if not q else 'One range' if q == 1 else f'{q:,} ranges'

    for q in (0,1024):
        fixed[65536,q] = data[65536,q]
        for n in common:
            assert fixed[n,q].keys() == modes(n,q).keys()
            assert all(len(t)==33 for runs in fixed[n,q].values() for t in runs)

    def speeds(q, source, nodes):
        series = {}
        for key, name in modes(common[0],q).items():
            if key != 'seq':
                series[name] = [ratio(source[n,q]['seq'],source[n,q][key])
                                for n in nodes if key in source[n,q]]
        return label(q), nodes, series

    axis = 'List nodes · 1 MiB · second build · lines end at last measurement'
    draw('splice-speedup',[speeds(q,data,sizes(q)) for q in (0,1)],axis,'Speedup','Baseline/Seq')
    draw('ranges-speedup',[speeds(q,data,sizes(q)) for q in queries[2:]],axis,'Speedup','Baseline/Seq')
    for q, name in ((0,'splice'),(1024,'ranges')):
        panels = [session(data[n,q], f'{n:,} nodes · {1048576//n:,} B per node', modes(n,q))
                  for n in sizes(q)]
        draw(name+'-crossover',panels,'Shuffles · '+label(q)+' · 1 MiB · second build')
    panels = []
    for n in common:
        lines = {name:[median(steps(data[n,q][key])) for q in queries[1:]]
                 for key,name in modes(n,1).items()}
        panels.append((f'{n:,} nodes', queries[1:], lines))
    draw('ranges-time',panels,'Ranges per shuffle · 1 MiB · second build','Step time (µs)')

    draw('fixed-list-speedup', [speeds(q,fixed,common) for q in (0,1024)],
         'List nodes · 16 bytes per node · second build','Speedup','Baseline/Seq')
    draw('fixed-list-crossover',
         [session(fixed[n,q], f'{label(q)} · {n:,} nodes', modes(n,q))
          for q in (0,1024) for n in (4096,16384)],
         'Shuffles · 16 bytes per node · second build')

    # Compare paired differences to paired ratios for the two extreme demands.
    gaps = []
    for q in (0,1024):
        for n in sizes(q):
            runs = data[n,q]
            base = steps(runs['seq'])
            cells = []
            for key in ('psac','rounds'):
                if key not in runs:
                    cells += ['unmeasured','—']
                    continue
                times = steps(runs[key])
                saved = median(x-y for x,y in zip(base,times,strict=True))
                cells += [f'{median(times)/1000:,.3f}', f'{saved/1000:+,.3f}']
            gaps.append(f'<tr><th>{label(q)}</th><td>{n:,}</td><td>{median(base)/1000:,.3f}</td>'
                        + ''.join(f'<td>{x}</td>' for x in cells) + '</tr>')

    # Distinguish fast steps from sessions that actually recover startup.
    rows = []
    for q in queries:
        for n in sizes(q):
            case = data[n,q]
            base = cumulative(case['seq'])
            cells = []
            for key in ('psac','rounds','dd'):
                if key not in case:
                    cells.append('unmeasured')
                    continue
                point = cross(cumulative(case[key]), base)
                cells.append(f"{ratio(case['seq'],case[key]):.2f}× / {point if point is not None else 'none'}")
            rows.append(f'<tr><th>{label(q)}</th><td>{n:,}</td><td>{median(steps(case["seq"])):,.1f}</td>'
                        + ''.join(f'<td>{x}</td>' for x in cells) + '</tr>')

    work = defaultdict(list)
    for r in load(repo,rev,'work'):
        if int(r['step']):
            work[int(r['nodes']),int(r['queries']),r['mode']].append(int(r['evaluations']))
    counts = []
    for n in common:
        groups = [work[n,q,k] for q in (0,1024) for k in ('dd','rounds')]
        assert all(len(g)==32 for g in groups)
        counts.append(f'<tr><th>{n:,}</th>'+''.join(f'<td>{sum(g)/32:,.1f}</td>' for g in groups)+'</tr>')
    return '\n'.join(rows), '\n'.join(counts), '\n'.join(gaps)
