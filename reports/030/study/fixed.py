"""Paired fixed-demand experiments. Keep the repetitions and builds separate."""
from itertools import product
import json
from pathlib import Path
from statistics import median
import sys
from browser_scope import reduce_runs, targets, data

names = {'fast':'Adapton · fixed + bulk', 'adapton':'Adapton · stream',
         'fixed':'Adapton · fixed', 'structural':'Incremental · structural',
         'peer-fast':'Incremental · structural + bulk'}
seeds = range(12345,12348)
demands = ('10','25')
trials = tuple(product(demands,(1,2)))


def read(path):
    return json.loads(data.with_name(path).read_text())


def collect(path, demand, rep=None):
    lines = Path(path).read_text().splitlines()
    assert demand in demands
    def records(marker):
        return [line[len(marker)+1:] for line in lines if line.startswith(marker+' ')]
    if rep:
        assert records('PREFIX') == [demand] and int(rep) in (1,2)
        assert sorted(tuple(s.split()[:2]) for s in records('CHECKSORT')) == sorted(product(map(str,seeds),targets))
        rows = list(map(json.loads,records('SORTWEB')))
        reduce_runs(rows,True,demand,systems=names)
        counts = {}
        for entry in records('MERGED'):
            seed,env,method,a,b = entry.split()
            k = int(seed),env,method
            assert counts.setdefault(k,[int(a),int(b)]) == [int(a),int(b)]
        assert set(counts) == set(product(seeds,targets,names))
        for seed in seeds:
            for method in names:
                assert counts[seed,'chrome',method] == counts[seed,'native',method]
                if method!='adapton':
                    assert counts[seed,'chrome',method] == counts[seed,'chrome','fast']
        payload = dict(runs=rows,merged=[[s,m,*counts[s,'chrome',m]] for s,m in product(seeds,names)])
        filename = f'fixed-{demand}-{rep}.json'
    else:
        assert [s.split()[:2] for s in records('CHECKSPACE')] == [[demand,str(s)] for s in seeds]
        payload = list(map(json.loads, records('SPACE')))
        assert all(r[0]==demand for r in payload)
        memory(payload)
        filename = f'fixed-space-{demand}.json'
    data.with_name(filename).write_text(json.dumps(payload,separators=(',',':'))+'\n')


def memory(rows):
    group = {}
    for demand,seed,m,native,live,sampled in rows:
        assert len(native)==5 and 0<native[3]<=native[4]
        assert len(live)==len(sampled)==3 and all(len(x)==3 for x in live)
        assert min(sampled)>0 and (seed,m) not in group
        group[seed,m] = dict(native=native[:3]+native[4:], chrome=[*map(median,zip(*live)),median(sampled)])
    assert set(group)==set(product(seeds,names))
    return {(env,m): [x/1e6 for x in map(median,zip(*(group[s,m][env] for s in seeds)))]
            for env,m in product(targets,names)}


def load():
    plots = []
    for d,rep in trials:
        file = f'fixed-{d}-{rep}.json'
        for p in reduce_runs(read(file)['runs'],True,d,systems=names):
            p.update(label=f'{targets[p["backend"]]} · fixed {d}% · run {rep}',file='paired/'+file)
            plots.append(p)
    return plots


def render(plots,offset):
    tables = []
    for backend,title in targets.items():
        rows = []
        for d in demands:
            space = memory(read(f'fixed-space-{d}.json'))
            i = trials.index((d,1))*2 + list(targets).index(backend)
            def time(j,m):
                return plots[j]['lines'][names[m]][-1]
            for m in sorted(names,key=lambda m:time(i,m)):
                base,opening,live,allocated = space[backend,m]
                buttons = ''.join(f'<td><button data-tour="{offset+j}">{time(j,m):.2f}</button></td>' for j in (i,i+2))
                rows.append(f'<tr><td>{d}%</td><th>{names[m]}</th>{buttons}<td>{opening:.2f}</td><td>{live:.2f}</td><td>{allocated:.2f}</td></tr>')
        label = 'Est. allocated' if backend=='chrome' else 'Allocated'
        tables.append(f'<div class="scroll"><table><caption>{title} · through edit 128</caption><thead><tr><th>Demand</th><th>System</th><th>Run 1 ms</th><th>Run 2 ms</th><th>Live at opening MB</th><th>Final live MB</th><th>{label} MB</th></tr></thead><tbody>'+''.join(rows)+'</tbody></table></div>')
    return tables[0]+'<details><summary>Compare native OCaml on the same inputs</summary>'+tables[1]+'</details>'


if __name__=='__main__':
    collect(*sys.argv[1:])
