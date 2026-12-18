"""Build with python tools/hazel17/report.py main/*.log17 engines/*.log17 or omit logs to use saved samples."""
from pathlib import Path
from summary import metrics
from compare import samples
import re,sys,json
here=Path(__file__).resolve().parent
reports=here.parents[1]/'reports'
cases={}
controls={}
for path in sys.argv[1:]:
    for shape,n,method,rep,j,ms,count in re.findall(r'HAZ17 (\w+) (\d+) ([\w-]+) (\d+) (\d+) ([\d.]+) (\d+)',Path(path).read_text()):
        table=controls if method.startswith(("current-","revised-")) else cases
        trials=table.setdefault(shape+'-'+n,{}).setdefault(method,{}).setdefault(int(rep),[])
        assert int(j)==len(trials),(shape,n,method,rep,j)
        trials.append([float(ms),int(count)])
if controls:
    assert set(controls)=={f'{s}-400' for s in ['small','chain','large']}
    for methods in controls.values():
        assert set(methods)=={x+'-'+m for x in ['current','revised'] for m in ['direct','K0B1']}
        for trials in methods.values():
            assert set(trials)==set(range(6)) and all(len(t)==13 for t in trials.values())
    (here/'engines.json').write_text(json.dumps(controls,separators=(',',':'))+'\n')
if cases:
    assert set(cases)=={f'{s}-{n}' for s in ['small','chain','large'] for n in [100,400,1000]}
    for methods in cases.values():
        graph={'direct','K0B1','K2B1','K4B1','K0B5','K2B5','K4B5'}
        assert set(methods)==graph|{'dev','fresh','fixed','fixed-fresh','DefStatics'},methods.keys()
        for trials in methods.values():
            assert set(trials)==set(range(4)) and all(len(t)==13 for t in trials.values())
    (here/'data.json').write_text(json.dumps(cases,separators=(',',':'))+'\n')
elif (here/'data.json').exists():
    cases=json.loads((here/'data.json').read_text())
engines=json.loads((here/'engines.json').read_text())
table='<div class="scroll"><table><thead><tr><th>400 definitions</th><th>Application</th><th>Initial ms</th><th>Edit ms</th><th>12-step total ms</th></tr></thead><tbody>'
for shape in ['small','large','chain']:
    m=engines[shape+'-400']
    for method in ['K0B1','direct']:
        prev,cur=[metrics(m[k+'-'+method]) for k in ['revised','current']]
        table+='<tr><td>'+shape.title()+'</td><td>'+('Bespoke' if method=='direct' else 'K0 B1')+'</td>'+''.join(f'<td>{prev[j]:.2f} → {cur[j]:.2f}</td>' for j in [0,1,3])+'</tr>'
table+='</tbody></table></div>'
# Use the series' DCG key for both applications.
sys.path.insert(0,str(here.parent))
from appendix import render
from analysis import appendix_b
from dcg_style import defs,edge,thunk,cell
def label(x,y,text,size=15,color='ink',weight=500,align='middle'):
    return f'<text x="{x}" y="{y}" text-anchor="{align}" style="font-size:{size}px;fill:var(--{color});font-weight:{weight}">{text}</text>'

def flow(chain):
    title='Dependent chain' if chain else 'Small sums'
    count=201 if chain else 2
    formula='b0 = a0' if chain else 'b0 = a0 + 0'
    o=[f'<svg viewBox="0 0 430 278" role="img" aria-label="{title}. {count} definitions rechecked.">',
       label(12,27,title,19,'ink',700,'start'),label(418,27,f'{count} of 400',19,'accent',700,'end'),
       label(12,53,formula,16,'muted',500,'start')]
    def arrow(x,y,vertical,active):
        color='accent' if active else 'muted'
        o.append(f'<path transform="translate({x} {y}) rotate({90 if vertical else 0})" d="M0 0h30m-6 -5 6 5 -6 5" fill="none" stroke="var(--{color})" stroke-width="{2.8 if active else 1.4}" opacity="{1 if active else .55}"/>')
    for j,(x,n) in enumerate([(47,0),(151,1),(255,2),(383,199)]):
        for row,y in enumerate([101,196]):
            active=j==0 or (row and chain)
            color='accent' if active else 'muted'
            kind=('b' if row else 'a')+str(n)
            value=('Float' if chain or not row else 'Int · error') if active else 'Int'
            o.extend([f'<rect x="{x-38}" y="{y-29}" width="76" height="58" rx="9" fill="var(--{color})" fill-opacity="{.13 if active else .04}" stroke="var(--{color})" stroke-width="{2 if active else 1}" stroke-opacity="{1 if active else .45}"/>',label(x,y-5,kind,16,color,700),label(x,y+16,value,14,'old' if 'error' in value else color)])
        arrow(x,134,True,j==0)
        if j<2:arrow(x+38,196,False,chain)
    o.extend([label(319,105,'…',22,'muted'),label(319,200,'…',22,'accent' if chain else 'muted'),
              label(215,258,'Every b inherits the new type.' if chain else 'The type error stays at b0.',16,'ink',600),'</svg>'])
    return ''.join(o)

def lookup(direct,phase):
    p=f'read17-{int(direct)}-{phase}'
    old=phase==0
    sig=phase==1
    value='Int' if old else 'Float'
    title='Bespoke · direct export' if direct else 'General · versioned trie'
    o=[f'<svg class="dcg17" viewBox="0 0 430 334" role="img" aria-label="{title}. The read of b0 is {"signaled" if sig else "clean"}.">',defs(p),
       label(215,28,title,19,'ink',700),
       thunk(74,99,r=17),label(74,64,'Loop chunk',15),
       edge(p,93,99,278,99,'putForce','signaled' if sig else None),
       label(184,84,'putForce',14,'muted'),
       thunk(300,99,r=18),label(300,64,'Check b1',15),
       label(374,104,'pending' if sig else value,15,'old' if sig else 'ink',600)]
    if not direct:
        o.extend([edge(p,283,110,67,226),cell(56,243,s=15),label(56,285,'Root'),
                  edge(p,288,114,182,226),cell(168,243,s=15),label(168,285,'Branch'),
                  label(237,248,'…',24,'muted')])
    o.extend([edge(p,316,110,337,226,'get','signaled' if sig else None),
              label(352,182,'get',14,'muted'),cell(340,243,s=15,highlight_edit=sig),
              label(340,285,'Export of b0' if direct else 'Leaf with b0'),
              label(340,309,'b0 · '+value,16,'teal',700),'</svg>'])
    return ''.join(o)

def diagrams():
    return ''.join('<div class="panels phase" '+('hidden' if i!=1 else '')+'>'+lookup(False,i)+lookup(True,i)+'</div>' for i in range(3))

css=(reports/'014/index.html').read_text().split('<style>')[1].split('@media print')[0]
continuum=(here/'continuum.html').read_text()+'<script>'+(here/'continuum.js').read_text().replace('CONTINUUM_DATA',json.dumps(samples(),separators=(',',':')))+'</script>'
fan = json.loads((here/'fan.json').read_text())
space = json.loads((here/'memory.json').read_text())
assert fan.keys()==space.keys()==cases.keys()
for key in fan:
    assert fan[key].keys()==space[key].keys()==cases[key].keys()|{'Root','W1','W3','W6','WP','WL'}
    for m in fan[key]:
        assert len(fan[key][m])==4 and all(len(t)==13 for t in fan[key][m].values())
        assert len(space[key][m])==3 and all(len(t)==4 for t in space[key][m])
page=(here/'body.html').read_text().replace('BASE_STYLE',css).replace('FAN_FINDINGS',(here/'findings.html').read_text()).replace('FAN_SAMPLES',json.dumps(fan,separators=(',',':'))).replace('FAN_SPACE',json.dumps(space,separators=(',',':'))).replace('CONTINUUM_SECTION',continuum).replace('ANALYSIS_SECTION',appendix_b()).replace('OCAML_LISTINGS',render('ml')).replace('FUMOLA_LISTINGS',render('fumola')).replace('DCG_FIGURE',diagrams()).replace('FLOW_FIGURE',flow(False)+flow(True)).replace('ENGINE_TABLE',table).replace('ENGINE_DATA',json.dumps(engines,separators=(',',':'))).replace('RAW_DATA',json.dumps(cases,separators=(',',':')))
assert cases and 'MAIN_FINDINGS' not in page
out=reports/'017'
out.mkdir(exist_ok=True)
(out/'index.html').write_text(page)
