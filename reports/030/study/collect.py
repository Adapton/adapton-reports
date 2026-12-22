"""Read the DATA lines from the paired jobs, fail closed on missing observations."""
import json,sys
from pathlib import Path
from plans import cases

root=Path(__file__).resolve().parent
out={}
for lang,peer,log in zip(('rust','ocaml'),('salsa','incremental'),sys.argv[1:],strict=True):
    series={}
    for line in Path(log).read_text().splitlines():
        if 'DATA [' in line:
            name,method,rows=json.loads(line.split('DATA ',1)[1])
            if method in series.setdefault(name,{}):
                raise ValueError('duplicate '+method)
            series[name][method]=rows
    for name,plan,expected in cases():
        if set(series[name])!={'fresh','adapton',peer}:
            raise ValueError(name)
        for rows in series[name].values():
            assert len(rows)==21 and all(len(r)==len(expected) and min(r)>=0 for r in rows)
        assert len(plan.steps)==len(expected)
    out[lang]=series
(root/'runs.json').write_text(json.dumps(out,separators=(',',':'))+'\n')
