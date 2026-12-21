"""Run with PYTHONPATH pointing to the v8 consensus tools directory."""
from pathlib import Path
import json, subprocess, sys, tempfile
from plans import cases

language, binary = sys.argv[1:3]
methods = ['adapton',dict(rust='salsa',ocaml='incremental')[language],'fresh']
with tempfile.TemporaryDirectory() as d:
    for name,plan,expected in cases():
        path = Path(d)/name
        plan.write(path)
        def run(method, mode):
            return subprocess.check_output([binary,method,path,mode],text=True).splitlines()
        for method in methods:
            got = list(map(json.loads,run(method,'check')))
            if got != expected:
                raise ValueError((name,method,'oracle mismatch',got[:1],expected[:1]))
        print('verified',name,len(expected),flush=True)
        data = {m:[] for m in methods}
        for r in range(21):
            j = r%3
            for method in methods[j:]+methods[:j]:
                row = list(map(int,run(method,'time')))
                if len(row)!=len(expected) or min(row)<0:
                    raise ValueError((name,method,row))
                data[method].append(row)
        for method,rows in data.items():
            print('DATA',json.dumps([name,method,rows],separators=(',',':')),flush=True)
