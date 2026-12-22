"""Regenerate the measured tables in Report 031 after validating both inputs."""
from analyze import here, read, programs, seeds, median, mean

def table(head,body):
    return ('<div class="scroll"><table><thead><tr>'+
            ''.join(f'<th>{x}</th>' for x in head)+'</tr></thead><tbody>\n'+
            ''.join('<tr>'+''.join(f'<td>{x}</td>' for x in row)+'</tr>\n' for row in body)+
            '</tbody></table></div>')

cost=[]
edits=[]
for lang,clients in programs.items():
    data=read(lang,(here/(lang+'.jsonl')).read_text().splitlines())
    for c in clients:
        label=('OCaml' if lang=='ml' else 'Rust')+' · '+dict(adapton='Adapton',structural='Incr structural',incremental='Incr structural',physical='Incr physical',packed='Incr packed')[c]
        setup=[];repair=[];total=[];metrics=[];per_edit=[]
        for s in seeds:
            runs=[data['time',s,r,c] for r in range(len(clients))]
            setup.append(median(a[0] for a in runs))
            repair.append(median(a[-1]-a[0] for a in runs))
            total.append(median(a[-1] for a in runs))
            metrics+=data['check',s,0,c]
            per_edit.extend((b-a)/1000 for run in runs for a,b in zip(run,run[1:]))
        cost.append([label,*[f'{median(x)/1e6:.2f}' for x in (setup,repair,total)],
                    f'{median(per_edit):.1f}',f'{sorted(per_edit)[int(.95*len(per_edit))]:.1f}'])
        _,m,n,p,l,e,h,q,b=map(mean,zip(*metrics))
        edits.append([label,f'{m:.2f}',f'{n:,.0f}',f'{p:,.0f}',f'{e+q:.2f}',f'{b/1000:.1f}'])

page=here.parent/'index.html'
html=page.read_text()
for tag,cols,body in [('cost',['Client','Setup ms','Repairs ms','Session ms','Median µs','P95 µs'],cost),
                      ('edits',['Client','Merges','Emitted','Published copies','Tests','kB'],edits)]:
    start,end=f'<!-- {tag} -->',f'<!-- /{tag} -->'
    assert html.count(start)==html.count(end)==1
    html=html.split(start)[0]+start+'\n'+table(cols,body)+'\n'+end+html.split(end)[1]
page.write_text(html)
