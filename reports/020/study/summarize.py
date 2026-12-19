from statistics import median
for f in ['run.txt','bfs.txt']:
 print(f)
 for k in ['fresh','manual','adapton']:
  a=[float(l.split(',')[-1]) for l in open(f) if ','+k+',' in l][21:]
  sums=[median([sum(a[i:i+j]) for i in range(0,len(a),21)]) for j in range(1,22)]
  print(k,*(round(x,3) for x in [*sums[:3],sums[-1],median([v for i,v in enumerate(a) if i%21])]))
