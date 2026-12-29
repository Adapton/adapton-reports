from pathlib import Path
p=Path('view97')
s=Path('fine97/fine.js').read_text()
s=s[:s.index('   const elab=index')]+(p/'index.js').read_text()+s[s.index(' let update;'):]
s=s[:s.index('  repair(old')]+(p/'add.js').read_text()+s[s.index('  begin(){'):]
(p/'graph.js').write_text(s)
