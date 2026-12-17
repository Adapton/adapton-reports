"""Time WASI execution between paired Motoko markers, excluding compilation."""
import subprocess, sys, tempfile, time
from pathlib import Path
import wasmtime as wasm

engine = wasm.Engine()
linker = wasm.Linker(engine)
linker.define_wasi()
cases = [tuple(map(int, line.split())) for line in sys.stdin]
for offset in range(0, len(cases), 6):
    batch = cases[offset:offset+6]
    with tempfile.TemporaryDirectory(dir="bench") as tmp:
        src = Path(tmp)/"Main.mo"
        binary = src.with_suffix(".wasm")
        src.write_text('import B "../Bench";\n' + ''.join(
            f'B.trial({n},{seed},{m},{rot});\n' for n,seed,m,rot in batch))
        subprocess.run(["moc","-wasi-system-api","-o",binary,src],check=True)
        module = wasm.Module.from_file(engine,binary)
    markers = []
    def output(data):
        now = time.perf_counter_ns()
        for line in data.splitlines():
            if line:
                markers.append((line,now))
        return len(data)
    with wasm.Store(engine) as store:
        config = wasm.WasiConfig()
        config.stdout_custom = output
        config.inherit_stderr()
        store.set_wasi(config)
        instance = linker.instantiate(store,module)
        instance.exports(store)["_start"](store)
    assert [line for line,t in markers if line!=b"M"]==[b"start",b"stop"]*4*len(batch)
    ts=[]
    for line,t in markers:
        if line==b"M": ts.append(t)
        if line==b"stop" and ts:
            print("M",*ts)
            ts=[]
