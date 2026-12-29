set -eu
export SIZE=$1 FOCUS=$2 REAL=$3 COUNT=$4 LEVEL=0 FAST_FAIL=1 MODES=Ordinary TRIALS=1 SHAPES=deep
test "$FOCUS" -ge 3 && test "$FOCUS" -lt "$((SIZE-1))" || exit 1
export REPEATS=$((10*(1-COUNT)))
bash cross/pos97.sh "$((1280+SIZE))" "pos-$FOCUS-$REAL-$COUNT-$5"
