"""Generate untimed drivers from either benchmark revision. Emit one history per demand setting."""
from pathlib import Path
import sys

def logged(k,s):
    edits = {
    'ml':[('set_mode Timing','set_mode History'),
          ('  observe edits (fun (i,x) -> put', '  let rows = observe edits (fun (i,x) -> put'),
          ('(fun () -> force root)','''(fun () -> force root) in
  print_endline (String.concat "" (String.split_on_char '\\n' (History.to_json (history ()))));
  rows''')],
    'hs':[('let (rows,h) = run','case run'), ('if historyMode then evaluate (length h) >> pure rows else pure rows','  of (rows,h) -> Control.DeepSeq.force rows `seq` (putStrLn h >> pure rows)'),('putStr (show t ++ " ")','pure ()')],
    'swift':[('import Adapton','import Adapton\nimport Foundation'),('let g = Engine()', 'let g = Engine(history: true)'),('  return rows','  print(String(decoding: try! g.history(), as: UTF8.self))\n  return rows')],
    'scala':[('val g = Engine()','val g = Engine(true)'),('    first +: edits.map','    val result = first +: edits.map'),('  def plain','    println(g.history)\n    result\n\n  def plain')],
    'rkt':[('(call-with-adapton (lambda () (run xs edits cap)))','(call-with-adapton (lambda () (begin0 (run xs edits cap) (write-history) (newline))) #:history? #t)')],
    'jl':[('using Adapton','using Adapton, JSON'),('g = Engine()','g = Engine(history=true)'),('    rows\nend','    println(JSON.json(history(g)))\n    rows\nend')],
    'ex':[('with_graph(fn g ->','with_graph([history: true], fn g ->'),('      [\n        first','      result = [\n        first'),('      ]\n    end)','      ]\n      IO.puts(JSON.encode_to_iodata!(history(g)))\n      result\n    end)')],
    'lean':[('| .ok (value, _) =>','| .ok (value, state) =>'),('    return elapsed','    if dcg then IO.println (state.history.json.replace "\\n" "")\n    return elapsed'),('for seed in [10:16]','for seed in [11:16]'),('let steps := [0, 1, 2, 4, 8, 16]','let steps := [16]')],
    'mo':[('import A','import C "../tests/Common";\nimport A'),('func _ = "",null','func _ = "",?C.emit')]
    }
    for old,new in edits[k]:
        assert old in s, (k,old)
        s=s.replace(old,new,1)
    return s

if __name__=='__main__':
    k,src,dest = sys.argv[1:]
    path = Path(dest)
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(logged(k,Path(src).read_text()))
