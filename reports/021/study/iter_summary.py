"""Emit the full-demand tables from iterator.csv."""
import csv
from statistics import median
from pathlib import Path

rows=list(csv.reader(Path('iterator.csv').read_text().splitlines()))
assert len(rows)==702 and len(set(tuple(r[:7]) for r in rows))==702
for w,label in [('arc','256 points on an arc · unit nudges'),
                ('small','4,096 random points · unit nudges'),
                ('jump','4,096 random points · replacements')]:
    print('<details'+(' open' if w=='arc' else '')+'><summary>'+label+'</summary><div class="scroll"><table>')
    print('<tr>'+''.join('<th>'+h+'</th>' for h in
        ['Client','Level','Chunks','Max length','Build ms','Clean ns','128 edits ms','Clean forces','Edit forces','Checks','Nodes'])+'</tr>')
    for k in ('0','2','4','6'):
        for a in ('cons','walk','flat','tree'):
            if a=='cons' and k!='0':continue
            x=[r for r in rows if r[2]==w and r[4]==k and r[5]==a]
            assert len(x)==18
            def m(i):
                return median(median(float(r[i]) for r in x if r[0]==str(s) and
                    (int(r[6])>0)==(10<=i<13)) for s in range(12345,12348))
            values=[a.title(),'—' if a=='cons' else k]+[
                f'{m(i)/1000:.3f}' if i in (10,12) else f'{m(i):,.0f}'
                for i in (8,9,10,11,12,13,14,17,18)]
            print('<tr>'+''.join('<td>'+v+'</td>' for v in values)+'</tr>')
    print('</table></div></details>')
