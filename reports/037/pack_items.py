"""Build shared-037.tar.gz from pinned Git objects and the new evidence."""
from pathlib import Path
import hashlib, subprocess, tempfile, sys
base='da55f794ec356870736c22d7f6790f60d63dedf1'
overlay='1522a83e073fa9c38620bd54b763d331d17617f5'
study=Path(__file__).resolve().parent
hazel=Path(sys.argv[1]).resolve()
with tempfile.TemporaryDirectory() as td:
    root=Path(td)/'experiments-037'
    blob=subprocess.check_output(['git','show',base+':reports/037/experiments-037.tar.gz'],cwd=study)
    if hashlib.sha256(blob).hexdigest()!='0a8d9a8fd1e8028d3196aa8d6e290ba9ed4ede957a60421b06dddfd055b1dd2c':
        raise RuntimeError('base artifact mismatch')
    subprocess.run(['tar','xzf','-'],input=blob,cwd=td,check=True)
    paths=['first','shared37','replay37']
    code=subprocess.check_output(['git','archive',overlay,*['.browser17/report037/'+p for p in paths]],cwd=hazel)
    subprocess.run(['tar','xf','-','--strip-components=2'],input=code,cwd=root,check=True)
    (root/'study').mkdir()
    import shutil
    shutil.copytree(study/'pilot',root/'study'/'pilot',ignore=shutil.ignore_patterns('__pycache__'))
    files='check_zoom.py art-canopy.webp art-leaf.webp art-sections.webp art-roots.webp graphs-data.js graphs.js graphs.html graphs.py lookup.json draft.md SHARED.md item-path.svg header.html render.py controls.html crossover.py test_items.py item_models.py shared-items.json.gz'
    if (study/'stress.txt').exists():files+=' stress.txt'
    for name in files.split():
        (root/'study'/name).write_bytes((study/name).read_bytes())
    manifest=[]
    for d in paths+['study']:
        for path in sorted((root/d).rglob('*')):
            if path.is_file():manifest.append(hashlib.sha256(path.read_bytes()).hexdigest()+'  '+str(path.relative_to(root)))
    (root/'SHARED.sha256').write_text('\n'.join(manifest)+'\n')
    subprocess.run(['tar','--sort=name','--mtime=2026-12-28 00:00:00 UTC','--owner=0','--group=0','--numeric-owner','-czf',study/'shared-037.tar.gz','experiments-037'],cwd=td,check=True)
