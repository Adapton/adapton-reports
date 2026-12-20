#!/bin/bash
set -eu
cd "$(dirname "$0")"
# Repeat guard.sh with a guarded control and a guarded, fused challenger.
sed -e 's/if \[ "$kind" = guard \];then/if true;then/' \
 -e '/^ fi$/a\ if [ "$kind" = guard ];then sed -i "/^let build tree=/r fuse.ml" "$dir/index.ml";fi' \
 -e 's/guard-/fusion-/g' \
 guard.sh | bash
