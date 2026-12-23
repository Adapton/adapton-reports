"""Import complete 027 demand replays from the two implementation repositories."""
from pathlib import Path
import json, sys
from statistics import median
from results import lead

root=Path(__file__).resolve().parent
seeds=range(12345,12352)
policies={'ml':['first','10','25','50','100'],'rs':['first','10']}

def check(lang,d,batch):
    assert d in policies[lang]
    clients=['fresh','adapton','incremental']+(['salsa'] if lang=='rs' else ['structural'])
    assert set(batch)=={f'{s}/{i}/{c}' for s in seeds for i in range(len(clients)) for c in clients}
    assert all(len(a)==129 and sorted(a)==a and all(type(x)==int and x>0 for x in a) for a in batch.values())
    return clients

def collect(paths):
    rows={}
    for path in paths:
        for line in Path(path).read_text().splitlines():
            if 'DEMAND [' not in line:continue
            lang,d,s,i,c,a=json.loads(line.split('DEMAND ',1)[1])
            tag=f'{s}/{i}/{c}'
            sample=rows.setdefault((lang,d),{})
            assert tag not in sample
            sample[tag]=a
    assert rows
    for (lang,d),batch in rows.items():
        check(lang,d,batch)
        (root/f'demand-{lang}-{d}.json').write_text(json.dumps(batch,separators=(',',':'))+'\n')

def reference(lang,d):
    file,client,k,percent=('first','defer',10,0) if d=='first' else (
        ('prefix',None,9,100) if d=='100' else ('guard','filter',9,int(d)))
    data=json.loads((root.parents[1]/f'027/ports/{file}.json').read_text())
    r,=[v for v in data if (v['lang'],v.get('client'),v['k'],v['d'],v['n'])==(lang,client,k,percent,100000)]
    return r['b'][-1]/r['a'][-1],r['cross']

def summary(lang,d):
    key=f'demand-{lang}-{d}'
    batch=json.loads((root/f'{key}.json').read_text())
    clients=check(lang,d,batch)
    curves,repairs,byseed={},{},{}
    for c in clients:
        runs=[[batch[f'{s}/{i}/{c}'] for i in range(len(clients))] for s in seeds]
        mids=[list(map(median,zip(*g))) for g in runs]
        curves[c]=[x/1e6 for x in map(median,zip(*mids))]
        repairs[c]=median(b-a for g in runs for run in g for a,b in zip(run,run[1:]))/1000
        byseed[c]=[x[-1] for x in mids]
    client='OCaml' if lang=='ml' else 'Rust'
    demand='first chunk' if d=='first' else f'{d}%'
    label=f'{client} · mergeSort · {demand} · 100K'
    row=dict(key=key,label=label,peer='Incremental',curves=curves,elapsed=True,repairs=repairs)
    return row,byseed

def render(rows):
    table=[]
    for lang,ds in policies.items():
        for d in ds:
            row,_=summary(lang,d)
            rows.append(row)
            curves=row['curves']
            a,f=curves['adapton'],curves['fresh']
            old,cross=reference(lang,d)
            cells=''.join('<td>'+ (f'{curves[c][-1]:.2f}' if c in curves else '—')+'</td>' for c in ['fresh','adapton','incremental' if lang=='ml' else None,'structural','incremental' if lang=='rs' else None,'salsa'])
            table.append(f"""<tr><td><button data-case="{row['key']}">{row['label'].replace(' · mergeSort','').replace(' · 100K','')}</button></td>
{cells}<td>{old:.2f}× / {cross}</td><td>{f[-1]/a[-1]:.2f}× / {lead(a,f)}</td>
<td><a href="polished/{row['key']}.json">runs</a></td></tr>""")
    return ''.join(table)

if __name__=='__main__':
    if len(sys.argv)>1:collect(sys.argv[1:])
    for lang,ds in policies.items():
        for d in ds:
            if not (root/f'demand-{lang}-{d}.json').exists():continue
            r,b=summary(lang,d)
            print(lang,d,[(k,round(v[0],3),round(v[-1],3),round(r['repairs'][k],2),lead(v,r['curves']['fresh']))for k,v in r['curves'].items()])
            print('wins', [min(b,key=lambda c:b[c][i]) for i in range(7)])
