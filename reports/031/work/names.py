"""Validate and summarize symbol and representation experiments."""
import json,sys
from pathlib import Path
from statistics import median,mean
from analyze import read,seeds
here=Path(__file__).parent
policies=dict(ml=['original','labels','derived','prepared','incremental'],
              rs=['original','compact','reuse','both','incremental'])
def summarize(lang,lines):
    rows={}
    for line in lines:
        c,s,r,v=json.loads(line)
        assert (c,s,r) not in rows
        if r>=0:assert len(v)==129 and v==sorted(v)
        elif lang=='ml':assert len(v)==129 and all(len(x)==6 for x in v)
        else:assert len(v)==min(32,130+r) and all(len(x)==10 for x in v)
        rows[c,s,r]=v
    keys=list(range(5))+([-1] if lang=='ml' else [-1,-33,-65,-97,-129])
    assert set(rows)=={(c,s,r) for c in policies[lang] for s in seeds for r in keys}
    old=read('rs',(here/'rs.jsonl').read_text().splitlines())
    result={}
    for c in policies[lang]:
        times=[]; counts=[];initial=[];ends=[];perstep=[]
        for s in seeds:
            runs=[rows[c,s,i] for i in range(5)]
            times.append([median(a[k] for a in runs)/1e6 for k in [0,-1]]+
                         [median(a[-1]-a[0] for a in runs)/1e6])
            perstep.extend(median(a[i+1]-a[i] for a in runs)/1e3 for i in range(128))
            if lang=='ml':
                a=rows[c,s,-1]
            else:
                v=[x for i in range(0,129,32) for x in rows[c,s,-1-i]]
                prior=old['check',s,0,'incremental' if c=='incremental' else 'adapton']
                assert [x[:8] for x in v[1:]]==[x[:8] for x in prior]
                a=[x[9]+[sum(x[8][:6])] for x in v]
                ends.append(sum(x[8][13] for x in v)/1e6)
            initial.append(a[0]);counts.extend(a[1:])
        result[c]=(times,counts,perstep)
        print(lang,c,'opening',*[round(mean(x),1) for x in zip(*initial)])
        print('mean/step',*[round(mean(x),3) for x in zip(*counts)],'live',round(mean(ends),2) if ends else '-')
        print('ms opening session repairs',*[round(median(x),4) for x in zip(*times)],'wins',*[sum(x[k]<y[k] for x,y in zip(times,result['original'][0])) for k in [0,1,2]])
    return result
if __name__=='__main__':
    for lang in policies:
        target=here/f'names-{lang}.jsonl'
        if len(sys.argv)>1:
            if lang!=sys.argv[1]:continue
            lines=[x.split('SYMBOL ')[1].strip() for x in Path(sys.argv[2]).read_text().splitlines() if 'SYMBOL [' in x]
            summarize(lang,lines)
            target.write_text('\n'.join(lines)+'\n')
        else:
            summarize(lang,target.read_text().splitlines())

def tables():
    page=here.parent/'index.html'
    html=page.read_text()
    labels={'original':'Adapton','labels':'Cache labels','derived':'Cache derived names','prepared':'Prefill cache',
            'compact':'Compact','reuse':'Reuse','both':'Compact + reuse','incremental':'Incremental'}
    for lang in ('ml','rs'):
        values=summarize(lang,(here/f'names-{lang}.jsonl').read_text().splitlines())
        columns=['Client','Nat','Text','Call','Tag','kB/edit','Opening ms','Repairs ms','Session ms']
        h=['<div class="scroll"><table><thead><tr>'+''.join(f'<th>{x}</th>' for x in columns)+'</tr></thead><tbody>']
        for c,(times,counts,_) in values.items():
            avg=list(map(mean,zip(*counts)))
            row=[labels[c],*[f'{x:.2f}' for x in avg[:4]],f'{avg[-1]/1000:.1f}',
                 *[f'{median(a[i] for a in times):.2f}' for i in [0,2,1]]]
            h.append('<tr>'+''.join(f'<td>{x}</td>' for x in row)+'</tr>')
        h.append('</tbody></table></div>')
        a,b=f'<!-- {lang}Names -->',f'<!-- /{lang}Names -->'
        assert html.count(a)==html.count(b)==1
        html=html.split(a)[0]+a+'\n'+'\n'.join(h)+'\n'+b+html.split(b)[1]
    page.write_text(html)
