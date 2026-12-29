from pathlib import Path
p=Path('cross')
s=(p/'replay37.py').read_text().replace('8419','8498')
def sub(old,new):
    global s
    assert s.count(old)==1, old
    s=s.replace(old,new)
sub("        if shape=='bodies':","""        if shape in ('deep','control','localrename'):
            target=int(os.environ['SIZE'])
            lines=['let a0 = 1 in']
            for j in range(1,215):
                size=target if j==1 or os.environ.get('ALL97')=='1' else 5
                body=''
                for k in range(size):
                    if k==size//2:
                        binding='focus = 1'
                        if j==1: body+=chr(10)+'  '
                    elif k==size//2+1: binding=f'u{k} = focus + u{k-2}'
                    else: binding=f'u{k} = '+(('a0 + 1' if j==214 else '1') if k==0 else f'u{k-1}')
                    body+='let '+binding+' in '
                lines.append(f'let a{j} = ('+body+f'u{size-1}) in')
            return chr(10).join(lines+['a214 + 5'])
        if shape=='bodies':""")
sub("        if shape=='end':","""        if shape in ('deep','control','localrename'):
            p.keyboard.press('Control+Home')
            p.wait_for_timeout(450)
            if shape!='control': p.keyboard.press('ArrowDown'); p.keyboard.press('ArrowDown')
            prefix={'deep':'let focus = 1','localrename':'let focus','control':'let a0 = 1'}[shape]
            for _ in prefix:p.keyboard.press('ArrowRight')
            p.wait_for_timeout(800)
            if shape=='localrename':
                edited=s.replace('focus =','focusx =',1)
                checked('rename',['x'],edited)
                checked('undo',[undo],s)
                checked('redo',[redo],edited)
                checked('undo',[undo],s)
            else:
                first=lambda k:s.replace(prefix+' in',prefix+k+' in',1)
                checked('preserve',['2'],first('2'))
                p.evaluate("navigator.clipboard.writeText('.5')")
                for kind,key,expected in [('float','Control+v','2.5'),('int',undo,'2'),('float',redo,'2.5'),('int',undo,'2')]:
                    checked(kind,[key],first(expected))
        elif shape=='end':""")
sub('js.chmod(0o644)', '''patch("['a','a0','ax','b0','a1','absent']","['a0','focus','focusx','u0','u1','absent']")
if os.environ.get('COUNT')=='1':
    patch('visit37(s,b,c,bP,e,f,g,u,i){var','visit37(s,b,c,bP,e,f,g,u,i){if(sites37&&u[1][0]===16){lets97++;ids97.add(JSON.stringify(X(u)));}var')
    patch('var lastItems37,','var ids97=new Set(),lets97=0,lastItems37,')
    patch('sums37=audit?[]:null;visits37=0;', 'sums37=audit?[]:null;visits37=0;lets97=0;ids97.clear();')
    patch('ms:elapsed,bodies:aU0','unique:ids97.size,lets:lets97,ms:elapsed,bodies:aU0')
js.chmod(0o644)''')
sub("assert s==program(name)", "print(repr(s[:150])); assert s==program(name)")
(p/'sweep97.py').write_text(s)
(p/'sweep97.sh').write_text((p/'replay37.sh').read_text().replace('8419','8498').replace('replay37.py','sweep97.py'))
