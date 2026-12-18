set -e
cd "$D"
case "$1" in
swift)
cp $U/ports/swift/Sources/Adapton/Engine.swift .
echo 'extension Engine { public func census()->(Int,Int){let es=readers.values.flatMap{$0};precondition(!es.contains{$0.src==top});return(nodes.count,es.count)} }' >>Engine.swift
swiftc -O -parse-as-library -module-name Adapton -emit-module -emit-object Engine.swift -o engine.o
swiftc -O -I . $H/main.swift engine.o -o sw
python $H/measure.py swift ./sw;;
scala)
sed '/^  def history/i\  def census = {require(incoming.values.flatten.forall(_.src!=top)); (nodes.size,incoming.values.map(_.size).sum)}' $U/ports/scala/src/Engine.scala >Engine.scala
mkdir -p classes
java -cp '*' dotty.tools.dotc.Main -classpath "$(echo *.jar|tr ' ' :)" -d classes Engine.scala $H/Live.scala
python $H/measure.py scala java -cp "$D/*:$D/classes" Live;;
jl) python $H/measure.py jl julia --project=$U/ports/jl $H/live.jl $U/ports/jl/bench/merge.jl;;
ts) python $H/measure.py ts node --expose-gc $H/live.mjs $U/promote-ts/dist/index.js;;
py) PYTHONPATH=$D/memory:$U/promote-py python $H/measure.py py python $H/live.py;;
esac
