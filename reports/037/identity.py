"""Check complete paired Chrome traces. Give one unpacked artifact directory per size."""
import json
import sys
from pathlib import Path
from statistics import mean

def summarize(folder):
    data = list(map(json.loads, (Path(folder)/'rows.jsonl').read_text().splitlines()))
    assert data
    n = int(data[0]['name'].removeprefix('chain'))
    modes = {'DefStatics':'DefStatics','Standing-ReuseSlotsCutTail':'Structural',
             'Standing-ReuseSlotsCutTailIdentity':'Identity'}
    sessions = {(modes[s['policy']], s['trial']):s for s in data}
    trials = [0,1]
    assert len(sessions) == len(data) == len(trials)*len(modes)
    signature = None
    summary = {}
    for mode in modes.values():
        for trial in trials:
            s = sessions[mode,trial]
            assert s['name'] == 'chain'+str(n)
            rows = s['rows']
            trace = (s['original'],[(r['sha'],r['keys'],r['kind'],r['diag']) for r in rows])
            if signature is None:
                signature = trace
            assert signature == trace, (folder,mode,trial)
            kinds = [k for loc in ('last','first') for k in (loc,loc,loc+' undo',loc+' redo',loc)]
            if n == 400:
                kinds += ['invalid','recover']
            assert [r['kind'] for r in rows] == kinds
            for r in rows:
                assert int(mode=='DefStatics') in r['paths']
                assert r['refreshes']==1 and r['checks']
                if trial==0 and mode!='DefStatics':
                    assert set(r['audit'])=={'1','2'}
                    for lane,a in r['audit'].items():
                        assert a['n']==a['expected']==sum(r['diag'][2:] if lane=='1' else r['diag'][:2])
                        assert a['diag']['ok'] and a['elab']['ok'], (folder,mode,r['kind'],lane,a)
                        assert a['root']==16, 'expected an elaborated let'
            if mode=='Identity':
                for index,r in enumerate(rows):
                    stats = r['identity']
                    expected = 2 if index>=6 else 0
                    assert stats.get('key',0)==expected
                    assert stats['identity']==0 and stats['fallback']==2-expected
                    if expected:
                        assert stats['shared']==stats['parent']==stats['preserved']==1
                    if index>=10:
                        assert not r['tails'] and not r['cuts']
                    if 5<=index<10:
                        assert r['tails']==r['cuts']==2
        measured = sessions[mode,trials[-1]]
        result = {'heap_mib':round(measured['after']['MiB'],2)}
        for name in ('first','last','history','shared'):
            group = [r for r in measured['rows'][:10] if
                     (r['kind']==name if name!='history' else ' ' in r['kind'])]
            if name=='shared':
                group=measured['rows'][6:10]
            result[name] = {
                'statics_ms':round(mean(sum(r['checks']) for r in group),2),
                'frame_ms':round(mean(r['settled'] for r in group),2),
                'frame_samples_ms':[round(r['settled'],2) for r in group],
                'samples_ms':[round(sum(r['checks']),2) for r in group],
                'evaluations':[r['evaluated'] for r in group],
                'replays':[r['reuses'] for r in group],
                'cutoffs':[r['cuts'] for r in group],
                'identity_counters':[r['identity'] for r in group],
                'suffix_hits':[r['tails'] for r in group]}
        summary[mode] = result
    return n,dict(timing_pass=trials[-1],modes=summary,comparisons=2*(len(modes)-1)*len(rows),
                  diagnostic_counts=[r['diag'] for r in rows],
                  audit=[dict(mode=m,kind=r['kind'],source_sha256=r['sha'],cells=r['audit'],identity=r['identity'])
                         for m in modes.values() if m!='DefStatics' for r in sessions[m,0]['rows']])
if __name__=='__main__':
    folders=[s for s in sys.argv[1:] if not s.startswith('--')]
    print(json.dumps(dict(sorted(summarize(f) for f in folders)),indent=2))
