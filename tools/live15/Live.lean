import AdaptonLean

open Adapton Adapton.Exp Adapton.Notation

-- Both strategies run this same stable merge in the object language.
def mergeFn : Exp :=
  rfn "merge" ["a", "b"] <|
    caseList (v "a") (v "b") "x" "xs" <|
      caseList (v "b") (v "a") "y" "ys" <|
        ite (le (v "x") (v "y"))
          (cons (v "x") (ap (v "merge") [v "xs", v "b"]))
          (cons (v "y") (ap (v "merge") [v "a", v "ys"]))

def cellName (i : Nat) := txt s!"x{i}"
def nodeName (i : Nat) := txt s!"t{i}"

abbrev S15 := Adapton.State TreeGraph
def step15 (e : Exp) (st : S15) : IO (Value × S15) := do
  match (Adapton.eval 10000000 [] e).run st with
  | .ok (val, next) => return (val, next)
  | .error msg => throw (IO.userError msg)

def child15 (i : Nat) : Exp :=
  if i >= 8 then get (cellName (i-8)) else force (nodeName i)
def node15 (i : Nat) (tc : Bool) : Exp :=
  let a := child15 (2*i)
  let b := child15 (2*i+1)
  let body := if tc then lett "a" a (lett "b" b (ite (Adapton.Notation.eq (v "a") (v "b")) (v "a") (n 2)))
              else ap mergeFn [a,b]
  put (nodeName i) (thunk body)

def unpack15 : Value → List Nat
  | .nat x => [x]
  | .cons (.nat x) rest => x :: unpack15 rest
  | _ => []

def main (args : List String) : IO Unit := do
  let tc := args == ["type"]
  let mut state : S15 := {open_ := []}
  let input := fun i => if tc then n i else cons (n i) nil
  let mut xs := (Array.range 8).map (fun i => if tc then 0 else i+10)
  for i in [:8] do
    let (_,next) ← step15 (put (cellName i) (input xs[i]!)) state
    state := next
  for i in [:7] do
    let (_,next) ← step15 (node15 (7-i) tc) state
    state := next
  for i in [:10001] do
    let p := ((i-1)/2)%8
    let val := if i%2==1 then 1 else if tc then 0 else 10+p
    xs := xs.set! p val
    let start ← IO.monoNanosNow
    if i>0 then
      let (_,next) ← step15 (poke (cellName p) (input val)) state
      state := next
    let (got,next) ← step15 (force (nodeName 1)) state
    let stop ← IO.monoNanosNow
    state := next
    let want := if tc then [if xs.all (· == xs[0]!) then xs[0]! else 2] else xs.toList.mergeSort
    unless unpack15 got == want do throw (IO.userError s!"wrong result {i}")
    if i>0 then IO.println s!"T {stop-start}"
    if [0,1,10,100,1000,10000].contains i then
      let status ← IO.FS.readFile "/proc/self/status"
      let line := (status.splitOn "VmRSS:")[1]!
      let kb := ((line.splitOn "kB")[0]!.trimAscii.toString).toNat!
      let top := state.g.edges.toList.countP (fun x => x.2.source.isNone)
      unless top == 0 do throw (IO.userError "Here edge")
      IO.println s!"C {i} {state.g.nodes.size} {state.g.edges.size-top} {top} {kb*1024} -1 -1"
