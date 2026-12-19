"""Count fresh pops on exactly the decisions that consulted the old rule."""
import csv
from pathlib import Path
base=Path(__file__).resolve().parent
def replay(start,tiles,protect):
    read=False
    def ok(u):
        nonlocal read
        if tiles[u] in 'sG':
            read=True
            return not protect
        return tiles[u]!='#'
    layer=[u for u,t in enumerate(tiles) if t in 'gG' and ok(u)]
    seen=set(layer)
    pops=0
    d=1
    while layer:
        following=[]
        for u in layer:
            pops+=1
            if abs(start%14-u%14)+abs(start//14-u//14)==1:
                return d,u,pops,read
            for v in [u-14,u+1,u+14,u-1]:
                if 0<=v<224 and abs(v%14-u%14)<=1 and v not in seen and ok(v):
                    seen.add(v)
                    following.append(v)
        layer=following[::-1]
        d+=1
    return -1,-1,pops,read
with open(base/'decisions.csv','w') as out:
    w=csv.writer(out,lineterminator='\n')
    w.writerow('seed tick distance move pops read edited_distance edited_move edited_pops edited_read'.split())
    for line in (base.parent/'snapshots.txt').read_text().splitlines():
        seed,t,start,h,s=line.split()
        a=replay(int(start),s,False)
        b=replay(int(start),s,True)
        assert a[1]==int(h)
        w.writerow([seed,t,*a,*b])
