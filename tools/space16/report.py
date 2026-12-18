from pathlib import Path
import json
here=Path(__file__).resolve().parent
reports=here.parents[1]/'reports'
data=json.loads((here/'data.json').read_text())
for scenario in range(3):
    for w in (1,8,32):
        entry=data[f'{scenario}-{w}']
        assert len(entry['sha256'])==64 and entry['records']>0
        for policy in ['deferred','immediate','batch']:
            rows=entry[policy]
            assert [r[0] for r in rows]==[0,1,8,32,128,512]
            for n,live,dead,allocated in rows:
                assert live==w*3 and allocated>0
                if policy=='immediate':assert dead==0
                if policy=='batch':assert dead<=7*(w+4)+live
                if policy=='deferred' and n:assert dead==w*(2*n+1 if scenario==2 else n+2)
css=(reports/'014/index.html').read_text().split('<style>')[1].split('@media print')[0]
page=(here/'body.html').read_text().replace('BASE_STYLE',css).replace('RAW_DATA',json.dumps(data,separators=(',',':')))
out=reports/'016'
out.mkdir(exist_ok=True)
(out/'index.html').write_text(page)
