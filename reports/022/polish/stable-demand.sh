set -eu
d=$(mktemp -d)
trap 'rm -rf "$d"' EXIT
cp "$PORT"/{siphash,symbol,proj,history,engine}.ml "$d"
cp stable-demand.ml "$d/probe.ml"
(cd "$d"; ocamlopt -I +unix unix.cmxa siphash.ml symbol.ml proj.ml history.ml engine.ml probe.ml -o probe; ./probe) > stable-demand.csv
