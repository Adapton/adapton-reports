set -eu
test "$2" = deep && test -z "${ALL97:-}" || exit 2
export SIZE=$1 SHAPES=$2 COUNT=$3 LEVEL=0 FAST_FAIL=1 MODES=Ordinary TRIALS=1
export REPEATS=$((12*(1-COUNT)))
bash cross/refresh97.sh "$((1280+SIZE))" "97-$SHAPES-$COUNT-$4"
