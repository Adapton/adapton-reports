"""Import all checked rotations. Keep these time-only jobs out of the native suite."""
from pathlib import Path
from statistics import median
from itertools import product
import json
import sys

data = Path(__file__).resolve().parents[1] / 'paired/browser.json'
clients = {'bespoke': 'Adapton · Bespoke', 'general': 'Adapton · General',
           'peer': 'Incremental', 'fresh': 'Fresh'}
seeds = (17, 42, 73)
targets = {'chrome': 'Chrome · js_of_ocaml', 'native': 'Native OCaml'}


prefixes = ('first','10','25','50')


def trace(sort, demand):
    if not sort:
        return data
    return data.with_name('browser-sort.json' if demand=='100' else f'browser-prefix-{demand}.json')


def reduce_runs(rows, sort=False, demand='100', *, systems=None):
    """Reduce both targets identically, keeping rotations nested in seeds."""
    methods = {'adapton':'Adapton', 'incremental':'Incremental · physical',
               'structural':'Incremental · structural'} if sort else clients
    if systems is not None:
        methods = systems
    widths = [100] if sort else [1,8]
    inputs = range(12345,12348) if sort else seeds
    rotations = range(len(methods))
    file = 'paired/' + trace(sort, demand).name
    by_key = {}
    for row in rows:
        width, seed, rotation, backend, client, values = [100,*row] if sort else row
        assert len(values) == 129 and values == sorted(values) and values[0] > 0
        key = (width, seed, rotation, backend, client)
        assert key not in by_key
        by_key[key] = values
    assert set(by_key) == set(product(widths, inputs, rotations, targets, methods))
    plots = []
    for backend, target in targets.items():
        for width in widths:
            lines, extra, ends = {}, {}, {}
            for client, name in methods.items():
                samples, repairs, edits = [], [], []
                for seed in inputs:
                    runs = [by_key[width,seed,i,backend,client] for i in rotations]
                    samples.append(list(map(median, zip(*runs))))
                    repairs.append(median(r[-1]-r[0] for r in runs))
                    edits.extend(b-a for r in runs for a,b in zip(r,r[1:]))
                lines[name] = [median(v)/1000 for v in zip(*samples)]
                extra[name] = [median(repairs)/1000, median(edits), None]
                ends[name] = [r[-1]/1000 for r in samples]
            job = 'full sort' if sort else f'scope · {width} '+('name' if width==1 else 'names')
            if sort and demand!='100':
                job = 'sort · ' + ('first chunk' if demand=='first' else demand+'%')
            plots.append(dict(label=f'{target} · {job}', metric='ms', file=file,
                              lines=lines, ends=ends, extra=extra, backend=backend))
    return plots


def load():
    plots = reduce_runs(json.loads(data.read_text()))
    for demand in ('100', *prefixes):
        plots.extend(reduce_runs(json.loads(trace(True,demand).read_text()), True, demand))
    return plots


def collect(log, sort, demand='100'):
    lines = Path(log).read_text().splitlines()
    if demand!='100':
        assert demand in prefixes and [line.split('PREFIX ')[1] for line in lines if 'PREFIX ' in line] == [demand]
    check, sample = ('CHECKSORT ', 'SORTWEB ') if sort else ('CHECK ', 'WEB ')
    schedule = (product(map(str,range(12345,12348)),targets) if sort
                else product(['1','8'], map(str,seeds), targets))
    checks = [tuple(line.split(check,1)[1].split()[:2 if sort else 3])
              for line in lines if check in line]
    assert sorted(checks) == sorted(schedule)
    rows = [json.loads(line.split(sample,1)[1]) for line in lines if sample+'[' in line]
    for plot in reduce_runs(rows,sort,demand):
        print(plot['label'])
        for method, curve in plot['lines'].items():
            print(method, curve[-1], plot['ends'][method])
    destination = trace(sort,demand)
    destination.write_text(json.dumps(rows,separators=(',',':'))+'\n')


if __name__ == '__main__':
    if sys.argv[1]=='--prefix':
        collect(sys.argv[3],True,sys.argv[2])
    else:
        collect(sys.argv[1],False)
        collect(sys.argv[2],True)


def render(plots, offset):
    result = []
    details = []
    for i, p in enumerate(plots,offset):
        for j,(name, values) in enumerate(sorted(p['lines'].items(), key=lambda item:item[1][-1])):
            cells = f'<th rowspan="{len(p["lines"])}"><button data-tour="{i}">{p["label"]}</button></th>' if j==0 else ''
            extra = ''.join(f'<td>{v:.3f}</td>' for v in p['ends'][name])
            details.append(f'<tr>{cells}<th>{name}</th><td>{values[-1]:.3f}</td>{extra}</tr>')
    for label,start,end in [('One name',0,2),('Eight names',1,3),('First chunk',6,7),
                            ('10%',8,9),('25%',10,11),('50%',12,13),('Full sort',4,5)]:
        for k, name in enumerate(sorted(plots[start]['lines'], key=lambda n: plots[start]['lines'][n][-1])):
            def cell(idx):
                series = plots[idx]['lines']
                value = series[name][-1]
                text = f'{value:.3f}'
                if value==min(v[-1] for v in series.values()):
                    text = '<strong>'+text+'</strong>'
                return f'<td><button data-tour="{offset+idx}" aria-label="{name}, {plots[idx]["label"]}, {value:.3f} ms">{text}</button></td>'
            title = f'<th rowspan="{len(plots[start]["lines"])}">{label}</th>' if k==0 else ''
            result.append(f'<tr>{title}<th>{name}</th>{cell(start)}{cell(end)}</tr>')
    return ('<div class="scroll"><table><thead><tr><th>Workload</th><th>System</th><th>Chrome (ms)</th><th>Native (ms)</th></tr></thead><tbody>'+
            ''.join(result)+'</tbody></table></div><details><summary>Compare all seeds at edit 128</summary>'+
            '<p>Seeds in order are 17, 42 and 73 for scope and 12345, 12346 and 12347 for sorting. Select a workload to inspect its curve.</p>'+
            '<div class="scroll"><table><thead><tr><th>Build and workload</th><th>System</th><th>Median ms</th><th>Seed 1</th><th>Seed 2</th><th>Seed 3</th></tr></thead><tbody>'+
            ''.join(details)+'</tbody></table></div></details>')
