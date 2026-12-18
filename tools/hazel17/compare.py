"""Compute medians of trial totals, keeping setup and replacement separate."""
from pathlib import Path
import json,csv
from collections import defaultdict
from statistics import median
here=Path(__file__).parent

def samples():
    trials=defaultdict(dict)
    for source in ['maintenance','suffix','wide','partitions']:
        with (here/(source+'.csv')).open() as f:
            for r in csv.DictReader(f):
                if source=='partitions':
                    group='route-'+r['shape']
                    key='p'+r['bits']
                    trials[group,key][r['trial']]=[float(r['setup']),int(r['initial_bytes']),float(r['ms']),int(r['bytes']),*[int(r[k]) for k in ['steps','checks','gets','puts','redirects']]]
                    continue
                if source=='wide':
                    group='wide-'+r['n']+'-'+r['shape']
                    key='w'+r['policy']
                else:
                    group='env-'+r['shape']
                    key=r['method']+(r['depth'] if r['depth']!='0' else '')
                trial=trials[group,key]
                if r['end']=='0':
                    assert r['trial'] not in trial
                    trial[r['trial']]=[float(r['cpu_ms']),int(r['bytes']),0,0,0,0,0,0]
                else:
                    row=trial[r['trial']]
                    row[2]+=float(r['cpu_ms'])
                    row[3]=int(r['bytes'])
                    for i,k in enumerate(['steps','checks','gets','puts']):
                        row[i+4]+=int(r[k])
    out=defaultdict(dict)
    for (group,key),rows in trials.items():
        assert len(rows)==4 and all(r[3]>0 for r in rows.values()), (group,key)
        cols=list(zip(*rows.values()))
        assert all(len(set(c))==1 for c in cols[4:])
        out[group][key]=[round(median(c),6) for c in cols]+[round(min(cols[2]),6),round(max(cols[2]),6)]
    assert len(out)==14 and all(len(row)==(6 if key.startswith('env') else 8) for key,row in out.items())
    return out

if __name__=='__main__':
    for k,rows in sorted(samples().items()):
        print(k)
        for name,(start,init,ms,used,*work) in rows.items():
            print(name,*(round(x,2) for x in [start,init/2**20,ms,used/2**20]),*work[:4])
