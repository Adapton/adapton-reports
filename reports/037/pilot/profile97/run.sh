set -eu
ulimit -S -s 32768
export SIZE=5 SHAPES=deep COUNT=0 LEVEL=0 FAST_FAIL=1 MODES=Ordinary TRIALS=1 N97=$1
bash cross/profile97.sh 1285 "prof-$1-$2"
