"""Verify matched controls and summarize direct counts and CPU microseconds."""
import csv,json
from statistics import median
from pathlib import Path

def read(file):
    with open(file+'.csv') as f:
        for w,seed,m,*v in csv.reader(f):
            yield (w,seed,m),list(map(int,v))

old=dict(read('tour-count'))
previous=dict(read('peek-count'))
counts=dict(read('levels-count'))
times={(k,r[0]):r for k,r in read('levels-timed')}
assert len(counts)==144 and len(times)==2304
data={}
for w in ['arc','small','jump']:
    data[w]={}
    for method in ('scan','peek'):
        results=[]
        for level in range(8):
            seeds=[]
            for seed in ['12345','12346','12347']:
                key=w,seed,method+str(level)
                c=counts[key]
                o=old[w,seed,str(level if level<7 else -1)]
                if method=='scan':
                    assert c[3:13]==o[3:13] and c[20:22]==o[13:15],key
                else:
                    assert c[14]==o[16] and c[16]==o[17] and c[19]==c[20]+c[21],key
                if level in [5,7]:
                    control={'scan':['t5','scan'],'peek':['leaf5','leaf']}[method][level==7]
                    assert c[3:]==previous[w,seed,control][3:],key
                samples=[]
                for i in range(1,17):
                    t=times[key,i]
                    assert t[3:5]==c[3:5] and min(t[1:3])>0
                    samples.append([t[1],t[2],sum(t[1:3])])
                seeds.append([*map(median,zip(*samples)),round(o[16]/o[17],2),o[18],c[4],c[16],c[17],c[5],c[7],c[8],c[9],c[10],c[19],c[20],c[21]])
            results.append([*map(median,zip(*seeds)),*[s[2] for s in seeds]])
        data[w][method]=results
        print(w,method,'best build, edits, total, seeds',*[min(range(8),key=lambda k:results[k][j]) for j in [0,1,2,16,17,18]])
        for i,r in enumerate(results):
            print(i,*r[:4],*r[9:12],*r[13:16])
Path('levels.json').write_text(json.dumps(data,separators=(',',':'))+'\n')
