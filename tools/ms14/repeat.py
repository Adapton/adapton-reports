"""Alternate process order for eight paired checks at edit 16."""
import csv, subprocess, sys
from pathlib import Path

k, original, candidate = sys.argv[1:]
out = Path(__file__).parent/'raw'/f'{k}-repeat.csv'
with out.open('w') as f:
    writer = csv.writer(f,lineterminator='\n')
    cols = ['fresh','all'] if k=='lean' else ['fresh','first','tenth','all']
    writer.writerow(['pair','version','size','seed',*cols])
    for pair in range(8):
        for version,cmd in [('before',original),('after',candidate)][::1 if pair%2==0 else -1]:
            if k=="lean":
                rows = csv.DictReader(subprocess.check_output([cmd],text=True).splitlines())
                for row in rows:
                    if row['edits']=='16':
                        writer.writerow([pair,version,row['size'],row['seed'],row['fresh_ns'],row['dcg_ns']])
            else:
                cases = [(n,s) for n in (4096,8192,16384,32768) for s in range(10,16)]
                data = ''.join(f'{n} {s} 16 {(s+pair)%4}\n' for n,s in cases)
                lines = subprocess.check_output([cmd],input=data,text=True).splitlines()
                for (n,seed),line in zip(cases,lines,strict=True):
                    times = list(map(int,line.split()))
                    assert len(times)==4 and min(times)>0
                    if seed>10: writer.writerow([pair,version,n,seed,*times])
            f.flush()
