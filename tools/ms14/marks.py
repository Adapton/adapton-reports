"""Generate profiling drivers in disposable checkouts. Sample at setup, force and put boundaries."""
from pathlib import Path
import sys
k,path=sys.argv[1:]
path=Path(path)
s=path.read_text()
def edit(a,b):
    global s
    assert a in s,a
    s=s.replace(a,b,1)
if k=='swift':
    edit('  let g = Engine()', '''  var ts = [UInt64]()
  ts.reserveCapacity(35)
  func mark(){ ts.append(DispatchTime.now().uptimeNanoseconds) }
  mark()
  let g = Engine()''')
    edit('  var rows = [g.force(root)]','  mark(); var rows = [g.force(root)]; mark()')
    edit('    rows.append(g.force(root))','    mark(); rows.append(g.force(root)); mark()')
    edit('  return rows','  print("M",ts.map { String($0) }.joined(separator:" "))\n  return rows')
elif k=='py':
    edit('    g = Engine()', '''    ts = []
    def mark(): ts.append(perf_counter_ns())
    mark()
    g = Engine()''')
    edit('    rows = [g.force(root)]','    mark(); rows = [g.force(root)]; mark()')
    edit('        rows.append(g.force(root))','        mark(); rows.append(g.force(root)); mark()')
    edit('    return rows','    print("M",*ts)\n    return rows')
elif k=='ts':
    edit('  const g = new Engine();','  const ts=[],mark=()=>ts.push(process.hrtime.bigint()); mark(); const g = new Engine();')
    edit('), rows=[g.force(root)];','); mark(); const rows=[g.force(root)]; mark();')
    edit('    rows.push(g.force(root));','    mark(); rows.push(g.force(root)); mark();')
    edit('  return rows;', '  console.log("M "+ts.join(" ")); return rows;')
elif k=='ml':
    edit('open Adapton', 'open Adapton\nexternal clock_ns : unit -> int = "clock_ns"')
    edit('  set_mode Timing;', '''  let ts = ref [] in
  let mark () = ts := clock_ns () :: !ts in
  mark ();
  set_mode Timing;''')
    edit('  observe edits (fun (i,x) -> put cells.(i) x) (fun () -> force root)', '''  mark ();
  let rows = observe edits (fun (i,x) -> put cells.(i) x; mark ()) (fun () -> let v = force root in mark (); v) in
  print_string "M"; Stdlib.List.iter (fun t -> Printf.printf " %d" t) (Stdlib.List.rev !ts); print_newline (); rows''')
elif k=='jl':
    edit('    g = Engine()', '    ts = UInt64[]; sizehint!(ts,35); push!(ts,time_ns()); g = Engine()')
    edit('    rows = [force!(g,root)]','    push!(ts,time_ns()); rows = [force!(g,root)]; push!(ts,time_ns())')
    edit('        push!(rows,force!(g,root))','        push!(ts,time_ns()); push!(rows,force!(g,root)); push!(ts,time_ns())')
    edit('    rows\nend','    println("M ",join(ts," "))\n    rows\nend')
elif k=='scala':
    edit('    val g = Engine()', '''    val ts=scala.collection.mutable.ArrayBuffer.empty[Long]
    def mark(): Unit = { ts += System.nanoTime(); () }
    mark()
    val g = Engine()''')
    edit('    val first = g.force(root)','    mark(); val first = g.force(root); mark()')
    edit('    first +: edits.map','    val rows = first +: edits.map')
    edit('      g.force(root)\n    }','      mark(); val v=g.force(root); mark(); v\n    }\n    println("M "+ts.mkString(" "))\n    rows')
elif k=='ex':
    edit('    with_graph(fn g ->','''    Process.put(:ts, [])
    mark = fn -> Process.put(:ts,[System.monotonic_time(:nanosecond) | Process.get(:ts)]) end
    mark.()
    with_graph(fn g ->''')
    edit('      first = force(g, root)','      mark.(); first = force(g, root); mark.()')
    edit('      [\n        first','      rows = [\n        first')
    edit('            force(g, root)','            mark.(); v = force(g, root); mark.(); v')
    edit('      ]\n    end)','      ]\n      IO.puts("M " <> Enum.join(Enum.reverse(Process.get(:ts)), " "))\n      rows\n    end)')
elif k=='rkt':
    edit('  (define cells','''  (define ts null)
  (define (mark) (set! ts (cons (inexact->exact (round (* 1e6 (current-inexact-monotonic-milliseconds)))) ts)))
  (mark)
  (define cells''')
    edit('  (cons (force root)','  (mark)\n  (begin0 (cons (begin0 (force root) (mark))')
    edit('          (force root))))','          (mark) (begin0 (force root) (mark))))\n    (displayln (string-append "M " (string-join (map number->string (reverse ts)))))))')
elif k=='mo':
    edit('    let g = A.Engine','    P.debugPrint("M"); let g = A.Engine')
    edit('    let root = build(1,0,xs.size());','    let root = build(1,0,xs.size());')
    edit('      g.force(root)','      P.debugPrint("M"); let v = g.force(root); P.debugPrint("M"); v')
elif k=='hs':
    edit('import System.Mem', 'import System.IO.Unsafe (unsafePerformIO)\nimport Data.IORef\nimport System.Mem')
    edit('type Block =', '''{-# NOINLINE times #-}
times :: IORef [Integer]
times = unsafePerformIO (newIORef [])
{-# NOINLINE stamp #-}
stamp :: a -> ()
stamp x = x `seq` unsafePerformIO (do t <- getMonotonicTimeNSec; modifyIORef' times (toInteger t:))
type Block =''')
    edit("let observe = do","let observe tag = do")
    edit("first <- observe","first <- observe (-1::Int)")
    edit("xs >> observe","xs >> observe i")
    edit('        row <- A.force root','        row <- stamp tag `seq` A.force root')
    edit('evaluateRow row = Control.DeepSeq.force row `seq` pure row','evaluateRow row = stamp (Control.DeepSeq.force row) `seq` pure row')
    edit('        let (rows,h)', '        writeIORef times []\n        t0 <- getMonotonicTimeNSec\n        let (rows,h)')
    edit('        if historyMode then evaluate (length h) >> pure rows else pure rows','''        _ <- evaluate (Control.DeepSeq.force rows)
        ts <- readIORef times
        putStrLn ("M " ++ unwords (map show (toInteger t0:reverse ts)))
        pure rows''')
else: raise ValueError(k)
path.write_text(s)
