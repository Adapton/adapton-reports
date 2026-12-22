"""Build one report from the short traces, scale jobs and separate replays."""
import json
from pathlib import Path
from publication_results import table

root = Path(__file__).resolve().parent
short = json.loads((root/'runs.json').read_text())
short['ocaml'] = json.loads((root/'ocaml-optimized.json').read_text())
assert short['rust'].keys() == short['ocaml'].keys()
data = {lang:{'short/'+key:rows for key,rows in traces.items()} for lang,traces in short.items()}
files = sorted((root/'scaled').glob('*.js'))
assert len(files)==22
scripts = ''.join(f'<script src="study/scaled/{f.name}"></script>\n' for f in files)
scope = json.loads((root.parents[1]/'026'/'multi.json').read_text())
curves = [dict(n=r['n'],client=r['client'],a=r['a'],f=r['f']) for r in scope if r['k']==9 and r['w']==8]
assert len(curves)==6
page = (root/'template.html').read_text()
for key,value in {
    '<!--same-demand-->': (root/'same-demand.html').read_text().replace('<!--publication-rows-->',table()),
    '<!--typecheck-->': (root/'scope.html').read_text().replace('/*CURVES*/',json.dumps(curves)),
    '<!--endpoint-->': (root/'hull-reader.html').read_text().replace('/*ENDPOINT*/',(root/'hull-reader.json').read_text()),
    '/*DATA*/': json.dumps(data,separators=(',',':')),
    '<!--scripts-->': scripts,
    '/*EXPLORER*/': (root/'scale.js').read_text()
}.items():
    assert page.count(key)==1,key
    page = page.replace(key,value)
(root.parent/'index.html').write_text(page)
(root.parent/'scale.html').write_text((root/'scale.html').read_text())
