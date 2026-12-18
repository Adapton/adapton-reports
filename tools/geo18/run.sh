#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
d=$(mktemp -d)
trap 'rm -rf "$d"' EXIT
mkdir "$d/src"
cp "$1"/src/*.ml "$d/src/"
echo '(lang dune 3.0)' > "$d/dune-project"
echo '(library (name adapton))' > "$d/src/dune"
echo '(executable (name bench) (libraries adapton))' > "$d/dune"
cp geo.ml bench.ml "$d"
cd "$d"
dune build --profile release bench.exe
_build/default/bench.exe "${2:-original}"
