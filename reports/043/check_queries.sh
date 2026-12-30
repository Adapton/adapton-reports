#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
printf 'Quote 125\n' > "$work/expected"
if [[ ${1:-both} != ocaml ]]; then
  mkdir -p "$work/salsa/src"
  cp quote_salsa.rs "$work/salsa/src/main.rs"
  cat > "$work/salsa/Cargo.toml" <<'EOF'
[package]
name = "quote-salsa"
version = "0.1.0"
edition = "2021"
[dependencies]
salsa = "=0.29.0"
EOF
  (cd "$work/salsa" && cargo run) > "$work/rust"
  diff -u "$work/expected" "$work/rust"
  echo "Salsa passed"
fi
if [[ ${1:-both} != rust ]]; then
  git init -q "$work/incr"
  git -C "$work/incr" fetch -q --depth 1 https://github.com/igarnier/incr-db.git 051f3453510d56d548263f3527e4c76e0e9247f2
  git -C "$work/incr" checkout -q --detach FETCH_HEAD
  mkdir "$work/incr/report043"
  cp quote_incr_db.ml "$work/incr/report043/"
  echo '(executable (name quote_incr_db) (libraries incr_db))' > "$work/incr/report043/dune"
  (cd "$work/incr" && dune exec ./report043/quote_incr_db.exe) > "$work/ocaml"
  diff -u "$work/expected" "$work/ocaml"
  echo "incr_db passed"
fi
