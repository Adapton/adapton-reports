"""Import Scope alignment job logs, validate against the earlier audit, rebuild tables."""
import json,sys
from pathlib import Path
from statistics import median
root=Path(__file__).resolve().parent
archive=root/'align.jsonl'
runs,checks={},{}
cases={'one':'One spelling','eight':'Eight spellings','reach':'Eight across chunks'}
seeds=[17,42,73]
variants=['stock','unit','child','both']
clients=['general','bespoke']
def read(tag,row):
    if tag=='CHECK':
        case,k,c,v,data,skip=row
        key=(case,k,c,v)
        assert key not in checks
        checks[key]=data,skip
    else:
        case,k,r,c,v,t=row
        key=(case,k,r,c,v)
        assert key not in runs and t[0]>0 and t[-1]>t[0]
        runs[key]=(t[0],t[-1]-t[0],t[-1])
if sys.argv[1:]:
    for path in sys.argv[1:]:
        for line in Path(path).read_text().splitlines():
            for tag in ['CHECK','ALIGN']:
                if tag+' [' in line:
                    row=json.loads(line.split(tag+' ',1)[1])
                    if tag=='ALIGN':
                        t=row[-1]
                        assert len(t)==129 and t==sorted(t)
                    read(tag,row)
else:
    for line in archive.read_text().splitlines():
        tag,*row=json.loads(line)
        read(tag,row)
assert len(runs)==900 and len(checks)==72
for line in (root/'scope-checks.jsonl').read_text().splitlines():
    w,d,k,c,steps=json.loads(line)
    case='one' if w==1 else 'reach' if d=='reach' else 'eight'
    expected=list(map(sum,zip(*(x[4:] for x in steps))))
    for v in variants:
        data,(unit,child,parent,signals)=checks[case,k,c,v]
        assert data==expected and signals==checks[case,k,c,'stock'][1][-1]
        assert unit==(expected[6] if v=='unit' else 0)
        assert 0<=child<=expected[6] and 0<=parent<=expected[2]
        if v=='both': assert child==checks[case,k,c,'child'][1][1]
def dump(row): return json.dumps(row,separators=(',',':'))+'\n'
if sys.argv[1:]:
    archive.write_text(''.join(dump(['CHECK',*key,*val]) for key,val in sorted(checks.items()))+
                       ''.join(dump(['ALIGN',*key,[a,b]]) for key,(a,_,b) in sorted(runs.items())))
def table(head,rows):
    return '<div class="scroll"><table><thead><tr>'+''.join(f'<th>{x}</th>' for x in head)+'</tr></thead><tbody>\n'+''.join(
        '<tr>'+''.join(f'<td>{x}</td>' for x in row)+'</tr>\n' for row in rows)+'</tbody></table></div>'
def ms(x): return f'{x/1e6:.3f}'
base=[]; delta=[]
for case,label in cases.items():
    def times(c,v,k,j): return [runs[case,k,r,c,v][j] for r in range(10)]
    for c,title in [('fresh','Fresh'),('peer','Incremental'),('general','General'),('bespoke','Bespoke')]:
        base.append([label,title,*[ms(median(median(times(c,'stock',k,j)) for k in seeds)) for j in range(3)]])
        if c not in clients: continue
        for v,caption in zip(variants[1:],['Unit result','Child scan','Both scans']):
            def differences(j):
                return [median(100*(a/b-1) for a,b in zip(times(c,v,k,j),times(c,'stock',k,j))) for k in seeds]
            values=differences(1)
            counts=[sum(checks[case,k,c,v][1][i] for k in seeds) for i in range(3)]
            delta.append([label,title,caption,*[f'{x:+.1f}%' for x in values],f'{median(differences(2)):+.1f}%'])
            print(case,title,v,counts,delta[-1][3:])
def replace(slot,content):
    p=root.parent/'index.html'
    left,rest=p.read_text().split('<!-- '+slot+' -->')
    _,right=rest.split('<!-- /'+slot+' -->')
    p.write_text(left+'<!-- '+slot+' -->\n'+content+'\n<!-- /'+slot+' -->'+right)
print(base)
replace('align-base',table(['Program','Client','Open (ms)','All edits (ms)','Session (ms)'],base))
replace('align-delta',table(['Program','Client','Shortcut','Seed 17','Seed 42','Seed 73','Session'],delta))
