set -e
for scenario in rotate fixed;do
  extra=()
  if [ "$scenario" = fixed ];then extra=(--fixed);fi
  for workload in sort type;do
    check() {
      python "$H/mo.py" "$1" "$U/ports/mo/bench/Bench.mo" --history "${extra[@]}" "$workload"
    }
    before=$(check "$U/ports/mo/src/lib.mo")
    after=$(check "$D/fixed.mo")
    test "$before" = "$after"
    echo "$scenario $workload $before"
  done
done
