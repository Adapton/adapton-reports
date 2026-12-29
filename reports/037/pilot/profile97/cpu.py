from pathlib import Path
s=Path('profile97/view.js').read_text()
s=s[:s.index(' const timings=[];')]+"""
 globalThis.isolate97=(shallow)=>{
   let out=0;
   for(let j=0;j<8000;j++)out+=handle.isolated([0,num(j+10),rhs[focus][2]],shallow);
   return out
 };
 return audit
}
"""
Path('profile97/cpu.js').write_text(s)
s=Path('cross/profile97.py').read_text().replace('8507','8508').replace('../profile97/view.js','../profile97/cpu.js').replace('        print("VIEW",json.dumps(data))','''        cdp.send('Profiler.enable')
        cdp.send('Profiler.setSamplingInterval',{'interval':150})
        for shallow in (True,False):
            cdp.send('Profiler.start')
            p.evaluate('b=>window.isolate97(b)',shallow)
            profile=cdp.send('Profiler.stop')['profile']
            Path(f'cpu-{shallow}.json').write_text(json.dumps(profile))
        print("VIEW",json.dumps(data))''')
Path('cross/cpu97.py').write_text(s)
Path('cross/cpu97.sh').write_text(Path('cross/profile97.sh').read_text().replace('8507','8508').replace('profile97.py','cpu97.py'))
