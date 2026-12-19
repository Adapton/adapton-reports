import csv, statistics as stats, collections
rows=collections.defaultdict(list)
for r in csv.DictReader(open('results.csv')):
    rows[tuple(r[x] for x in ('edit','level','item_level','queue'))].append(r)
with open('summary.csv','w') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow(['edit','command','item','queue','initial_us','edit_us','undo_us','total_us','commands','hits','bodies','max_reverse','alloc_bytes','versions'])
    for key,rr in rows.items():
        def median(col,phase,rep=True):
            return round(stats.median(float(r[col]) for r in rr if phase(int(r['step'])) and bool(int(r['rep']))==rep),2)
        def edit(i):return i%2==1
        total=stats.median(sum(float(r['us']) for r in rr if int(r['rep'])==j) for j in range(1,6))
        w.writerow([*key,median('us',lambda i:i==0),median('us',edit),median('us',lambda i:i>0 and i%2==0),round(total,2),*[int(median(x,edit,False)) for x in ('executed','hits','lazy_bodies','largest_reverse')],int(median('allocated_bytes',edit)),int(median('versions',lambda i:i==16,False))])
