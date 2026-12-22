"""Verify externally visible answers before admitting a timing series."""
import json
from pathlib import Path
from subprocess import check_output
import sys
from tempfile import TemporaryDirectory
from large_endpoint import endpoint

n = int(sys.argv[2]) if len(sys.argv)>2 else 24
commands, answers = endpoint(n)
print('points',n,'tasks',sum(line.startswith('task ') for line in commands),flush=True)
assert commands[-5:] == ['demand demand','cell present 0','demand demand','cell present 1','demand demand']
expected = answers[:1] + answers[1:]*60
methods = ['fresh','adapton','latest','twice']
with TemporaryDirectory() as folder:
    plan = Path(folder)/'plan'
    plan.write_text('\n'.join(commands[:-4]+commands[-4:]*60)+'\n')
    def run(method, mode):
        return check_output([sys.argv[1],method,plan,mode],text=True).splitlines()
    for method in methods+['watch']:
        got = [list(map(int,row.split())) for row in run(method,'check')]
        if method=='watch':
            delayed = [-1]+[a[-1] for a in expected[:-1]]
            assert got == [a[:-1]+[d] for a,d in zip(expected,delayed,strict=True)]
            assert all(a!=b for a,b in zip(got,expected,strict=True))
            print('excluded watch',len(got),'stale reads')
        elif got != expected:
            raise ValueError((method,'incorrect hull or reader'))
        else:
            print('verified',method,len(got),[a[-1] for a in got[:3]])
    data = {m:[] for m in methods}
    for r in range(24):
        j = r % len(methods)
        for m in methods[j:]+methods[:j]:
            row = list(map(int,run(m,'time')))
            assert len(row)==len(expected) and min(row)>=0
            data[m].append(row)
        print("completed round",r+1,flush=True)
    for m,rows in data.items():
        print('SEMANTIC',json.dumps([m,rows],separators=(',',':')))
    Path('semantic.json').write_text(json.dumps(data,separators=(',',':'))+'\n')
