"""Run from this directory. The picture is a projection of example.json."""
import json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[4]/'tools'))
from dcg_style import defs,edge,cell,thunk
history=json.load(open('example.json'))
edges={(x['metaTime'],e['source'][0],e['action']['type'],e['target'][0],e['status']) for x in history['edges'] for e in [x['edge']]}
for t,a,k,b,s in [(10,'2-fifo','get','2-fifo-commands','aligned'),(11,'2-fifo','put','12-span(0)','aligned'),(35,'9-fifo','get','12-span(0)','aligned'),(47,'2-fifo','get','2-fifo-commands','signaled'),(52,'2-fifo','put','12-span(1)','aligned'),(74,'9-fifo','get','12-span(1)','aligned')]:
    assert (t,a,k,b,s) in edges

def text(x,y,label,size=15,bold=False):
    return f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{650 if bold else 450}" text-anchor="middle">{label}</text>'
def line(x,y,u,v):
    return f'<path d="M{x} {y}L{u} {v}" stroke="currentColor" stroke-opacity=".55" stroke-width="2"/>'
def box(x,y,w,h):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="currentColor" fill-opacity=".055" stroke="currentColor" stroke-opacity=".38"/>'
def svg(p,h,label,body):
    return f'<svg class="qfig" role="img" aria-label="{label}" viewBox="0 0 620 {h}" xmlns="http://www.w3.org/2000/svg">'+defs(p)+body+'</svg>'
def structure():
    b=text(310,24,'After pop 8 · eight items remain',18,True)
    for x,lab,val in [(76,'Pop end','0'),(544,'Push end','7')]:
        b+=box(x-61,91,122,87)+text(x,119,lab,16,True)+text(x,153,val,22)
    b+=line(209,130,310,65)+line(310,65,411,130)
    for x,y,n,v in [(209,130,12,'2, 12'),(310,65,16,'4, 16'),(411,130,22,'5, 22')]:
        b+=cell(x,y,s=14)+text(x,y+35,'S'+str(n),15,True)+text(x,y+55,v)
    b+=text(310,224,'FIFO order',15,True)+text(310,251,'0     ·     2, 12     ·     4, 16     ·     5, 22     ·     7',19)
    return svg('q20tree',266,'Front 0, three sealed spans rooted at S16, rear 7. The left span S12 comes out first.',b)
def actions():
    p='q20act'
    b=text(310,21,'First run · selected actions',17,True)
    for x,n in [(154,'2'),(466,'9')]:
        b+=text(x,52,'Here',15,True)+edge(p,x,60,x,112,'putForce')+text(x+56,89,'putForce',14)
        b+=thunk(x,130,r=16)+text(x,166,'T'+n,16,True)
    b+=cell(39,130,s=13)+cell(581,130,s=13)+cell(310,130,s=14)
    b+=edge(p,137,130,53,130)+edge(p,483,130,567,130)+edge(p,171,130,295,130,'put')+edge(p,449,130,325,130)
    for x,k in [(96,'get'),(231,'put'),(389,'get'),(526,'get')]: b+=text(x,116,k,14)
    for x,s in [(39,'C2'),(581,'C9'),(310,'S12 · v0')]:b+=text(x,166,s,15,True)
    b+=text(310,195,'T2 seals [2, 12]. Later T9 reads that same cell.',16)
    b+=line(20,215,600,215)+text(310,243,'Edit · meta-time 47',17,True)
    b+=cell(126,290,s=14,highlight_edit=True)+thunk(310,290,r=16)
    b+=edge(p,293,290,146,290,'get','signaled')+text(221,276,'get · signaled',14)
    b+=text(126,328,'C2 · 2 becomes 42',15,True)+text(310,328,'T2',15,True)
    b+=text(488,285,'Only the read',15)+text(488,306,'is shown here.',15)
    b+=line(20,353,600,353)+text(310,382,'Repair 49–50 · put 52 · later read 74',17,True)
    b+=thunk(126,427,r=16,state='repair')+cell(310,427,s=14)+thunk(494,427,r=16)
    b+=edge(p,150,427,295,427,'put')+edge(p,477,427,325,427,'get')+text(221,415,'put',14)+text(404,415,'get',14)
    for x,s in [(126,'T2 · repairing'),(310,'S12 · v1'),(494,'T9')]:b+=text(x,465,s,15,True)
    b+=text(310,495,'Pop 10 now returns push 2 with value 42.',16)
    return svg(p,510,'T2 puts span 12, T9 reads it. Editing command cell C2 signals T2’s read. T2 writes a new revision that T9 reads.',b)
for name,body in [('structure',structure()),('actions',actions())]:
    Path(name+'.svg').write_text(body+'\n')
