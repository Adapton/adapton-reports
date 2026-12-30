#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
checkout() {
  git init -q "$work/$1"
  git -C "$work/$1" fetch -q --depth 1 "https://github.com/Adapton/adapton-$1.git" "$2"
  git -C "$work/$1" checkout -q --detach FETCH_HEAD
}
mkdir "$work/jsi-project"
cp quote_jsi.ml "$work/jsi-project/"
echo '(lang dune 3.11)' > "$work/jsi-project/dune-project"
echo '(executable (name quote_jsi) (libraries incremental))' > "$work/jsi-project/dune"
(cd "$work/jsi-project" && dune exec ./quote_jsi.exe) > "$work/jsi"
mkdir -p "$work/jsi-rust/src"
cp quote_jsi.rs "$work/jsi-rust/src/main.rs"
cat > "$work/jsi-rust/Cargo.toml" <<'EOF'
[package]
name = "quote-jsi"
version = "0.1.0"
edition = "2021"
[dependencies]
incremental = "=0.2.8"
EOF
(cd "$work/jsi-rust" && cargo run) > "$work/jsi-rust.out"
checkout ml 7195654d8a4b63ea9f21136a6f2f0a82635a90c5
checkout rs 87035f5af03e168ed39da31ecbcff6c6ffb53f88
mkdir -p "$work/ml/report043" "$work/rs/examples"
cp quote.ml "$work/ml/report043/"
cp quote.rs "$work/rs/examples/report043.rs"
echo '(executable (name quote) (libraries adapton))' > "$work/ml/report043/dune"
(cd "$work/ml" && dune exec ./report043/quote.exe) > "$work/ocaml"
(cd "$work/rs" && cargo run --example report043) > "$work/rust"
printf 'Quote 125\n' > "$work/expected"
for lang in jsi jsi-rust.out ocaml rust; do
  diff -u "$work/expected" "$work/$lang"
  echo "$lang passed"
done
