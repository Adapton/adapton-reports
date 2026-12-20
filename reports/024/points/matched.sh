#!/bin/bash
set -eu
cd "$(dirname "$0")"
# Same compilation as guard.sh. Each block contains all three treatments.
setup=$(mktemp)
sed -e '/^for rep in/,$d' -e 's/for kind in base guard/for kind in base guard fused/' \
 -e 's/if \[ "$kind" = guard \];then/if [ "$kind" != base ];then/' \
 -e '/^ fi$/a\ if [ "$kind" = fused ];then sed -i "/^let build tree=/r fuse.ml" "$dir/index.ml";fi' guard.sh >"$setup"
source "$setup"
rm "$setup"
orders=('base guard fused' 'fused guard base' 'guard fused base' 'base fused guard' 'fused base guard' 'guard base fused')
measure(){
 for ((i=0;i<$2;i++));do
  for kind in ${orders[i%6]};do
   "$work/$kind/bench" "$1" "$((i+1))"|sed "s/^/$kind,/"
  done
 done >"matched-$1.csv"
}
measure cold 18
measure time 6
