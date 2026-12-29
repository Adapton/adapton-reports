from pathlib import Path
s=Path('cross/fine97.py').read_text().replace('8501','8502')
def sub(a,b):
 global s
 assert s.count(a)==1,a
 s=s.replace(a,b)
sub("win.fine97=method==='Fine';","win.index97=method==='Fine';win.fine97=win.index97||method==='Reads';")
sub("old&&globalThis.fine97&&inner97.repair","old&&globalThis.index97&&inner97.repair")
sub("if(!update)update=prepare(it);","if(globalThis.index97&&!update)update=prepare(it);") if 'if(!update)update=prepare(it);' in s else sub("Path('../fine97/fine.js').read_text()", "Path('../fine97/fine.js').read_text().replace('if(!update)update=prepare(it);','if(globalThis.index97&&!update)update=prepare(it);')")
sub('js.chmod(0o644)',"""patch("const order=['Fresh','Ordinary','Adapton'];","const order=['Fresh','Ordinary','Reads'];")
js.chmod(0o644)""")
Path('cross/ablate97.py').write_text(s)
Path('cross/ablate97.sh').write_text(Path('cross/fine97.sh').read_text().replace('fine97.py','ablate97.py').replace('8501','8502'))
