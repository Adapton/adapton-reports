"""The initial minimum at zero-based position 1756 is itself a K8 separator."""
import prefixtrial,firsttrial
prefixtrial.n=firsttrial.n=3000
for lang in ['ml','rs']:
 gold=firsttrial.sample(8,lang,2011,'plain','check')
 for variant in ['cap','first','compact','defer']:
  assert firsttrial.sample(8,lang,2011,variant,'check')==gold
 print(lang,gold[0],min(gold),max(gold))
