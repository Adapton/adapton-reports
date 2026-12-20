#!/bin/bash
set -eu
cd "$(dirname "$0")"
d=$(mktemp -d)
trap 'rm -rf "$d"' EXIT
export MODE=history SEEDS=12345 EDITS=2
for shape in gaussian disk circle; do
 for r in 1 2; do CASES=$shape bash cloud.sh 32 >"$d/$shape$r";done
 cmp "$d/${shape}1" "$d/${shape}2"
 sha256sum <"$d/${shape}1"
done
