"""Import wall-clock traces and render paired OCaml and Rust comparisons."""
from pathlib import Path
from statistics import median
import json, sys
root=Path(__file__).resolve().parent
seeds=range(12345,12348)
clients=['fresh','adapton','peer']

def load_logs(files):
    batches={}
    for f in files:
        for line in Path(f).read_text().splitlines():
            for group in ('matrix','quad'):
                prefix=group.upper()+' '
                if prefix+'[' not in line: continue
                n,case,s,r,c,values=json.loads(line.split(prefix,1)[1])
                batch=batches.setdefault(f'{group}-{n}-{case}',{})
                key=f'{s}/{r}/{c}'
                assert key not in batch
                batch[key]=values
    assert batches
    for name,batch in batches.items():
        check(name,batch)
        (root/(name+'.json')).write_text(json.dumps(batch,separators=(',',':'))+'\n')

def check(name,batch):
    assert set(batch)=={f'{s}/{r}/{c}' for s in seeds for r in range(3) for c in clients}
    for a in batch.values():
        assert len(a)==(33 if name.startswith('matrix') else 129)
        assert all(type(x)==int and x>0 for x in a) and sorted(a)==a

def summary(group,n,case):
    name=f'{group}-{n}-{case}'
    batch=json.loads((root/(name+'.json')).read_text())
    check(name,batch)
    curves,repairs=aggregate(batch,clients)
    label=f'Product · {n} × {n} · edit {case}' if group=='matrix' else f'Quadtree · identity · {n:,} · {case}'
    return dict(key=name,label=label,peer='Incremental' if group=='matrix' else 'Incr · identity',elapsed=True,curves=curves,repairs=repairs)

def aggregate(batch,methods):
    curves,repairs={},{}
    for c in methods:
        runs=[[batch[f'{s}/{r}/{c}'] for r in range(3)] for s in seeds]
        mids=[list(map(median,zip(*g))) for g in runs]
        curves[c]=[x/1e6 for x in map(median,zip(*mids))]
        repairs[c]=median(b-a for g in runs for run in g for a,b in zip(run,run[1:]))/1000
    return curves,repairs

def render(rows,group):
    table=[]
    matrix=group=='matrix'
    sizes=[128,256,512] if matrix else [100000,200000,300000,500000,1000000]
    for n in sizes:
        for case in (['A','B'] if matrix else ['uniform','clustered']):
            row=summary(group,n,case)
            rows.append(row)
            f,a,p=row['curves'].values()
            def lead(x):
                i=1+max((i for i,t in enumerate(x) if t>=f[i]),default=-1)
                return str(i) if i<len(f) else '—'
            table.append(f"""<tr><td><button data-case="{row['key']}">{n:,} · {case}</button></td>
<td>{f[-1]:,.2f}</td><td>{a[-1]:,.2f}</td><td>{p[-1]:,.2f}</td>
<td>{f[-1]/a[-1]:.2f}× / {lead(a)}</td><td>{f[-1]/p[-1]:.2f}× / {lead(p)}</td>
<td>{p[-1]/a[-1]:.3f}×</td><td><a href="polished/{row['key']}.json">runs</a></td></tr>""")
    html="""<div class="scroll"><table><thead><tr><th>Workload</th><th>Fresh ms</th><th>Adapton ms</th><th>Incremental ms</th><th>Adapton gain / lead</th><th>Incremental gain / lead</th><th>Incr ÷ Adapton</th><th>Data</th></tr></thead><tbody>"""+''.join(table)+'</tbody></table></div>'

    return html if matrix else html.replace('Incremental ms','Incr · identity ms').replace('Incremental gain','Identity gain').replace('Incr ÷ Adapton','Identity ÷ Adapton')

if __name__=='__main__': load_logs(sys.argv[1:])
