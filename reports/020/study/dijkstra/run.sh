#!/bin/bash
set -eu
cd "$(dirname "$0")"
d=$(mktemp -d)
trap 'rm -rf "$d"' EXIT
cp "$ML"/src/{siphash,symbol,proj,history,engine}.ml study.ml "$d"
if [ "${MODREF:-0}" = 1 ]; then sed "/^let run n seed/,$ d" study.ml >"$d/study.ml"; cat modref.ml >>"$d/study.ml"; fi
if [ "${WITNESS:-0}" = 1 ]; then sed "/^let build g/,$ d" study.ml >"$d/study.ml"; cat witness.ml >>"$d/study.ml"; fi
if [ "${VALIDATE:-0}" = 1 ]; then sed "/^let run n seed/,$ d" study.ml >"$d/study.ml"; cat validation.ml >>"$d/study.ml"; fi
(cd "$d"; ocamlopt -o study siphash.ml symbol.ml proj.ml history.ml engine.ml study.ml)
"$d/study" "$@"
