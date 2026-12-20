import csv
from pathlib import Path
from statistics import median
p=Path(__file__).parent
times=list(csv.reader((p/'coord-time.csv').open()))
work=list(csv.reader((p/'coord-count.csv').open()))
assert len(times)==72 and len(work)==3096
def summary(k,edit,variant):
 def match(row):return int(row[0])==k and row[3:5]==[edit,variant]
 runs=[]
 for seed in range(12345,12348):
  curves=[list(map(int,r[5:]))for r in times if match(r) and int(r[1])==seed]
  assert len(curves)==3 and all(len(c)==129 for c in curves)
  runs.append([median(xs)for xs in zip(*[(c[0],(c[-1]-c[0])/128,c[-1])for c in curves])])
 edits=[list(map(int,r[6:]))for r in work if match(r)and int(r[5])]
 assert len(edits)==384
 return [round(median(xs),2)for xs in zip(*runs)],[(median(c),max(c))for c in zip(*edits)]
if __name__=='__main__':
 for k in (8,9):
  for edit in ['point','strip']:
   for variant in ['absolute_coord','relative_coord']:
    print(k,edit,variant,*summary(k,edit,variant))
