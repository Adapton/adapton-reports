"""Expand each of the first four sources into four requests, one per destination."""
from pathlib import Path
import subprocess
s=Path('multi.ml').read_text()
s=s.replace('let sources=Array.init agents','let sources=Array.init agents').replace('fun i->if i=0 then start','fun slot->let i=slot/goals in if i=0 then start')
s=s.replace('sources))=agents','sources))=agents/goals')
s=s.replace('type response=(int*int*int)list','type response=(int*int*int*int)list').replace('hits:=(u,p,hop)','hits:=(u,dest j,p,hop)')
s=s.replace('fun (v,_,_)->v=u','fun (v,z,_,_)->v=u && z=g').replace('[_,d,v]','[_,_,d,v]').replace('fun(u,p,v)->Printf.printf "%d,%d,%d;" u p v','fun(u,g,p,v)->Printf.printf "%d,%d,%d,%d;" u g p v')
Path('matrix.ml').write_text(s)
subprocess.run(['bash','-c',Path('multi.sh').read_text().replace('multi.ml','matrix.ml').replace('multi-$','matrix-$')],check=True)
exec(Path('multi.py').read_text().replace('./multi-','./matrix-').replace('multi.json','matrix.json').replace('[(1,1),(4,1),(16,1),(16,4)]','[(16,4)]'))
