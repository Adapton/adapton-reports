from pathlib import Path
from statistics import median
import csv
rows=[list(map(int,row))for row in csv.reader(Path(__file__).with_suffix('.csv').open())]
assert len(rows)==2304
for n in (10000,50000):
 for k in (8,9,10):
  for e in [1,0]:
   items=[r for r in rows if r[:2]==[n,k] and r[3]%2==e]
   assert len(items)==192
   print(n,k,'remove' if e else 'restore',*[f'{median(c):g}/{sorted(c)[182]}/{max(c)}'for c in list(zip(*items))[5:]])
heads=[list(map(int,r)) for r in csv.reader(Path(__file__).with_name('reverse-heads.csv').open())]
assert len(heads)==770
for data in [rows,heads]:
 for a,b in zip(data[::2],data[1::2]):
  assert a[:3]==b[:3] and a[3]+1==b[3] and a[4:6]==b[4:6]
  if a[5]!=1:assert a[6:]==b[6:]
for n in (10000,50000):
 blocks=[r for r in heads[::2] if r[:2]==[n,10]]
 assert len(blocks)==(6 if n==10000 else 54)
 assert [r[4]+r[5] for r in blocks]==[r[4] for r in blocks[1:]]+[n]
 for r in rows:
  if r[:2]==[n,10]:
   owner=next(b for b in blocks if b[4]<=r[4]<b[4]+b[5])
   assert r[5:]==owner[5:]
print('K10 random edits agree with the corresponding chunk heads.')
