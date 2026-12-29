from pathlib import Path
s=Path('cross/ablate97.py').read_text().replace('8502','8503')
def sub(a,b):
 global s
 assert s.count(a)==1,a
 s=s.replace(a,b)
sub('for k in range(size):','''pos=int(os.environ["FOCUS"]) if j==1 else size//2
                for k in range(size):''')
s=s.replace('k==size//2','k==pos')
sub("                    body+='let '",'''                    if j==1 and os.environ.get('REAL')=='1':
                        if k==0: binding='u0 = (fun (x : Int) -> x + 1)'
                        if k==1: binding='u1 = u0(1)'
                        if k==pos+1: binding=f'u{k} = u0(focus) + u{k-2}'
                    body+='let ' ''')
sub("                p.evaluate(\"navigator.clipboard.writeText('.5')\")",'''                checked('again',['3'],first('23'))
                p.evaluate("navigator.clipboard.writeText('.5')")''')
sub("[('float','Control+v','2.5'),('int',undo,'2'),('float',redo,'2.5'),('int',undo,'2')]", "[('float','Control+v','23.5'),('int',undo,'23'),('float',redo,'23.5'),('int',undo,'23')]")
sub("globalThis.use97&&pos===1?", "globalThis.use97&&pos===1&&(!globalThis.defer97||old)?")
sub("win.index97=method==='Fine';", "win.defer97=method==='Lazy';win.index97=method==='Fine'||win.defer97;")
sub("win.use97=win.fine97||method==='Inner';","win.use97=win.fine97;")
s=s.replace("'Inner','Fine'", "'Lazy','Fine'")
sub("Path('../fine97/fine.js').read_text()", "Path('../fine97/fine.js').read_text().replace('focus=size>>1;', 'focus='+str(int(os.environ['FOCUS']))+';')")
Path('cross/pos97.py').write_text(s)
Path('cross/pos97.sh').write_text(Path('cross/ablate97.sh').read_text().replace('ablate97.py','pos97.py').replace('8502','8503'))
