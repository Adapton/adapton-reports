"""Import long-session prefix measurements from the implementation repositories."""
import csv
import gzip
import io
import json
import subprocess
from collections import defaultdict
from pathlib import Path
from statistics import median

here = Path(__file__).resolve().parent
study = here.parent/'042'
pins = {'rs':'c9f32bf76221cd849e8bfab38d9496b0ec3d7bbc','ml':'36f8f8f752480fb75e6bcc1ecb07749f73fa461e'}
widths = (256,1024,4096)
checkpoints = (0,1,2,4,8,16,32,64,128,256,512,1024)


def summarize(raw):
    sums = defaultdict(list)
    answers = {}
    with gzip.open(io.BytesIO(raw),'rt') as f:
        for r in csv.DictReader(f):
            d,w,seed,t = [int(r[k]) for k in ('blocks','width','seed','step')]
            curve = sums[d,w,r['mode'],seed]
            assert t==len(curve)
            curve.append(int(r['ns'])+(curve[-1] if t else 0))
            assert answers.setdefault((d,seed,t),r['answer'])==r['answer']
    assert len(sums)==260 and all(len(row)==1025 for row in sums.values())
    def series(d,w,mode):
        return list(zip(*(sums[d,w,mode,i] for i in range(5))))
    result = {}
    for d in (1,16,128,256):
        fresh = list(map(median,series(d,0,'fresh')))
        items = {}
        for w in widths:
            a = series(d,w,'adapter')
            b = series(d,w,'region')
            hand = series(d,w,'buffered')
            def lead(baseline):
                t = 1+max((i for i in range(1025) if median(a[i])>=baseline[i]),default=-1)
                return t if t<=1024 else '—'
            items[w] = dict(fresh=lead(fresh),region=lead(list(map(median,b))),samples={})
            for t in checkpoints:
                ratios = [x/y for x,y in zip(b[t],a[t])]
                items[w]['samples'][t] = [median(a[t]),median(b[t]),median(hand[t]),
                                         median(ratios),sum(x>1 for x in ratios)]
        result[d] = items
    return result,answers


def insert(page,checkouts):
    data = {}
    figures = []
    reference = None
    for port,language in [('rs','Rust'),('ml','OCaml')]:
        def source(suffix):
            return subprocess.check_output(['git','-C',checkouts[port],'show',
                pins[port]+':docs/anderson/blocks/session'+suffix])
        data[port],answers = summarize(source('.csv.gz'))
        if reference is not None:
            assert reference==answers
        reference = answers
        for plot,description in [
            ('gain','Each cell gives a paired median and the number of histories in which the API finished sooner. Compare widths within each group.'),
            ('crossover','Fresh scans the full input. Region publishes every write. API and Hand publish once per touched block. Overlapping curves can hide small differences.')]:
            key=f'{port}-session-{plot}'
            (here/(key+'.png')).write_bytes(source('-'+plot+'.png'))
            figures.append(f'<figure id="{key}"><a href="{key}.png"><img loading="lazy" src="{key}.png" alt="{language} session {plot}"></a><figcaption><b>{language}</b> · {description}</figcaption></figure>')
    body=(study/'session.inc').read_text().replace('SESSION_FIGURES','\n'.join(figures))
    for port,rev in pins.items():
        body=body.replace('SESSION_'+port,f'https://github.com/Adapton/adapton-{port}/blob/{rev}/docs/anderson/blocks')
    return page.replace('LONG_SESSION',body.replace('SESSION_DATA',json.dumps(data,separators=(',',':'))))
