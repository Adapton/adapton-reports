"""Embed both merge functions in one process. Alternate first place for identical inputs."""
from pathlib import Path
import subprocess,sys,tempfile
here=Path(__file__).resolve().parent
a,b=[Path(p).read_text() for p in sys.argv[1:]]
def part(s):
    return s[s.index('func merge'):s.index('func plain')]
s=a.split('func plain')[0]+part(b).replace('merge(', 'copyMerge(').replace('func run(', 'func runCopy(')+'func plain'+a.split('func plain')[1]
s=s.split('  var rows = Array')[0]+'''  let fresh = plain(xs,edits)
  for j in 1...3 {
    let cap = caps[j]
    let expected = fresh.map { Array($0.prefix(cap)) }
    for i in 0...8 {
      let order = (i + args[1] + j) % 2
      var times = [UInt64](repeating:0,count:2)
      for v in [order,1-order] {
        let start = DispatchTime.now().uptimeNanoseconds
        let rows = v == 0 ? run(xs,edits,cap) : runCopy(xs,edits,cap)
        times[v] = DispatchTime.now().uptimeNanoseconds - start
        precondition(rows == expected)
      }
      if i > 0 { print(n,args[1],cap,i,order,times[0],times[1],separator:",") }
    }
  }
}
'''
with tempfile.TemporaryDirectory() as d:
    src=Path(d)/'main.swift'
    src.write_text(s)
    exe=Path(d)/'both'
    subprocess.run(['swiftc','-O','-I','.',src,'engine.o','-o',exe],check=True)
    data=''.join(f'{n} {s} 16 0\n' for n in [4096,8192,16384,32768] for s in range(11,16))
    text=subprocess.check_output([exe],input=data,text=True)
    assert len(text.splitlines())==480
    (here/'raw/swift-same.csv').write_text('size,seed,cap,pair,first,before,after\n'+text)
