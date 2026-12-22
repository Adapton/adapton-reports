"""Build from the immutable Report 026 client. Run from repository root."""
from pathlib import Path
import hashlib, itertools, json, os, subprocess, sys

here=Path(__file__).resolve().parent
source=here.parents[1]/'026/multi.ml'
assert hashlib.sha256(source.read_bytes()).hexdigest()=='eb327fd0607207b4a1e9568584cb0277e90bc0f4ef9ceb6acc4912a012ea72d6'
if len(sys.argv)==1:
    # The historical counts-only branch references a counter added by multi.py.
    # Do not execute that branch in this timing/check build.
    src='let signals=ref 0\n'+source.read_text()
    src=src.replace('let ()=',(here/'driver.ml').read_text()+(here/'peer.ml').read_text()+'\nlet ()=')
    src=src.replace('| "fresh"->fresh()', '| "peer"->peer()\n | "fresh"->fresh()')
    Path('ml/tools/polished/scope.ml').write_text(src)
    sys.exit()
clients=['fresh','bespoke','general','peer']
for driver,n,w in itertools.product(['original','reach'],[10000,50000,100000],[1,8]):
    if driver=='reach' and n!=100000: continue
    def run(mode,seed,client):
        return subprocess.check_output([sys.argv[1],mode,str(n),'9',str(seed),client,str(w)],
                                       env=dict(os.environ,SCOPE_EDITS=driver))
    for seed,client in itertools.product([17,42,73],clients):
        run('check',seed,client)
    for seed in [17,42,73]:
        for i in range(4):
            for client in clients[i:]+clients[:i]:
                row=list(map(int,run('time',seed,client).split()))
                assert len(row)==129 and sorted(row)==row
                print('SCOPE',json.dumps([driver,n,w,seed,i,client,row],separators=(',',':')),flush=True)
