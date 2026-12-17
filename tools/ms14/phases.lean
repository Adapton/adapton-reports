-- Replace everything from measureSort onwards in Crossover.lean.
def step (env : Env) (e : Exp) (st : Adapton.State TreeGraph) : IO (Value × Adapton.State TreeGraph) := do
  match (Adapton.eval 1000000000 env e).run st with
  | .ok res => return res
  | .error msg => throw (IO.userError msg)

def phases (d seed : Nat) : IO Unit := do
  let (whole, expected) := trial d seed 16 true
  let mut st : Adapton.State TreeGraph := {}
  let mut env : Env := []
  let mut expr := whole
  let mut ts := #[← IO.monoNanosNow]
  for _ in [:2^d+1] do
    let .lett x a b := expr | throw (IO.userError "setup")
    let (value,next) ← step env a st
    st := next
    env := (x,value) :: env
    expr := b
  let mut rows := []
  for i in [:17] do
    let .cons a b := expr | throw (IO.userError "output")
    let mut body := a
    let mut scope := env
    if i > 0 then
      let .lett x lhs rhs := a | throw (IO.userError "edit")
      let (value,next) ← step env lhs st
      st := next
      scope := (x,value) :: env
      body := rhs
    ts := ts.push (← IO.monoNanosNow)
    let (row,next) ← step scope body st
    st := next
    ts := ts.push (← IO.monoNanosNow)
    rows := row :: rows
    expr := b
  unless matchesRows (rows.foldl (fun t x => Value.cons x t) Value.nil) expected do
    throw (IO.userError "wrong output")
  let .ok (_,original) := runWith TreeGraph 1000000000 whole | throw (IO.userError "reference")
  unless st.history.json == original.history.json do throw (IO.userError "different history")
  if seed > 10 then
    let times := (ts.toList.zip ts.toList.tail).map fun (a,b) => b-a
    IO.println s!"[{2^d},{seed},{2^d},{times}]"

def main : IO Unit := do
  for d in [5,6,7,8] do
    for seed in [10:16] do phases d seed
