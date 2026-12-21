# Capture exactly one paired edit. Run separately after the sweep.
set -eu
d=$(mktemp -d)
trap 'rm -rf "$d"' EXIT
cp "$PORT"/{siphash,symbol,proj,history,engine}.ml "$d"
sed -i '/^let set_signaled/i let signals=ref 0' "$d/engine.ml"
sed -e '/^  set_mode /c\  set_mode History;' \
 -e 's/for i=0 to 32 do/for i=0 to 2 do/' \
 -e '/^    let start=/i\    time_begin (string_of_int i);' \
 -e '/^    elapsed:=/i\    time_end (string_of_int i);' \
 -e 's/Printf.printf/Printf.eprintf/' closure.ml > "$d/probe.ml"
echo 'let () = print_endline (History.to_json (history ()))' >> "$d/probe.ml"
(cd "$d"; ocamlopt -I +unix unix.cmxa siphash.ml symbol.ml proj.ml history.ml engine.ml probe.ml -o probe)
"$d/probe" "$1" "$2" "$3" "$4" check
