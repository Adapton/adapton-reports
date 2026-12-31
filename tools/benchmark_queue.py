"""Validate the live register and generate its release and implementation queue."""
import argparse
import json
from pathlib import Path
import re

ROOT=Path(__file__).resolve().parents[1]
DASH=ROOT/'reports/benchmarks'
GRADES={'Well polished','Polished','Constraint','Evidence','Audit','Planned','Unassessed'}
ACTIONS={'Missing':'Find or implement','Source only':'Verify and package','Candidate':'Release and verify'}
PORTS={'ocaml':'OCaml','rust':'Rust'}


def build():
    data=json.loads((DASH/'catalog.json').read_text())
    ids=set()
    queue=[]
    for row in data:
        key=row['id']
        assert re.fullmatch('[a-z0-9-]+',key) and key not in ids,key
        ids.add(key)
        for port,name in PORTS.items():
            p=row[port]
            assert p['grade'] in GRADES and p['package'] in {*ACTIONS,'Released'},key
            assert (p['url'] is None)==(p['package']=='Missing'),key
            if p['url']:
                assert re.match(r'https://github.com/[\w.-]+/[\w.-]+/(blob|tree)/[a-f0-9]{40}/',p['url']),key
            if p['package']=='Released':
                assert p['release'] and p['check'] and p['entry'],key
            if p.get('replay'):
                assert p['entry'] and all(isinstance(n,int) and n>0 for n in p['replay']),key
            if p.get('sweep'):
                assert p['entry'] and p['sweep'] in ('first','10','25','50','100','all'),key
            elif not p.get('replay'):
                queue.append(dict(id=key+'-'+port+'-replay',benchmark=row['name'],role=row['role'],port=name,
                                  action='Define replay or document exclusion',source=p['url'],entry=p['entry'],
                                  link='https://adapton.github.io/adapton-reports/benchmarks/#'+key))
            if p['package']=='Released':
                continue
            if p['package']=='Candidate':
                assert p['entry'],key
            queue.append(dict(id=key+'-'+port,benchmark=row['name'],role=row['role'],port=name,
                              action=ACTIONS[p['package']],source=p['url'],entry=p['entry'],
                              link='https://adapton.github.io/adapton-reports/benchmarks/#'+key))
    queue.sort(key=lambda t:(t['role']!='Whole benchmark',t['benchmark'],t['port']))
    lines=['# Benchmark work queue','',
           'Generated from the [live catalog](reports/benchmarks/catalog.json). Whole benchmarks come first in each section. Verify the edit and observation contract before closing a task. See the [review procedure](reports/benchmarks/README.md).','']
    for action in [*ACTIONS.values(),'Define replay or document exclusion']:
        tasks=[t for t in queue if t['action']==action]
        lines.extend([f'## {action} ({len(tasks)})',''])
        for task in tasks:
            code=' · [source]('+task['source']+')' if task['source'] else ''
            lines.append(f"- [ ] {task['port']} · [{task['benchmark']}]({task['link']}) · {task['role']}{code}")
        lines.append('')
    return {DASH/'queue.json':json.dumps(queue,ensure_ascii=False,indent=2)+'\n',ROOT/'BENCHMARK-QUEUE.md':'\n'.join(lines)}


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check',action='store_true')
    check=parser.parse_args().check
    for path,content in build().items():
        if check:
            if path.read_text()!=content:
                raise SystemExit(f'Regenerate {path.name} with python3 tools/benchmark_queue.py')
        else:
            path.write_text(content)
