import csv,json,statistics as st
from pathlib import Path
def summarize():
 out={}
 for file in ['actual','scaled']:
  for line in csv.reader(open(file+'.log')):
   m,w,*a=line
   out[m+w]=dict(info=list(map(int,a)),data={})
  groups={}
  for m,w,op,k,*r in csv.reader(open(file+'.csv')):
   groups.setdefault((m+w,op+k),[]).append(list(map(int,r)))
  for (x,y),rows in groups.items():
   assert sorted(r[0] for r in rows)==list(range(7 if file=='actual' else 6))
   c=next(r for r in rows if not r[0])
   t=[r for r in rows if r[0]]
   out[x]['data'][y]=[st.median(r[1] for r in t),st.median(r[2] for r in t),st.median(r[1]+r[2] for r in t)]+c[3:]
 return out
if __name__=='__main__':
 data=summarize()
 Path('summary.json').write_text(json.dumps(data,separators=(',',':')))
 for x,a in data.items():
  d=a['data']
  print(x,*[f'{k}={v[0]}/{v[1]}/{v[2]}' for k,v in d.items() if k in ['fresh-1','field-1','joint5','split5','test5','test0','test7','test9','named5']])
