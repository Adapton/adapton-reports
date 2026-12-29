"""From a clean unpacked water-source.zip, run python3 water-build.py."""
from pathlib import Path
import subprocess as sp
from zipfile import ZipFile,ZIP_DEFLATED
sp.run(['dune','build','--profile','release','lab/bridge.bc.js','lab/grid_bridge.bc.js'],check=True)
sp.run(['dune','runtest','--profile','release'],check=True)
Path('grid.js').write_bytes(Path('_build/default/lab/grid_bridge.bc.js').read_bytes())
Path('water.js').write_bytes(Path('_build/default/lab/bridge.bc.js').read_bytes())
s=Path('index.html').read_text()
s=s.replace('<link rel="stylesheet" href="style.css?v=contrast">','<style>'+Path('style.css').read_text()+'</style>')
for file in ['water.js','grid.js','view.js']:
    body=Path(file).read_text().replace('</script','<\\/script')
    s=s.replace('<script src="'+file+'?v=legend"></script>','<script>'+body+'</script>')
s=s.replace('href="../"','href="https://adapton.github.io/adapton-reports/"').replace('href="water-', 'href="https://adapton.github.io/adapton-reports/038/water-')
Path('water-lab.html').write_text(s)
with ZipFile('water-source.zip','w',ZIP_DEFLATED) as z:
    for path in ['LICENSE','README.md','dune-project','adapton.opam','index.html','style.css','view.js','water-build.py',*sorted(Path('src').glob('*')),*sorted(Path('lab').glob('*'))]:
        if Path(path).is_file():z.write(path)
