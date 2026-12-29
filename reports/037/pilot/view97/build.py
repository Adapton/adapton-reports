from pathlib import Path
s=Path('cross/fine97.py').read_text().replace('8501','8504')
s=s.replace("../fine97/fine.js","../view97/graph.js")
a=s.index("        if shape in ('deep'",s.index("        def checked("))
b=s.index('    except Exception:',a)
s=s[:a]+"""        data=p.evaluate("n=>window.view97(n)",int(os.environ['N97']))
        print("VIEW",json.dumps(data))
        return dict(data=data,rows=[],original=digest(s))
"""+s[b:]
s=s.replace('js.chmod(0o644)',"""patch('var lastItems37,',Path('../view97/view.js').read_text()+'\\nvar lastItems37,')
js.chmod(0o644)""")
Path('cross/view97.py').write_text(s)
Path('cross/view97.sh').write_text(Path('cross/fine97.sh').read_text().replace('8501','8504').replace('fine97.py','view97.py'))
