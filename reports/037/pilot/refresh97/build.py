from pathlib import Path
s=Path('cross/ablate97.py').read_text().replace('8502','8512')
for old,new in [("const order=['Fresh','Ordinary','Reads'];","const order=['Fresh','Ordinary','Adapton','Reads'];"),("[0,1,4,2,3].map(x=>(x+k)%5)","[0,1,5,2,4,3].map(x=>(x+k)%6)"),("permutations[i%10]","permutations[i%12]")]:
    assert s.count(old)==1
    s=s.replace(old,new)
Path('cross/refresh97.py').write_text(s)
Path('cross/refresh97.sh').write_text(Path('cross/ablate97.sh').read_text().replace('ablate97.py','refresh97.py').replace('8502','8512'))
