"""Run with Python 3 and Pygments. Pass the two benchmark checkouts, rs then ml."""
import subprocess, sys
from pathlib import Path
from pygments import highlight
from pygments.lexers import get_lexer_by_name
from pygments.formatters import HtmlFormatter

here = Path(__file__).resolve().parent
page = (here/'article.html').read_text()
fmt = HtmlFormatter(nowrap=True)
def snippet(lang, text):
    return '<pre class="listing">'+highlight(text, get_lexer_by_name(lang), fmt)+'</pre>'

def insert_batch(page):
    section = (here/'batch-api.html').read_text()
    section = section.replace('RUST_BATCH_API', snippet('rust', '''pub enum LayoutError { Empty, InvalidWidth }
pub enum PublishError { ForeignRegion, InvalidIndex(usize) }

impl ByteBlocks {
    pub fn new(region: &mut Region, data: &[u8], width: usize)
        -> Result<Self, LayoutError>;
    pub fn leaves(&self) -> &[Node<Vec<u8>>];
    pub fn publish<T: Clone + 'static>(
        &mut self, output: &mut Standing<T>, edits: &[(usize, u8)]
    ) -> Result<(), PublishError>;
}'''))
    section = section.replace('ML_BATCH_API', snippet('ocaml', '''module Byte_blocks : sig
  type writer
  type layout_error = Empty | Invalid_width
  type publish_error = Invalid_index of int | Unsealed
  val create : region -> data:string -> width:int ->
    (writer, layout_error) result
  val leaves : writer -> string t array
  val publish : writer -> (int * char) array ->
    (unit, publish_error) result
end'''))
    section = section.replace('RUST_BATCH_USE', snippet('rust', '''blocks.publish(&mut output, &[(3, 9), (2050, 4), (3, 7)])?;
output.stabilize();
let answer = output.value();'''))
    section = section.replace('ML_BATCH_USE', snippet('ocaml', r'''match Standing.Byte_blocks.publish blocks
        [|3, '\009'; 2050, '\004'; 3, '\007'|] with
| Error e -> Error e
| Ok () ->
    Standing.stabilize group;
    Ok (Standing.value observer)'''))
    return page.replace('BATCH_SECTION',section)

page = insert_batch(page)

page = page.replace('STYLE',fmt.get_style_defs('.listing'))
for repo, lang, rev, path, start, end in [
    ('rs','rust','2435908cb9c69ecacc0e9d48de26c25a4c8f8ebb','examples/anderson_trees.rs',71,78),
    ('ml','ocaml','bd0608633b9b4bbab9d9705b62213a6561aeb84c','bench/anderson/trees/main.ml',19,25)]:
    root = 'https://github.com/Adapton/adapton-'+repo+'/blob/'+rev+'/'
    checkout = sys.argv[1 if repo=='rs' else 2]
    for study in ['trees','blocks']:
        for plot in ['speedup','crossover']:
            image = subprocess.check_output(['git','-C',checkout,'show',rev+':docs/anderson/'+study+'/'+plot+'.png'])
            (here/f'{repo}-{study}-{plot}.png').write_bytes(image)
    for plot in ['speedup','crossover','batches']:
        name = 'standing-'+plot+'.png'
        image = subprocess.check_output(['git','-C',checkout,'show',rev+':docs/anderson/blocks/'+name])
        (here/f'{repo}-{name}').write_bytes(image)
    code = subprocess.check_output(['git','-C',sys.argv[1 if repo=='rs' else 2],'show',rev+':'+path],text=True)
    lines = '\n'.join(code.splitlines()[start-1:end])
    link = f'<a href="{root}{path}#L{start}-L{end}">adapton-{repo} · {rev[:7]}</a>'
    page = page.replace('CODE_'+repo,link+'<pre class="listing">'+highlight(lines,get_lexer_by_name(lang),fmt)+'</pre>')
    page = page.replace('SRC_'+repo,root)
    page = page.replace('ROOT_'+repo,root+'docs/anderson/')
    source = path.replace('trees','blocks')
    first,last = (213,220) if repo=='rs' else (121,130)
    code = subprocess.check_output(['git','-C',checkout,'show',rev+':'+source],text=True)
    lines = '\n'.join(code.splitlines()[first-1:last])
    link = f'<a href="{root}{source}#L{first}-L{last}">adapton-{repo} · {rev[:7]}</a>'
    page = page.replace('BATCH_'+repo,link+'<pre class="listing">'+highlight(lines,get_lexer_by_name(lang),fmt)+'</pre>')
import re
def heading(m):
    key, title = m.groups()
    return f'<h2 id="{key}">{title} <a href="#{key}" aria-label="Link to {title}">#</a> <button data-id="{key}">copy link</button></h2>'
page = re.sub(r'<h2 id="([-a-z]+)">(.*?)</h2>',heading,page)
(here/'index.html').write_text(page)
