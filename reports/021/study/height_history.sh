#!/bin/bash
set -eu
cd "$(dirname "$0")"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
export MODE=history CASES=jump EDITS=2
LEVELS=-1 bash heights.sh 32 >"$tmp/old.json"
cmp large-example.json "$tmp/old.json"
LEVELS=5 bash heights.sh 32 >"$tmp/current.json"
if [ "${1:-}" = capture ];then cat "$tmp/current.json";else cmp height-example.json "$tmp/current.json";fi
