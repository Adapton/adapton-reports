from sweep import curve,cross,ThreadPoolExecutor,subprocess,Path,json
def job(seed):
 data=[[]for _ in clients]
 for rep in range(5):
  for j in range(len(clients)):
   i=(j+rep+seed)%len(clients)
   client,k=clients[i]
   mode='time' if rep<3 else ('count' if rep==3 else 'check')
   cmd=['./product-'+('count' if mode=='count'else 'time'),str(seed),dist,str(k),side,client,mode]
   a=[list(map(int,l.split()))for l in subprocess.check_output(cmd,text=True).splitlines()]
   assert len(a)==33
   data[i].append(a)
 return data
rows=[]
for dist in ['dense','sparse']:
 for side in ['A','B']:
  clients=[('fresh',4)]+[('inc',k)for k in ([2,3,4,5]if dist=='dense'else [3,4,5,6])]
  with ThreadPoolExecutor(3)as pool:data=list(pool.map(job,[12345,12346,12347]))
  for i,(c,k)in enumerate(clients):
   samples=[x[i]for x in data]
   curves=[curve([[l[0]for l in rep]for rep in s[:3]])for s in samples]
   a=curve(curves)
   counts=[[l[1:]for l in s[3]]for s in samples]
   if i==0:b=a;bs=curves
   peaks=list(map(max,zip(*(v for s in counts for v in s[1:]))))
   print(dist,side,c,k,round(a[0]/b[0],2),cross(a,b),round(b[-1]/a[-1],2),peaks,flush=True)
   rows.append(dict(dist=dist,side=side,client=c,k=k,us=a,counts=counts,peaks=peaks,startup=a[0]/b[0],cross=cross(a,b),seeds=[cross(x,y)for x,y in zip(curves,bs)],speed=b[-1]/a[-1]))
  Path('products.json').write_text(json.dumps(rows,separators=(',',':'))+'\n')
