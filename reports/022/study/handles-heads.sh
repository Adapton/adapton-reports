#!/bin/bash
set -eu
cd "$(dirname "$0")"
source <(sed '/^compile$/,$d' handles.sh)
sed -i -e '/^ let edits=Array.init 128/,/p,R.int rng/c\ let edits=Array.of_list(Stdlib.List.filter_map (fun (p,(s,x))->\n  if LT.boundary k s then Some(p,if x<n*137/2 then n*137-1 else 0)else None)\n  (Array.to_list(Array.mapi(fun i item->i,item)raw)))in' \
 -e 's/Array.make 129/Array.make (1+Array.length edits)/;s/for i=0 to 128/for i=0 to Array.length edits/' \
 -e '/^ let cases=/,$d' "$d/handles.ml"
echo ' Stdlib.List.iter(fun k->trial mode "direct" n k seed 1)[8;9;10]' >>"$d/handles.ml"
source <(sed -n '/^compile$/,$p' handles.sh |sed 's/in time count check/in count check/;s/handles-\$mode/heads-$mode/')
