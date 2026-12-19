import csv,json
from statistics import median
out={}
for mode,folder in [('AC','levels'),('AD','levels'),('BC','blevels')]:
 for k in range(3,12):
  for p in range(3,8):
   runs=[]
   lengths=[]
   for seed in range(12345,12348):
    data=list(csv.reader(open(f'{folder}/{seed}-{k}-{p}.csv')))
    series=[]
    for alg in [mode[0]+'F',mode]:
     rows=[r for r in data if r[3]==alg]
     timed=[[float(r[6]) for r in rows if int(r[4])==rep] for rep in range(1,4)]
     assert all(len(t)==65 for t in timed)
     series.append(list(map(median,zip(*timed))))
    lengths.append(int(rows[0][7])/int(rows[0][8]))
    runs.append(series)
   out[f'{mode}-{k}-{p}']=[*[list(map(int,map(median,zip(*col)))) for col in zip(*runs)],round(median(lengths),1)]
print(json.dumps(out,separators=(',',':')))
