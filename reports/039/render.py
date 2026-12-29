"""Run with Python 3 and Pygments. Pass the two benchmark checkouts, rs then ml."""
import subprocess, sys
from pathlib import Path
from pygments import highlight
from pygments.lexers import get_lexer_by_name
from pygments.formatters import HtmlFormatter

here = Path(__file__).resolve().parent
page = (here/'article.html').read_text()
fmt = HtmlFormatter(nowrap=True)
page = page.replace('STYLE',fmt.get_style_defs('.listing'))
for repo, lang, rev, path, start, end in [
    ('rs','rust','809ba7d83c3e25036e39c90ead0a293b8f4919ac','examples/anderson_trees.rs',71,78),
    ('ml','ocaml','22b1b9f15b5eef840b8cdbba7bbc9c9d6b96dbf5','bench/anderson/trees/main.ml',19,25)]:
    root = 'https://github.com/Adapton/adapton-'+repo+'/blob/'+rev+'/'
    checkout = sys.argv[1 if repo=='rs' else 2]
    for study in ['trees','blocks']:
        for plot in ['speedup','crossover']:
            image = subprocess.check_output(['git','-C',checkout,'show',rev+':docs/anderson/'+study+'/'+plot+'.png'])
            (here/f'{repo}-{study}-{plot}.png').write_bytes(image)
    code = subprocess.check_output(['git','-C',sys.argv[1 if repo=='rs' else 2],'show',rev+':'+path],text=True)
    lines = '\n'.join(code.splitlines()[start-1:end])
    link = f'<a href="{root}{path}#L{start}-L{end}">adapton-{repo} · {rev[:7]}</a>'
    page = page.replace('CODE_'+repo,link+'<pre class="listing">'+highlight(lines,get_lexer_by_name(lang),fmt)+'</pre>')
    page = page.replace('SRC_'+repo,root)
    page = page.replace('ROOT_'+repo,root+'docs/anderson/')
import re
def heading(m):
    key, title = m.groups()
    return f'<h2 id="{key}">{title} <a href="#{key}" aria-label="Link to {title}">#</a> <button data-id="{key}">copy link</button></h2>'
page = re.sub(r'<h2 id="([-a-z]+)">(.*?)</h2>',heading,page)
(here/'index.html').write_text(page)
