import json
from pathlib import Path

root=Path(__file__).resolve().parent
data=json.loads((root/'runs.json').read_text())
data['ocaml']=json.loads((root/'ocaml-optimized.json').read_text())
assert data['rust'].keys()==data['ocaml'].keys()
page=(root/'template.html').read_text().replace('/*DATA*/',json.dumps(data,separators=(',',':')))
(root.parent/'index.html').write_text(page)

# Reuse the original controls, plotting code and definitions on the scaling page.
def replace_section(page, start, stop, body):
    left, rest = page.split(start)
    _, right = rest.split(stop)
    return left + body + '\n' + stop + right

page = (root/'template.html').read_text().replace('What does one repair cost?', 'Scaling to 120 edits')
intro, results = (root/'scale.html').read_text().split('<!--results-->')
page = replace_section(page,'<!--intro-->','<!--controls-->',intro)
page = replace_section(page,'<!--results-->','<!--footer-->',results)
files = sorted((root/'scaled').glob('*.js'))
assert len(files)==20
scripts = ''.join(f'<script src="study/scaled/{f.name}"></script>\n' for f in files)
page = replace_section(page,'/*datasets*/','/*selectors*/',
    'const data={rust:{},ocaml:{}};</script>\n'+scripts+'<script>')
cases, summary = (root/'scale.js').read_text().split('/*summary*/')
page = replace_section(page,'/*workloads*/','/*shared*/',cases)
page = replace_section(page,'/*summary*/','/*charts*/',summary)
endpoint = (root/'hull-reader.html').read_text().replace(
    '/*ENDPOINT*/',json.dumps(json.loads((root/'hull-reader.json').read_text())))
(root.parent/'scale.html').write_text(page.replace('<!--endpoint-->',endpoint))
