"""Generate two Python engine experiments. Pass source checkout, empty scratch directory."""
from pathlib import Path
import sys, shutil, difflib, subprocess, csv,json,hashlib
base,dest=map(lambda p:Path(p).resolve(),sys.argv[1:])
here=Path(__file__).resolve().parent
src=(base/'adapton/engine.py').read_text()
fast=src.replace('def identity(x):','''def _dirty(trace):
    for edge in trace:
        if edge.dirty:
            return True
    return False


def identity(x):''').replace('any(e.dirty for e in n.trace)','_dirty(n.trace)').replace('any(a.dirty for a in n.trace)','_dirty(n.trace)').replace('any(\n                        a.dirty for a in target.trace\n                    )','_dirty(target.trace)')
assert fast.count('_dirty(')==5
def guard(line):
    # _link is effectful even with history disabled.
    if line.strip().startswith(('self._event(','self._node_record(','self._edge_record(')) and '_link(' not in line and line.strip().endswith(')'):
        return line[:len(line)-len(line.lstrip())]+'if self._logging:\n    '+line
    return line
direct=src.replace('lambda: fn(*args)', 'fn').replace('v = n.body()', 'v = n.body(*n.key[1])')
assert direct!=src
for name,body in [('detach',src),('direct',direct),('release',src),('before',src),('scan',fast),('guard',''.join(map(guard,src.splitlines(True))))]:
    path=dest/name
    path.mkdir(parents=True,exist_ok=True)
    shutil.copytree(base/'adapton',path/'adapton',dirs_exist_ok=True,ignore=shutil.ignore_patterns('__pycache__'))
    (path/'adapton/engine.py').write_text(body)
    if name not in ('before','release','detach'):
        patch=difflib.unified_diff(src.splitlines(True),body.splitlines(True),'a/adapton/engine.py','b/adapton/engine.py')
        (here/f'{name}.patch').write_text(''.join('\n' if l==' \n' else l for l in patch))
    shutil.copy(base/'bench/main.py',path/'main.py')
    if name in ('release','detach'):
        driver=path/'main.py'
        original=driver.read_text()
        current=original.replace('    return rows','    # Only after the last demand of a disposable benchmark graph.\n    g._nodes.clear()\n    g._readers.clear()\n    return rows',1)
        if name=='detach':
            current=current.replace('    root = build(1,0,len(xs))','    root = build(1,0,len(xs))\n    del build')
        driver.write_text(current)
        patch=difflib.unified_diff(original.splitlines(True),current.splitlines(True),'a/bench/main.py','b/bench/main.py')
        (here/f'{name}.patch').write_text(''.join('\n' if l==' \n' else l for l in patch))
    subprocess.run([sys.executable,here/'probe.py',name],cwd=path,check=True)
