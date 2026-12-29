from pathlib import Path
p=Path('cross')
s=(p/'sweep97.py').read_text().replace('8498','8501')
s=s.replace("ctx,p=start(b,cap,'225')","ctx,p=start(b,cap,'225')\n    p.on('console',lambda m:print(m.text) if m.text.startswith('INNER97') else None)")
s=s.replace('js.chmod(0o644)',"""patch('var activeReads37=null',Path('../sweep97/inner.js').read_text().replace('var inner97=null;','').replace('function init97(', 'function baseline97(')+Path('../fine97/fine.js').read_text()+'\\nvar activeReads37=null')
patch('try{it=c_B(settings,[0,probes],ctx,node)}finally{activeReads37=null}', '''inner97=globalThis.use97&&pos===1?(state.inner||(state.inner=(globalThis.fine97?init97:baseline97)(state))):null;
    if(inner97)inner97.begin();
    try{it=inner97&&old&&globalThis.fine97&&inner97.repair(old,node,ctx);if(!it){it=c_B(settings,[0,probes],ctx,node);if(inner97)inner97.end(it)}}catch(err){console.log("INNER97 err",String(err));throw Error("inner97 "+String(err).slice(0,140)+" "+err.stack)}finally{inner97=null;activeReads37=null}''')
patch('if(aF(EX[1],0))var\\ncv=es(s,0,0,fJ,fI,i);','if(aF(EX[1],0))var\\ncv=inner97?inner97.binding(s,fJ,fI,i,u,es):es(s,0,0,fJ,fI,i);')
patch("win.__shared37=method==='Adapton';", "win.fine97=method==='Fine';win.use97=win.fine97||method==='Inner';win.__shared37=win.use97||method==='Adapton';")
patch("for(const m of order)run(m,true);","for(const m of [...order,'Inner','Fine'])run(m,true);")
patch("const permutations=[[0,1,2],[2,1,0],[1,2,0],[0,2,1],[2,0,1],[1,0,2]];","order.push('Inner','Fine');const rotations=order.map((_,k)=>[0,1,4,2,3].map(x=>(x+k)%5)),permutations=rotations.concat(rotations.map(row=>row.slice().reverse()));")
patch("rec.contexts=contexts37(",Path("../fine97/extra.js").read_text()+"rec.contexts=contexts37(")
patch("permutations[i%6]", "permutations[i%10]")
patch('var inner97=null;', 'globalThis.size97='+os.environ['SIZE']+';var inner97=null;')
js.chmod(0o644)""")
(p/'fine97.py').write_text(s)
(p/'fine97.sh').write_text((p/'sweep97.sh').read_text().replace('8498','8501').replace('sweep97.py','fine97.py'))
