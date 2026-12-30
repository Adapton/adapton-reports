"""Run with Python 3, Pygments, PyGObject and librsvg. Pass the two benchmark checkouts, rs then ml."""
import json, re, subprocess, sys
from pathlib import Path
from pygments import highlight
from pygments.lexers import get_lexer_by_name
from pygments.formatters import HtmlFormatter

here = Path(__file__).resolve().parent
# The original paths for images and the executable model are permanent.
series = json.loads((here.parent/'series.json').read_text())
numbers = ['039','040','041','042']
template = (here/'template.html').read_text()
from plates import illustrate
from comparisons import annotate
import selective, sessions
sys.path.insert(0, str(here.parent/"040"))
import speedups, sequence
template = template.replace("</style>",(here/"explorer.css").read_text()+"</style>").replace("</script>",(here/"explorer.js").read_text()+"</script>")
def article(number):
    entry = next(r for r in series if r['n']==int(number))
    title = entry['title']
    status = 'WORK IN PROGRESS · ' if entry.get('wip') else ''
    body = (here.parent/number/'article.html').read_text()
    style = ''
    checkouts = {"rs":sys.argv[1],"ml":sys.argv[2]}
    if number=="041":
        body = selective.insert(body, checkouts)
        style = (selective.study/'replay.css').read_text()
    elif number=="042":
        body = sessions.insert(body, checkouts)
        style = (sessions.study/'session.css').read_text()
    body = illustrate(number,body)
    return (template.replace("</style>", style+"</style>").replace('PAGE_NUMBER',number)
            .replace('PAGE_STATUS',status).replace('PAGE_TITLE',title).replace('ARTICLE_BODY',body))

separator = '<!-- end report -->'
page = separator.join(map(article,numbers))
fmt = HtmlFormatter(nowrap=True)
def snippet(lang, text):
    return '<pre class="listing">'+highlight(text, get_lexer_by_name(lang), fmt)+'</pre>'

def insert_batch(page):
    section = (here.parent/'042'/'batch-api.html').read_text()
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
for port,lang,source,first,last in [
    ('rs','rust','examples/anderson_blocks.rs',204,213),
    ('ml','ocaml','bench/anderson/blocks/main.ml',150,154)]:
    rev = sessions.pins[port]
    lines = subprocess.check_output(['git','-C',sys.argv[1 if port=='rs' else 2],
                                     'show',rev+':'+source],text=True).splitlines()
    url = f'https://github.com/Adapton/adapton-{port}/blob/{rev}/{source}#L{first}-L{last}'
    page = page.replace('COPY_CODE_'+port, f'<a href="{url}">adapton-{port} · {rev[:7]}</a>'
                        +snippet(lang,'\n'.join(lines[first-1:last])))

for port,lang,source,first,last in [
    ('rs','rust','examples/anderson_blocks/demand.rs',221,247),
    ('ml','ocaml','bench/anderson/blocks/demand.ml',137,156)]:
    rev = selective.pins[port]
    lines = subprocess.check_output(['git','-C',sys.argv[1 if port=='rs' else 2],
                                     'show',rev+':'+source],text=True).splitlines()
    url = f'https://github.com/Adapton/adapton-{port}/blob/{rev}/{source}#L{first}-L{last}'
    page = page.replace('SELECT_CODE_'+port, f'<a href="{url}">adapton-{port} · {rev[:7]}</a>'
                        +snippet(lang,'\n'.join(lines[first-1:last])))

page = page.replace('ONE_WORKER_SECTION', (here.parent/'040'/'one-worker.html').read_text())
page = page.replace('PSAC_SECTION', (here/'psac.html').read_text()).replace('href="PSAC/', 'href="https://github.com/cmuparlay/psac/blob/2bb497ff29c227867228d4bedc7864af0fe06f52/')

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
page = page.replace('PUBLISHER_SECTION',(here.parent/'042'/'publisher.html').read_text().replace('PUBLISHER_FIGURES','\n'.join(figures)))

page = page.replace('STYLE',fmt.get_style_defs('.listing'))
plot_revisions = {'rs': '1473097364a8ce079609e16df4dff650529855f1', 'ml': '3b34bc536ffba828fabf70e7a57989d9807275c4'}
for repo, lang, rev, path, start, end in [
    ('rs','rust','feb3025c62ab6226cfe5642c5c316f7c2de9be72','examples/anderson_trees.rs',71,78),
    ('ml','ocaml','efc28027dba03f499540f15f0050660e4deeecc8','bench/anderson/trees/main.ml',19,25)]:
    root = 'https://github.com/Adapton/adapton-'+repo+'/blob/'+rev+'/'
    checkout = sys.argv[1 if repo=='rs' else 2]
    plot_rev = plot_revisions[repo]
    for folder in ('blocks','psac'):
        page = page.replace(f'ROOT_{repo}{folder}/',f'https://github.com/Adapton/adapton-{repo}/blob/{plot_rev}/docs/anderson/{folder}/')
    for study in ['trees','blocks']:
        for plot in ['speedup','crossover']:
            image = subprocess.check_output(['git','-C',checkout,'show',rev+':docs/anderson/'+study+'/'+plot+'.png'])
            (here/f'{repo}-{study}-{plot}.png').write_bytes(image)
    for plot in ['speedup','crossover','batches']:
        name = 'publisher-'+plot+'.png'
        image = subprocess.check_output(['git','-C',checkout,'show',plot_rev+':docs/anderson/blocks/'+name])
        (here/f'{repo}-{name}').write_bytes(image)
        name = 'standing-'+plot+'.png'
        image = subprocess.check_output(['git','-C',checkout,'show',plot_rev+':docs/anderson/blocks/'+name])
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

    def listing(file,first,last,language):
        code = subprocess.check_output(['git','-C',checkout,'show',rev+':'+file],text=True)
        link = f'<a href="{root}{file}#L{first}-L{last}">{file} · {rev[:7]}</a>'
        return link+snippet(language,'\n'.join(code.splitlines()[first-1:last]))

    first,last = (127,142) if repo=='rs' else (76,86)
    page = page.replace('FIXED_'+repo,listing(source,first,last,lang))
    if repo=='rs':
        page = page.replace('FORK_CPP',listing('docs/anderson/psac/blocks.cpp',42,58,'cpp'))


for port, rev in plot_revisions.items():
    page = page.replace('DEMAND_'+port, f'https://github.com/Adapton/adapton-{port}/blob/{rev}')
    for plot in ('demand','demand-fresh','performance','performance-fresh'):
        (here/f'{plot}-{port}.png').write_bytes(subprocess.check_output([
            'git','-C',sys.argv[1 if port=='rs' else 2],'show',f'{rev}:docs/anderson/blocks/{plot}.png']))

page = page.replace('TOUCH_rs', 'https://github.com/Adapton/adapton-rs/blob/23b45ee631e3f1e3d8037bc56ebe389f2b19d4fb')
(here/'touch-rs.png').write_bytes(subprocess.check_output([
    'git','-C',sys.argv[1],'show','23b45ee631e3f1e3d8037bc56ebe389f2b19d4fb:docs/anderson/blocks/touch.png']))

page = page.replace('TOUCH_ml', 'https://github.com/Adapton/adapton-ml/blob/1ff255a4b4ea496fd7c5ed0a79fbeba0ccd4a0b7')
(here/'touch-ml.png').write_bytes(subprocess.check_output([
    'git','-C',sys.argv[2],'show','1ff255a4b4ea496fd7c5ed0a79fbeba0ccd4a0b7:docs/anderson/blocks/touch.png']))


page = page.replace('PRIME_rs', 'https://github.com/Adapton/adapton-rs/blob/d72e652760d202baf6eab57f3b6d51ae836110d2')

first_rev = 'b6f2e77a0081c03663e016e50d543789dfe866b6'
first_dir = 'docs/anderson/psac/'
first_url = f'https://github.com/Adapton/adapton-rs/blob/{first_rev}/'+first_dir
def first_asset(name):
    return subprocess.check_output(['git','-C',sys.argv[1],'show',first_rev+':'+first_dir+name])
page = page.replace('FIRST/',first_url)
page = page.replace('FIRST_CODE',f'<a href="{first_url}blocks.cpp#L127-L131">C++ probes</a>'
                    +snippet('cpp','\n'.join(first_asset('blocks.cpp').decode().splitlines()[126:131])))

inline_rev = '9553a30cd073786c4b84987392cc0822b9fb9e0b'
page = page.replace('INLINE/',f'https://github.com/Adapton/adapton-rs/blob/{inline_rev}/'+first_dir)

splice_rev = '3fdb277551e3e9fa5d39aaefb4aaddceeea09972'
page = page.replace('SPLICE/',f'https://github.com/Adapton/adapton-rs/blob/{splice_rev}/'+first_dir)

ranges_rev = '4acb4b7d06aa467570c8603dd47d7edb33c438a9'
page = page.replace('RANGES/',f'https://github.com/Adapton/adapton-rs/blob/{ranges_rev}/'+first_dir)

bst_rev = 'e951e553814d4d2a12e1e95e2b34d981ae2a6f55'
page = page.replace('BSTFILES/',f'https://github.com/Adapton/adapton-rs/blob/{bst_rev}/'+first_dir)

roots_rev = 'bdfea9b7b3780ce86a5f640ae44adc5b6d856d18'
page = page.replace('ROOTFILES/',f'https://github.com/Adapton/adapton-rs/blob/{roots_rev}/'+first_dir)

rake_rev = '98cf65e9613ead39be240242bb61fb111ba8e57e'
rake_url = f'https://github.com/Adapton/adapton-rs/blob/{rake_rev}/'
page = page.replace('RAKEFILES/',rake_url+first_dir).replace('RAKECODE',rake_url+'examples/anderson_rake.rs')

scale_rev = 'f4fe7d6a8dcff69dc170a53a01122fe08ddf98d0'
page = page.replace('SCALEFILES/',f'https://github.com/Adapton/adapton-rs/blob/{scale_rev}/'+first_dir)
list_rows, counts, gaps = sequence.render(sys.argv[1], scale_rev, speedups.draw, speedups.session,
    speedups.steps, speedups.cumulative, speedups.cross, speedups.ratio)
page = page.replace('LIST_ROWS',list_rows).replace('LIST_COUNTS',counts).replace('LIST_GAPS',gaps)
seq_rev = '4631ec63fd658e1ee42e77839a6375fc4ea2e94b'
page = page.replace('SEQFILES/',f'https://github.com/Adapton/adapton-rs/blob/{seq_rev}/'+first_dir)
forest_rows, other_rows = speedups.generate(sys.argv[1], {
    "seq":seq_rev, "prime": "d72e652760d202baf6eab57f3b6d51ae836110d2", "first_use": first_rev,
    "rake": rake_rev, "roots": roots_rev, "inline": inline_rev, "splice": splice_rev,
    "ranges": ranges_rev, "bst": bst_rev, "samples": plot_revisions["rs"],
})
page = page.replace("FOREST_ROWS", forest_rows).replace("OTHER_ROWS", other_rows)

def listing(key, title, revision, path, first, last, note):
    source = subprocess.check_output(['git','-C',sys.argv[1],'show',revision+':'+path],text=True)
    code = snippet('cpp' if path.endswith('.cpp') else 'rust', '\n'.join(source.splitlines()[first-1:last]))
    url = f'https://github.com/Adapton/adapton-rs/blob/{revision}/{path}#L{first}-L{last}'
    return (f'<h3 id="{key}">{title}</h3><div class="grid"><div>'
            f'<a href="{url}">{Path(path).name} · lines {first}–{last}</a>{code}</div>'
            f'<aside>{note}</aside></div>')

page = page.replace('STRUCTURAL_LISTINGS', '\n'.join([
    listing('splice-code','Demanding the head',splice_rev,'examples/anderson_splice.rs',64,72,
            'Each edit redirects a link. Forcing the head asks for one answer after all redirects.'),
    listing('list-round-code','Following the two neighbours',scale_rev,'examples/anderson_splice/rounds.rs',51,82,
            'Each request names a node in a round. When the left neighbour leaves, the survivor adds its weight and gap. A departing right neighbour changes the next link.'),
    listing('range-code','Asking for several ranges',ranges_rev,'docs/anderson/psac/splice.cpp',52,59,
            'PSAC++ updates the sequence once before the loop over queries. Each additional range shares that update.'),
    listing('split-code','Splitting a full leaf',bst_rev,'examples/anderson_bst.rs',46,52,
            'The inserted key overflows the leaf. The test restricts the next edits so undo can join its children.'),
    listing('jump-code','Following a shortcut',roots_rev,'examples/anderson_roots.rs',12,32,
            'At the base the browser reads a parent. Higher levels reuse smaller jumps until they reach a root or a vertex of sufficient rank.'),
    listing('round-code','Naming a contraction step',rake_rev,'examples/anderson_rake.rs',76,87,
            'A vertex and a round identify one computation. Reads of neighboring states in the preceding round determine its dependencies.')
]))

def heading(m):
    level, key, title = m.groups()
    return f'<{level} id="{key}">{title} <a href="#{key}" aria-label="Link to {title}">#</a> <button data-id="{key}">copy link</button></{level}>'

pages = dict(zip(numbers,page.split(separator),strict=True))
# Preserve the original combined report’s public fragments independently of new headings.
moves = json.loads((here/'moved.json').read_text())
links = []
for key, href in moves.items():
    number = href.split('/')[1]
    assert f'id="{key}"' in pages[number], key
    links.append(f'<a id="{key}" href="{href}">{number} · {key}</a>')
for number, html in pages.items():
    assert re.findall(r'<h2 id="([^"]+)"',html) == [
        'abstract','introduction','experiments','discussion','conclusion','appendix'], number
    assert html.index('id="setup"') < html.index('id="experimental-results"')
    if number=='039':
        continue
    pages[number] = re.sub(r'((?:href|src)=")([a-z-]+[.](?:png|py))"',r'\1../039/\2"',html)

route = """const moved = """+json.dumps(moves,indent=2)+""";
function followSection(){
 const key=location.hash.slice(1)
 if(Object.hasOwn(moved,key)) location.replace(moved[key])
}
addEventListener('hashchange',followSection)
followSection()"""
reveal = """function revealFigure(){
 const target=document.getElementById(location.hash.slice(1))
 const details=target?.closest('details')
 if(details && !details.open){details.open=true;target.scrollIntoView()}
}
addEventListener('hashchange',revealFigure)
revealFigure()"""
for number, html in pages.items():
    html = html.replace('LEGACY_LINKS','<details><summary>Links to sections that moved</summary><nav>'+' '.join(links)+'</nav></details>')
    html = html.replace('ROUTE_OLD_LINKS',(route if number=='039' else '')+'\n'+reveal)
    html = annotate(html)
    if number == '040':
        html = html.replace('<figure><a href="art.webp">', '<figure id="fork-art"><a href="art.webp">')
        html = html.replace('</style>', 'caption{text-align:left;padding:1em 0 .5em;font:16px/1.5 system-ui,sans-serif}</style>', 1)
        # Number after inserting the appendix and explorer, in reading order.
        for tag, caption, label in [('figure','figcaption','Figure'), ('table','caption','Table')]:
            ids = re.findall(fr'<{tag} id="([^"]+)">', html)
            assert len(ids) == html.count('<'+tag) == html.count('<'+caption+'>')
            items = iter(enumerate(ids, 1))
            def prefix(match):
                index, key = next(items)
                return f'<{caption}><a href="#{key}"><b>{label} {int(number)}.{index}</b></a> · '
            html = re.sub(fr'<{caption}>', prefix, html)
    html = re.sub(r'<(h[234]) id="([-a-z0-9]+)">(.*?)</\1>',heading,html)
    (here.parent/number/'index.html').write_text(html)
