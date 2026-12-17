"""Read one complete graph at a time from the native Motoko event sink."""
import json, subprocess, sys, tempfile
from pathlib import Path
import wasmtime as wasm

engine = wasm.Engine()
linker = wasm.Linker(engine)
linker.define_wasi()
with tempfile.TemporaryDirectory(dir='bench') as tmp:
    src = Path(tmp)/'Main.mo'
    binary = src.with_suffix('.wasm')
    src.write_text('import B "../Bench";\n'+''.join(f'B.trial({n},{s},{m},{r});\n' for n,s,m,r in map(str.split,sys.stdin)))
    subprocess.run(['moc','-wasi-system-api','-o',binary,src],check=True)
    module = wasm.Module.from_file(engine,binary)
    with wasm.Store(engine) as store:
        config = wasm.WasiConfig()
        out = Path(tmp)/'records'
        config.stdout_file = str(out)
        store.set_wasi(config)
        instance = linker.instantiate(store,module)
        instance.exports(store)['_start'](store)
    keys = dict(E='events',N='nodes',D='edges')
    pending = ''
    for line in out.open():
        if line.startswith('+'):
            pending += line[1:].rstrip('\n')
            continue
        line = pending+line.strip()
        pending = ''
        if line=='start':
            h = {k:[] for k in keys.values()}
        elif line=='stop':
            if h['events']: print(json.dumps(h),flush=True)
        else:
            key,record = line.split(' ',1)
            h[keys[key]].append(json.loads(record))
    assert not pending
