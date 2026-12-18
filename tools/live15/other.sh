set -e
cd "$D"
case "$1" in
hs)
sed '3,4cmodule Adapton where' $U/ports/hs/src/Adapton.hs >Adapton.hs
$G/bin/ghc -B$G/lib -L$D -O2 -rtsopts -with-rtsopts=-T -i$D -outputdir hsobj $H/Main.hs -o hsexe
python $H/measure.py hs ./hsexe;;
ex) cd $U/ports/ex; python $H/measure.py ex mix run $H/live.exs;;
rkt)
cp $U/ports/rkt/main.rkt .
cat >>main.rkt <<'RK'
(provide census)
(define (census)
 (values (hash-count (graph-nodes (g)))
    (for/sum ([es (in-hash-values (graph-readers (g)))])
       (when (ormap (lambda (e) (equal? (edge-src e) top)) es) (error "Here edge"))
       (length es))))
RK
cp $H/live.rkt .
python $H/measure.py rkt racket live.rkt;;
esac
