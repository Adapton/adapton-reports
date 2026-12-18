set -e
cd "$D"
cp "$U/ports/mo/src/lib.mo" fixed.mo
patch fixed.mo <"$H/readers.patch"
for suffix in '' fixed;do
  extra=()
  if [ "$suffix" = fixed ];then extra=(--fixed);fi
  for version in mo clean;do
    engine=$U/ports/mo/src/lib.mo
    if [ "$version" = clean ];then engine=$D/fixed.mo;fi
    python "$H/measure.py" "$version$suffix" python "$H/mo.py" "$engine" "$U/ports/mo/bench/Bench.mo" "${extra[@]}"
  done
done
