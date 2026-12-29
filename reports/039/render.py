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
page = page.replace('ONE_WORKER_SECTION', (here/'one-worker.html').read_text())
page = page.replace('PSAC_SECTION', (here/'psac.html').read_text()).replace('PSAC/', 'https://github.com/cmuparlay/psac/blob/2bb497ff29c227867228d4bedc7864af0fe06f52/')

figures = []
for repo in ('rs','ml'):
    if repo == 'ml':
        figures.append('<details><summary>See the corresponding adapton-ml plots</summary>')
    for plot,caption in [
        ('batches','Fresh / repair for 256 writes. Compare clustered and spread edits. The API in magenta overlaps the dashed blue hand-buffered curve.'),
        ('speedup','Fresh / repair for single edits at fixed widths. A single write leaves no copies to coalesce.'),
        ('crossover','Cumulative time for single edits at the largest size. The first point includes editor setup and initial demand.')]:
        key = f'{repo}-publisher-{plot}'
        figures.append(f'<figure id="{key}"><a href="{key}.png"><img loading="lazy" alt="Block API {plot} in adapton-{repo}" src="{key}.png"></a><figcaption><b>adapton-{repo}</b> · {caption}</figcaption></figure>')
figures.append('</details>')
page = page.replace('PUBLISHER_SECTION',(here/'publisher.html').read_text().replace('PUBLISHER_FIGURES','\n'.join(figures)))

page = page.replace('STYLE',fmt.get_style_defs('.listing'))
for repo, lang, rev, path, start, end in [
    ('rs','rust','feb3025c62ab6226cfe5642c5c316f7c2de9be72','examples/anderson_trees.rs',71,78),
    ('ml','ocaml','efc28027dba03f499540f15f0050660e4deeecc8','bench/anderson/trees/main.ml',19,25)]:
    root = 'https://github.com/Adapton/adapton-'+repo+'/blob/'+rev+'/'
    checkout = sys.argv[1 if repo=='rs' else 2]
    if repo == 'rs':
        for plot in ['speedup','crossover','batches']:
            image = subprocess.check_output(['git','-C',checkout,'show',rev+':docs/anderson/psac/'+plot+'.png'])
            (here/f'worker-{plot}.png').write_bytes(image)
    for study in ['trees','blocks']:
        for plot in ['speedup','crossover']:
            image = subprocess.check_output(['git','-C',checkout,'show',rev+':docs/anderson/'+study+'/'+plot+'.png'])
            (here/f'{repo}-{study}-{plot}.png').write_bytes(image)
    for plot in ['speedup','crossover','batches']:
        name = 'publisher-'+plot+'.png'
        image = subprocess.check_output(['git','-C',checkout,'show',rev+':docs/anderson/blocks/'+name])
        (here/f'{repo}-{name}').write_bytes(image)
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
    first,last = (232,239) if repo=='rs' else (155,164)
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
