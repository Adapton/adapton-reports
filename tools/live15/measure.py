"""Read checkpoint counters and 10,000 latencies. No thresholds depend on speed."""
import json,sys,subprocess,math,os
from pathlib import Path
here=Path(__file__).resolve().parent
cuts=[0,1,10,100,1000,10000]
def save(key,kind,lines):
    timings=[];rows=[]
    for line in lines:
        f=line.replace('_','').split()
        if not f:continue
        if f[0]=='T':timings.extend(map(int,f[1:]))
        if f[0]=='C':
            row=list(map(int,f[1:]))
            assert len(row)==7,row
            assert row[1:3]==[15,14],row
            rows.append(row)
    assert len(timings)==10000 and min(timings)>=0,(len(timings),lines[-2:][0][:120])
    assert [r[0] for r in rows]==cuts,rows
    start=0
    for row in rows:
        stop=row[0]
        ts=sorted(timings[start:stop])
        row.extend([sum(ts),*(ts[math.ceil(len(ts)*p)-1] if ts else 0 for p in (.5,.95,.99,1))])
        start=stop
    (here/'raw'/(key+'-'+kind+'.json')).write_text(json.dumps(rows)+'\n')
    print(key,kind,rows[-1],flush=True)
def run(key,cmd):
    for kind in ['sort','type']:
        if key=='fum':
            # New child per prefix. No debug lines until the timing-only pass.
            ctl=subprocess.run([*cmd,kind,'10000','space'],env=dict(os.environ,CENSUS='1'),capture_output=True,text=True,check=True)
            graphs=[list(map(int,l.split()[1:])) for l in ctl.stderr.splitlines() if l.startswith('GRAPH ')]
            assert len(graphs)==10001 and all(r==[15,14,15] for r in graphs),(len(graphs),graphs[:2],graphs[-1:])
            lines=[]
            for n in cuts:
                p=subprocess.Popen([*cmd,kind,str(n),'space'],stdout=subprocess.PIPE)
                out=p.stdout.read()
                _,status,usage=os.wait4(p.pid,0)
                p.returncode=os.waitstatus_to_exitcode(status)
                assert not status and out.strip()==b'()',out[:100]
                lines.append(f'C {n} {graphs[n][0]} {graphs[n][1]} 0 {usage.ru_maxrss*1024} -1 -1')
            text=subprocess.check_output([*cmd,kind,'10000','time'],text=True)
            lines.extend('T '+str(int(l.split()[1].replace('_',''))*1000) for l in text.splitlines() if l.startswith('T '))
        else:
            lines=subprocess.check_output([*cmd,kind],text=True).splitlines()
        save(key,kind,lines)
if __name__=='__main__':run(sys.argv[1],sys.argv[2:])
