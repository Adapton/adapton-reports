"""Build portable data scripts from both JSONL artifacts or job logs."""
from pathlib import Path
import json
import sys
from scale import cases, validate, EDITS

root = Path(__file__).resolve().parent / 'scaled'
root.mkdir(exist_ok=True)
large = '--large' in sys.argv
if large:
    from large_chain import cases
plans = {(name,n,k): (len(p.nodes),validate(p)) for name,n,k,p,_ in cases()}
assert len(plans) == (3 if large else 38)


def collect(lang, filename):
    methods = {'fresh','adapton'} | ({'salsa'} if lang=='rust' else {'incremental','optimized'})
    data = {key:{} for key in plans}
    for line in Path(filename).read_text().splitlines():
        if 'SCALE [' in line:
            line = line.split('SCALE ',1)[1]
        elif not line.startswith('["'):
            continue
        name,n,k,count,depth,m,rows = json.loads(line)
        key = name,n,k
        assert plans[key] == (count,depth) and m in methods and m not in data[key]
        assert len(rows)==12 and all(len(r)==EDITS+1 and all(type(x)==int and x>=0 for x in r) for r in rows)
        data[key][m] = rows
    assert all(set(v)==methods for v in data.values())
    for family in sorted({key[0] for key in plans}):
        label = 'typecheck-large' if large else family
        group = {f'{label}/{n}/{k}': v for (name,n,k),v in data.items() if name==family}
        payload = json.dumps(group,separators=(',',':'))
        (root/f'{label}-{lang}.js').write_text(f'Object.assign(data.{lang},{payload});\n')


if __name__ == '__main__':
    for lang, filename in zip(('rust','ocaml'),[a for a in sys.argv[1:] if a!="--large"],strict=True):
        collect(lang, filename)
