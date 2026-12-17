"""Read a generated Racket or Python phase driver, add GC readings and rerun it."""
import subprocess,sys,json
from pathlib import Path
k,driver=sys.argv[1:]
src=Path(driver)
s=src.read_text()
if k=='rkt':
    s=s.replace('(define ts null)','(define ts null) (define gs null)').replace('(define (mark) (set! ts','(define (mark) (set! gs (cons (current-gc-milliseconds) gs)) (set! ts').replace('(displayln (string-append "M "', '(displayln (string-append "G " (string-join (map number->string (reverse gs)))))(displayln (string-append "M "')
    cmd='racket'
else:
    s=s.replace('    def mark(): ts.append(perf_counter_ns())','''    import gc
    gs,pauses=[],[]
    def hook(phase,info):pauses.append(perf_counter_ns())
    gc.callbacks.append(hook)
    def mark():
        ts.append(perf_counter_ns())
        gs.append(sum(b-a for a,b in zip(pauses[::2],pauses[1::2])))''').replace('    print("M",*ts)','    gc.callbacks.remove(hook)\n    print("G",*gs)\n    print("M",*ts)')
    cmd=sys.executable
out=src.with_name('check_gc'+src.suffix)
out.write_text(s)
cases=[(n,s) for n in (4096,8192,16384,32768) for s in range(10,16)]
data=''.join(f'{n} {s} 16 {s%4}\n' for n,s in cases)
lines=iter(x for x in subprocess.check_output([cmd,out],input=data,text=True).splitlines() if x.startswith(('G ','M ')))
def spans(key):
    line=next(lines)
    assert line.startswith(key)
    vals=list(map(int,line.split()[1:]))
    assert len(vals)==35
    return [b-a for a,b in zip(vals,vals[1:])]
rows=[]
for n,s in cases:
    caps=[0,256,n//10,n]
    for c in caps[s%4:]+caps[:s%4]:
        if c:
            g,t=spans('G'),spans('M')
            if s>10:rows.append([n,s,c,t,g])
(Path(__file__).parent/'raw'/f'{k}-gc.json').write_text(json.dumps(rows)+'\n')
