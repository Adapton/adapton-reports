"""Import complete scope jobs and reduce each cost within seeds first."""
from itertools import product
from pathlib import Path
from statistics import median
import json
import sys

clients = {'general':'General', 'bespoke':'Bespoke', 'fixed-general':'Fixed General',
           'fixed-bespoke':'Fixed Bespoke', 'values':'Fixed values', 'peer':'Incremental'}
seeds = (17, 42, 73)
builds = ('chrome','native')


def validate(rows, width, kind):
    space = kind=='space'
    keys = []
    for row in rows:
        assert row[0]==width
        if space:
            _,s,m,a,b,c = row
            keys.append((s,m))
            assert len(a)==5 and 0<a[3]<=a[4] and len(b)==len(c)==3
            assert min(c)>0 and all(len(x)==3 and min(x)>0 for x in b)
        else:
            _,s,r,env,m,v = row
            keys.append((s,m,r,env))
            assert len(v)==129 and 0<v[0] and v==sorted(v)
    expected = product(seeds,clients) if space else product(seeds,clients,range(6),builds)
    assert sorted(keys)==sorted(expected)


def filename(width,kind):
    return Path(f'scope-{width}-{kind}.json')


def collect(path, width, kind):
    width = int(width)
    assert width in (1,8) and kind in ('time','space')
    lines = Path(path).read_text().splitlines()
    checks = [x.split()[1:4] for x in lines if x.startswith('CHECK ')]
    assert sorted(checks)==sorted([str(width),str(s),e] for s,e in product(seeds,builds))
    tag = 'SPACE ' if kind=='space' else 'TRACE '
    rows = [json.loads(x[len(tag):]) for x in lines if x.startswith(tag)]
    validate(rows,width,kind)
    filename(width,kind).write_text(json.dumps(rows,separators=(',',':'))+'\n')


def columns(rows):
    return list(map(median,zip(*rows,strict=True)))


def study(width):
    time,space = {},{}
    for kind in ('time','space'):
        rows=json.loads(filename(width,kind).read_text())
        validate(rows,width,kind)
        if kind=='time':
            for _,s,r,e,m,v in rows:
                time.setdefault((s,e,m),[]).append(v)
        else:
            for _,s,m,a,b,c in rows:
                space[s,'native',m]=[a[1],a[2],a[4]]
                space[s,'chrome',m]=columns(b)[1:]+[median(c)]
    result={}
    for e,m in product(builds,clients):
        curves=[columns(time[s,e,m]) for s in seeds]
        curve=columns(curves)
        repairs=median(median(v[-1]-v[0] for v in time[s,e,m]) for s in seeds)
        live=columns([space[s,e,m] for s in seeds])
        result[e,m]=[curve[0]/1000,repairs/1000,curve[-1]/1000,*[x/1e6 for x in live]]
    return result


def tables():
    data={w:study(w) for w in (1,8)}
    outputs=[]
    for env in builds:
        rows=[]
        for width in (1,8):
            for m in sorted(clients,key=lambda m:data[width][env,m][2]):
                cells=''.join(f'<td>{v:.3f}</td>' for v in data[width][env,m])
                rows.append(f'<tr><th>{clients[m]}</th><td>{width}</td>{cells}</tr>')
        alloc='Est. allocated' if env=='chrome' else 'Allocated'
        title='Chrome · js_of_ocaml' if env=='chrome' else 'Native OCaml'
        outputs.append(f'<div class="scroll"><table><caption>{title} · through edit 128</caption><thead><tr><th>Client</th><th>Names</th><th>Opening ms</th><th>Repairs ms</th><th>Session ms</th><th>Opening live MB</th><th>Final live MB</th><th>{alloc} MB</th></tr></thead><tbody>'+''.join(rows)+'</tbody></table></div>')
    return outputs[0]+'<details><summary>Native OCaml on the same edits</summary>'+outputs[1]+'</details>'


if __name__=='__main__':
    collect(*sys.argv[1:])
