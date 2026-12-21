"""Reduce full histories to named edges, demand checkpoints and edit events."""
import json, gzip, base64
from pathlib import Path
out={}
def save(key,h,stops,edits,**meta):
    events=h['events']
    assert len(stops)==len(edits)+1 and stops[-1]==len(events)
    edges={r['edgeId']:[r['edge']['source'][0],r['edge']['target'][0],r['edge']['action']['type']] for r in h['edges']}
    nodes={r['nodeId'][0]:r['node']['type']=='thunk' for r in h['nodes']}
    movies=[]; checks=[]
    for stop in stops:
        time=events[stop-1]['metaTime']
        latest={x['nodeId'][0]:x['node'] for x in h['nodes'] if x['metaTime']<=time}
        ids=[i for k,v in latest.items() if k!='Here' for i in v.get('trace',[])]
        roots=[edges[e['edgeId']][1] for e in events[:stop] if e['type']=='addEdge' and edges[e['edgeId']][0]=='Here' and edges[e['edgeId']][2]=='force']
        reached={roots[-1]}
        while True:
            more={edges[i][1] for i in ids if edges[i][0] in reached}-reached
            if not more:break
            reached.update(more)
        checks.append([i for i in ids if edges[i][0] in reached])
    for a,b in zip(stops,stops[1:]):
        movies.append([[e['type'],e.get('edgeId') or e.get('nodeId',[''])[0],e['metaTime'],e.get('outcome','')] for e in events[a:b]])
    out[key]=dict(meta,root=roots[-1],nodes=nodes,edges=edges,checks=checks,movies=movies,edits=edits)
    print(key,roots[-1],len(nodes),len(checks[0]),stops[-1])
def write(name):
    data=json.dumps(out,separators=(',',':')).encode()
    Path(name+'.txt').write_text(base64.b64encode(gzip.compress(data,mtime=0)).decode())
