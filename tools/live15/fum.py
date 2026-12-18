"""Generate a Fumola workload. Time runs store debug lines, space runs never do."""
import sys,subprocess,os
from pathlib import Path
k,n,mode=sys.argv[1:]
tc=k=='type'
s='''import A "fumola/system/adapton";
do {
  A.reset();
  func merge(a : [Nat],b : [Nat],i : Nat,j : Nat,r : [Nat]) : [Nat] {
    if (i == a.size() and j == b.size()) r
    else if (j == b.size() or (i < a.size() and a[i] <= b[j]))
      merge(a,b,i+1,j,prim "arrayPushBack" (r,a[i]))
    else merge(a,b,i,j+1,prim "arrayPushBack" (r,b[j]))
  };
  func combine(a : [Nat], b : [Nat]) : [Nat] { '''+('if (a == b) a else [2]' if tc else 'merge(a,b,0,0,[])')+' };\n'
initial=[0 if tc else i+10 for i in range(8)]
for i,v in enumerate(initial):s+=f'  let x{i} = `x{i} := [{v}];\n'
def read(i):return f'@ x{i-8}' if i>=8 else f'force t{i}'
for i in range(7,0,-1):
    s+=f'  let t{i} = `t{i} := thunk {{ combine({read(2*i)}, {read(2*i+1)}) }};\n'
base=str([0] if tc else initial)
s+='  assert ((force t1) == '+base+');\n'
s+='  var i = 0; while (i < '+n+') { let p = (i / 2) % 8; let changed = i % 2 == 0;\n'
s+='  let v = if (changed) [1] else ['+('0' if tc else '10+p')+'];\n'
if mode=='time':s+='A.timeBegin("step");\n'
s+=' else '.join('if (p == '+str(i)+') { let _ = x'+str(i)+' := v }' for i in range(8))+' else { assert false };\n'
s+='  let result = force t1;\n'
if mode=='time':s+='prim "print" ("T " # debug_show (A.timeEnd("step")));\n'
s+='  let want = if (changed) '+('[2]' if tc else ' else '.join('if (p == '+str(i)+') '+str([1]+initial[:i]+initial[i+1:]) for i in range(7))+' else '+str([1]+initial[:7]))+' else '+base+'; assert (result == want); i += 1 };\n () }'
paths=sorted(str(p) for p in Path('fumola').rglob('*.fumola'))
os.environ['FUMOLA_PERF']='1'
os.execv('target/release/fumola-eval',['fumola-eval','eval',s,'-i',*paths])
