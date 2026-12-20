from pathlib import Path
import sys
d=Path(sys.argv[1])
s=(d/'timed.ml').read_text().split('let methods=')[0]
s=s[:s.index('let expected=')]+s[s.index('let floor '):]
s=s[:s.index('let answers=')]+s[s.index('type task ='):]
s=s.replace('let edits=128','let edits=int_of_string Sys.argv.(6)\nlet height_level=int_of_string Sys.argv.(7)')
s+=Path('large.ml').read_text().split('let ()=')[0]
for kind in ['scalar','paged']:
    a=s
    if kind=='paged':
        a=a[:a.index('let cells :')]+Path('heights.ml').read_text()+'\n'+a[a.index('let cross '):]
        a=a.replace('let dx=u-x and c= !cells.(i) in','let dx=u-x in')
        a=a.replace('dx*get c','dx*snd(point i)').replace('get_gt c (floor z dx)','read i [Proj.Test_int(Proj.Gt,floor z dx)]').replace('get_lt c (-floor z (-dx))','read i [Proj.Test_int(Proj.Lt,-floor z (-dx))]')
        a=a.replace('Option.get (peek !cells.(i))','inspect i').replace('cells:=Array.mapi(fun i v->cell (Symbol.tag names.(i) "y") v)y;', 'setup_y y;')
        assert '!cells' not in a
        a+='\nlet shape()=Array.length !pages,!max_len\n'
    else:
        a+='\nlet edit i v=put !cells.(i) v\nlet shape()=n,1\n'
    (d/(kind+'.ml')).write_text(a+Path('height_run.ml').read_text())
