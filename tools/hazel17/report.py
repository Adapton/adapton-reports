"""Build with python tools/hazel17/report.py main/*.log17 engines/*.log17 or omit logs to use saved samples."""
from pathlib import Path
from summary import metrics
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
from dcg_style import defs,edge,thunk,cell
def lookup():
    p='binding17'
    return ''.join([
        '<svg class="dcg17" viewBox="0 0 760 180" role="img" aria-label="General reads cells along a trie path. Bespoke reads the export cell directly.">',
        defs(p),
        '<text x="180" y="22" text-anchor="middle" font-weight="bold">General · versioned trie</text>',
        '<text x="570" y="22" text-anchor="middle" font-weight="bold">Bespoke · direct cell</text>',
        '<path stroke="var(--line)" d="M380 5V171"/>',
        edge(p,88,89,244,56),edge(p,88,95,244,130),edge(p,479,92,630,92),
        thunk(75,92,'check b1',r=13),thunk(466,92,'check b1',r=13),
        cell(256,54,'root',s=11),cell(256,132,'leaf with b0',s=11),
        cell(642,92,'export of b0',s=11),'</svg>'
    ])
css=(reports/'014/index.html').read_text().split('<style>')[1].split('@media print')[0]
page=(here/'body.html').read_text().replace('BASE_STYLE',css).replace('DCG_FIGURE',lookup()).replace('ENGINE_TABLE',table).replace('ENGINE_DATA',json.dumps(engines,separators=(',',':'))).replace('RAW_DATA',json.dumps(cases,separators=(',',':')))
assert cases and 'MAIN_FINDINGS' not in page
out=reports/'017'
out.mkdir(exist_ok=True)
(out/'index.html').write_text(page)
