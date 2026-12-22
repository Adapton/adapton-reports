import json
from pathlib import Path

root=Path(__file__).resolve().parent
data=json.loads((root/'runs.json').read_text())
data['ocaml']=json.loads((root/'ocaml-optimized.json').read_text())
assert data['rust'].keys()==data['ocaml'].keys()
page=(root/'template.html').read_text().replace('/*DATA*/',json.dumps(data,separators=(',',':')))
(root.parent/'index.html').write_text(page)
