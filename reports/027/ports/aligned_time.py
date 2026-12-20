"""Time the aligned call placement in isolation, with the original publication."""
from pathlib import Path
import os
root=Path(os.getenv('BIN','.')).resolve()
s=Path('compare.py').read_text()
s=s[:s.index('for row in rows:')]
s=s.replace("['ml','rs','shared','mlFresh','rsFresh']","['rs','aligned','rsFresh']").replace('offset=(seed+rep)%5','offset=(seed+rep)%3').replace("root/('shared' if c=='shared' else 'timing')","root/('build/target/release/aligned' if c=='aligned' else 'timing')").replace("compare.json","aligned-time.json")
exec(s)
