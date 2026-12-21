"""Generate larger native history replays with the original gallery instrumentation."""
from pathlib import Path
import gzip,base64,json
src=Path('capture.py').read_text()
out=Path('larger')
out.mkdir(exist_ok=True)
for n in (48,96,192,256,512,1024):
 def save(path,data):
  data.update(size=n)
  key=out/(path.stem+'-'+str(n))
  text=base64.b64encode(gzip.compress(json.dumps(data,separators=(',',':')).encode(),mtime=0)).decode()
  print(key,len(text),flush=True)
  for i in range(0,len(text),285000):
   Path(str(key)+'.'+str(i//285000)+'.txt').write_text(text[i:i+285000])
  index[key.name]=(len(text)+284999)//285000
 index=json.loads((out/'index.json').read_text()) if (out/'index.json').exists() else {}
 code=src[:src.index('small=scope')]
 code=code.replace('for n in [24,128]:','for n in [N]:').replace('for point in [13,23,1]', 'for point in [13]' if n<256 else 'for point in [13,23,1]').replace("run('quad%d-%d'%(n,point)","run('quad-%d'%point").replace("if name=='hull':","if name=='hull':").replace('range(128)','range(N)').replace('let n=128','let n='+str(n)).replace('check" 128 2','check" '+str(n)+' 2').replace('head 1 2 128','head 1 2 '+str(23*n//24 if n<256 else n)).replace("run('sort','history", "run('sort','history").replace("root='OutTree'", "root='OutTree',length="+str(23*n//24 if n<256 else n)).replace('history 128 2','history '+str(n)+' 2')
 if n<256:code=code[:code.index("scope=read(")]
 code=code.replace("P(name+'.json').write_text(json.dumps(data,separators=(',',':')))","""if name=='hull':hull_data.update(data)
 else:save(P(name+'.json'),data)""").replace("data=json.loads(p.read_text())","data=hull_data").replace("p.write_text(json.dumps(data,separators=(',',':')))","save(p,data)")
 exec(code,dict(N=n,save=save,hull_data={}))
 (out/'index.json').write_text(json.dumps(index,indent=1))
