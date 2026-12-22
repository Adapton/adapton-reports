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
    source=source.with_name('scope.ml')
    assert hashlib.sha256(source.read_bytes()).hexdigest()=='63f5bc6fcf046af7fc6688b68891c60fb219d25fee2b760051a366e8dc8aec56'
    src='let signals=ref 0\n'+source.read_text()
    peer=(here/'peer.ml').read_text()
    peer=peer[:peer.index('  let env =')]+(here/'single.ml').read_text()+peer[peer.index('  let rec join'):]
    src=src.replace('let ()=',peer+'\nlet ()=')
    src=src.replace('if mode="fresh" then fresh()else',
                    'if Sys.argv.(5)="peer" then peer() else if Sys.argv.(5)="fresh" then fresh()else')
    Path('ml/tools/polished/single.ml').write_text(src)
    sys.exit()
clients=['fresh','bespoke','general','peer']
for driver,n,w in itertools.product(['original','reach'],[10000,50000,100000],[1,8]):
    if driver=='reach' and (n!=100000 or w==1): continue
    def run(mode,seed,client):
        exe=Path(sys.argv[1]) if w==8 else Path(sys.argv[1]).with_name('single.exe')
        return subprocess.check_output([exe,mode,str(n),'9',str(seed),client,str(w)],
                                       env=dict(os.environ,SCOPE_EDITS=driver))
    for seed,client in itertools.product([17,42,73],clients):
        run('check',seed,client)
    for seed in [17,42,73]:
        for i in range(4):
            for client in clients[i:]+clients[:i]:
                row=list(map(int,run('time',seed,client).split()))
                assert len(row)==129 and sorted(row)==row
                print('SCOPE',json.dumps([driver,n,w,seed,i,client,row],separators=(',',':')),flush=True)
