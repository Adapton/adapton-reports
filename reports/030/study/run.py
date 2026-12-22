"""Run with PYTHONPATH pointing to the v8 consensus tools directory."""
from pathlib import Path
import json, subprocess, sys, tempfile
from plans import cases

language, binary = sys.argv[1:3]
methods = ['adapton',dict(rust='salsa',ocaml='incremental')[language],'fresh']
paired = language == 'ocaml' and len(sys.argv) == 4
if paired:
    methods.insert(1,'optimized')
rounds = 24 if paired else 21
with tempfile.TemporaryDirectory() as d:
    for name,plan,expected in cases():
        path = Path(d)/name
        plan.write(path)
        def run(method, mode):
            executable,engine = (sys.argv[3],'adapton') if method=='optimized' else (binary,method)
            return subprocess.check_output([executable,engine,path,mode],text=True).splitlines()
        for method in methods:
            got = list(map(json.loads,run(method,'check')))
            if got != expected:
                raise ValueError((name,method,'oracle mismatch',got[:1],expected[:1]))
        print('verified',name,len(expected),flush=True)
        data = {m:[] for m in methods}
        for r in range(rounds):
            j = r%len(methods)
            for method in methods[j:]+methods[:j]:
                row = list(map(int,run(method,'time')))
                if len(row)!=len(expected) or min(row)<0:
                    raise ValueError((name,method,row))
                data[method].append(row)
        for method,rows in data.items():
            print('DATA',json.dumps([name,method,rows],separators=(',',':')),flush=True)
