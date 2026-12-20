#!/bin/bash
set -eu
cd "$(dirname "$0")"
d=$(mktemp -d)
trap 'rm -rf "$d"' EXIT
# Share build, timing and counter instrumentation with the original trace.
sed '/^if \[ "\${1:-}" = smoke/,$d' rolling.sh >"$d/build"
source "$d/build"
sed "/^let fresh /,\$d" driver.ml >"$d/driver.ml"
{
 sed '/^let kind=/,$d' rolling.ml
 cat sweep.ml
 sed -n '/^let kind=/,/^let ()=L.iter/{ /^let ()=L.iter/!p; }' rolling.ml |
 sed -e 's/Array.make 10136/Array.make (10136+peak)/' \
     -e 's/x\*100000+y/(x,y)/' \
     -e 's/let tag=Printf/let tag=string_of_int peak^","^Printf/' \
     -e 's/mod 49000/mod width/;s/mod 47000/mod height/' \
     -e 's/step\*1237/step*31237/;s/step\*1979/step*51979/'
 echo 'let ()=L.iter(fun seed->let inputs=expanded seed in'
 sed -n '/^ L.iter(fun k->for rep/,$p' rolling.ml
} >>"$d/driver.ml"
compile
peaks=(5 9 17 33 65 129 257 513 1025)
run_mode(){
 for p in "${peaks[@]}";do
  echo "$1 $p" >&2
  "$d/bench" "$1" "$p"
 done >"sweep-$1.csv"
}
run_mode time
sed -n '/^cp "\$d\/base"/,/^compile$/p' rolling.sh >"$d/counters"
source "$d/counters"
run_mode count
run_mode check
