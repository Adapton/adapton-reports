"""Paired TypeScript process repetitions and untimed merge counts."""
import csv
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

here = Path(__file__).resolve().parent
repo = Path(sys.argv[1]).resolve()
source = (repo/'bench/main.mjs').read_text()
with TemporaryDirectory(dir=repo) as tmp:
    root = Path(tmp)
    (root/'bench').mkdir()
    (root/'dist').symlink_to(repo/'dist')
    driver = root/'bench/main.mjs'
    driver.write_text(source)
    subprocess.run(['git','apply','--directory='+root.name,str(here/'patches/ts.patch')], cwd=repo, check=True)
    after = driver.read_text()
    with (here/'raw/ts-repeat.csv').open('w') as f:
        w = csv.writer(f,lineterminator='\n')
        w.writerow(['pair','variant','n','seed','edits','rotation','fresh_ns','one_ns','tenth_ns','all_ns'])
        # Process order alternates. Hold all trials within a pair fixed.
        for pair in range(8):
            variants = [('before',source),('after',after)]
            for variant,code in variants[::1 if pair%2==0 else -1]:
                driver.write_text(code)
                cases = [(n,seed,m,(seed+m+pair)%4) for n in (4096,8192,16384,32768)
                         for seed in range(10,16) for m in (0,16)]
                data = ''.join(' '.join(map(str,row))+'\n' for row in cases)
                lines = subprocess.check_output(['node',driver],input=data,text=True).splitlines()
                for row,line in zip(cases,lines,strict=True):
                    if row[1]>10:
                        w.writerow([pair,variant,*row,*map(int,line.split())])
            f.flush()
    # Count emitted merge elements separately so instrumentation cannot affect timings.
    driver.write_text(source.replace('function merge(', 'let writes=0, joins=0; function merge(')
        .replace('return result;', 'writes+=result.length; joins++; return result;')
        .replace('rows[j]=j?', 'writes=joins=0; rows[j]=j?')
        .replace('times[j]=Number(process.hrtime.bigint()-start);','times[j]=[joins,writes].join(" ");'))
    with (here/'raw/ts-work.csv').open('w') as f:
        w = csv.writer(f,lineterminator='\n')
        w.writerow(['n','edits','demand','merges','elements'])
        for n in (4096,8192,16384,32768):
            for m in (0,1,16):
                counts = subprocess.check_output(['node',driver],input=f'{n} 11 {m} 0\n',text=True).split()
                for j,d in enumerate(['First 256','10%','All'],1):
                    w.writerow([n,m,d,*counts[j*2:j*2+2]])
