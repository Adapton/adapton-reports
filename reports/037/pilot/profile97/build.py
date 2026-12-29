from pathlib import Path
d=Path('profile97')
s=Path('view97/graph.js').read_text()
s=s.replace(' let index,stats;', ' let index,stats,prof=null;')
s=s.replace('   let cv;', '   let cv;const t0=prof?performance.now():0;').replace('   stats.checked++;','   if(prof)prof.check+=performance.now()-t0;stats.checked++;')
s=s.replace('  direct(term){','''  instrument(p){prof=p},
  isolated(term,shallow){
    let x=0;
    for(const slots of passes){
      const slot=slots[focus],g=shallow?slots[0].start:slot.ctx;
      const cv=slot.run(g,0,0,slot.pattern,term,bD);
      if(!XD(cv[1][6][2][1],slot.cv[1][6][2][1]))throw Error("export");
      x+=cv[1][6][3]
    }
    return x
  },
  direct(term){
    const before=prof?performance.now():0;''')
s=s.replace(';aw0(root);',';if(prof)prof.submit+=performance.now()-before;aw0(root);',1)
(d/'graph.js').write_text(s)
v=Path('view97/view.js').read_text()
v=v[:v.index(' const timings=[];')]+(d/'measure.js').read_text()
(d/'view.js').write_text(v)
p=Path('cross/view97.py').read_text().replace('8504','8507').replace('../view97/','../profile97/')
Path('cross/profile97.py').write_text(p)
Path('cross/profile97.sh').write_text(Path('cross/view97.sh').read_text().replace('8504','8507').replace('view97.py','profile97.py'))
