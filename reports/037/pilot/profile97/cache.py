from pathlib import Path
s=Path('cross/profile97.py').read_text().replace('8507','8509')
s=s.replace('js.chmod(0o644)',"""patch('bTd(a,b){return gs(a[2],function(a){switch(a[0]){case', '''bTd(a,b){
  if(!globalThis.cache97)return plain97(a,b);
  let byName=globalThis.cache97.get(a);
  if(!byName){byName=new Map();globalThis.cache97.set(a,byName)}
  if(byName.has(b))return byName.get(b);
  const result=plain97(a,b);byName.set(b,result);return result
}function
plain97(a,b){return gs(a[2],function(a){switch(a[0]){case''')
patch('const initial=c_B(settings','globalThis.cache97=new WeakMap();const initial=c_B(settings')
patch('const ref=c_B(settings,[0,probes],ctx,pack(part));','const cache=globalThis.cache97;globalThis.cache97=null;const ref=c_B(settings,[0,probes],ctx,pack(part));globalThis.cache97=cache;')
js.chmod(0o644)""")
Path('cross/cache97.py').write_text(s)
Path('cross/cache97.sh').write_text(Path('cross/profile97.sh').read_text().replace('8507','8509').replace('profile97.py','cache97.py'))
