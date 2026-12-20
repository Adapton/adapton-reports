#!/bin/bash
# Control for materialization before the memo lookup. Counters only.
set -eu
cd "$(dirname "$0")"
source <(sed '/^compile$/,$d' handles.sh)
sed -i -e 's/let materialize (head,b,nil,le) =/let sort_leaf env head b =/' \
 -e '/^ T.leaf_sort /,/^ memo (Symbol.call/c\ LT.sort_leaf env head a' "$d/handles.ml"
source <(sed -n '/^compile$/,$p' handles.sh |sed 's/in time count check/in count/;s/handles-\$mode/early-$mode/')
python3 - <<'PY'
import csv
def direct(path):
 return [r for r in csv.reader(open(path)) if r[3]=='direct' and r[4]!='0']
old,new=map(direct,['early-count.csv','handles-count.csv'])
assert len(old)==len(new)==8832 and all(x[:14]==y[:14] and x[16:]==y[16:] for x,y in zip(old,new))
print(sum(x[14]!=y[14]for x,y in zip(old,new)),*[sum(int(x[14])for x in a)for a in [old,new]])
PY
