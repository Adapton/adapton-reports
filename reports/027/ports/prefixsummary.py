"""Summarize prefixtrial.py time check after scale.py count and scalecheck.py."""
from prefixtrial import n,out,seeds,policies,Path,json
from statistics import median

def curve(series):
 return list(map(median,zip(*series)))

def cross(a,b):
 i=max((i for i in range(len(a)) if a[i]>=b[i]),default=-1)+1
 return i if i<len(a) else None

def metrics(raw,d,base):
 def samples(code):
  series=[x[str(code)] for x in raw]
  return [curve(r) for r in series],median(y-x for r in series for v in r for x,y in zip(v,v[1:]))
 inc,repair=samples(d)
 control,fresh=samples(base)
 a,b=curve(inc),curve(control)
 return dict(a=a,b=b,first=next((i for i in range(129) if a[i]<b[i]),None),
             cross=cross(a,b),seeds=list(map(cross,inc,control)),repair=repair,fresh=fresh,perEdit=fresh/repair)

if __name__=='__main__':
 rows=[]
 for k in [8,9]:
  for lang in ['rs','ml']:
   def load(stage):return [json.loads((out/f'{stage}-{k}-{lang}-{s}.json').read_text()) for s in seeds]
   raw=load('time')
   checked=load('check')
   if lang=='rs':rs=checked
   else:assert checked==rs
   counts=[json.loads((Path('scale-samples')/f'count-{n}-{k}-{lang}-{s}.json').read_text()) for s in seeds]
   for d in [0,*policies,100]:
    p=d%100 if d>100 else d
    lens=[x[str(p)] for x in checked] if p!=100 else [[n]*129]*7
    values=[x[str(d if d>100 else d+1000)][1:] for x in (counts if d>100 else checked)]
    assert all(len(v)==128 for v in values)
    cols=list(zip(*sum(values,[])))
    base=-1 if p==100 else -p if p else -100
    r=dict(n=n,k=k,lang=lang,d=p,limit=d//100-2 if d>100 else 0,
           initial=[v[0] for v in lens],lengths=[min(map(min,lens)),max(map(max,lens))],
           peaks=list(map(max,cols)),p50=list(map(median,cols)),p99=[sorted(v)[-9] for v in cols],
           control=metrics(raw,d,-1),**metrics(raw,d,base))
    rows.append(r)
    print(lang,k,d,r['control']['cross'],r['first'],r['cross'],r['seeds'],*[round(x,2) for x in [r['a'][0]/r['b'][0],r['perEdit'],r['b'][-1]/r['a'][-1]]])
 Path('prefix.json').write_text(json.dumps(rows,separators=(',',':')))
