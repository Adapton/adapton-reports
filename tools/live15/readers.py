"""Illustrate one edit and the three levels of the fixed-leaf experiment."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dcg_style import cell, thunk, defs, edge


def label(x, y, text):
    return f'<text x="{x}" y="{y}" text-anchor="middle">{text}</text>'


def fork(i):
    p = f'fork15-{i}'
    changed = i == 2
    state = 'signaled' if changed else None
    left, right = ('C', 'D') if i == 3 else ('A', 'B')
    return ''.join([
        f'<svg viewBox="0 0 260 160" role="img" aria-label="Step {i}. T4 reads x0 and x1. Edges {left} and {right}.">',
        defs(p),
        edge(p, 119, 42, 57 if changed else 53, 105 if changed else 109, 'get', state),
        edge(p, 141, 42, 207, 109),
        label(130, 14, 'T4'),
        thunk(130, 33, r=12),
        label(57, 62, f'get {left}'), label(203, 62, f'get {right}'),
        cell(42, 120, s=11, highlight_edit=changed),
        cell(218, 120, s=11),
        label(42, 152, 'x0 = 10' if i == 1 else 'x0 = 1'),
        label(218, 152, 'x1 = 11'),
        '</svg>'
    ])


def path():
    p = 'path15'
    parts = [f'<svg viewBox="0 0 322 294" role="img" aria-label="Immediately after editing x0, the path T1 to T2 to T4 to x0 is signaled. T3, T5 and x1 are its unchanged siblings.">', defs(p)]
    for i, (name, sibling) in enumerate([('T1','T3'), ('T2','T5'), ('T4','x1')]):
        y = 32 + i * 75
        kind = 'get' if i == 2 else 'force'
        parts.extend([
            edge(p, 72, y+12, 72, y+60 if i==2 else y+63, kind, 'signaled'),
            edge(p, 84, y, 217, y, kind),
            label(34, y+42, kind), label(150, y-10, kind),
            thunk(72,y,r=12), label(36,y+5,name),
            cell(228,y,s=11) if i==2 else thunk(228,y,r=11),
            label(268,y+5,sibling)
        ])
    parts.extend([cell(72,257,s=11,highlight_edit=True),label(36,262,'x0'),'</svg>'])
    return ''.join(parts)


def illustrations():
    cards = []
    for i,(title,caption) in enumerate([
        ('Before the edit', 'T4 reads both cells. Each cell keeps a record of its incoming read so the engine can find T4 when the cell changes.'),
        ('After signaling', 'Changing x0 signals A. B stays aligned. T4 still has its original trace and has yet to run again.'),
        ('After repair', 'T4 replaces both reads. C and D are live. The original engine still holds A and B in the reader lists, even though both left the graph.')
    ],1):
        entries = ''.join(
            f'<div><b>x{j}</b> <span>{new} live</span> <s>{old}</s> obsolete</div>'
            if i==3 else f'<div><b>x{j}</b> <span>{old} live</span></div>'
            for j,(old,new) in enumerate([('A','C'),('B','D')]))
        cards.append(f'<section><h4>{i} · {title}</h4>{fork(i)}<div class="lists">Reader lists{entries}</div><p>{caption}</p></section>')
    return f"""
<h3 id="readers">What is an obsolete reader?</h3>
<p>Look at the first edit in Motoko’s one-leaf merge sort. A reader list lets a target find the computations that depend on it. An <strong>obsolete reader</strong> is an entry for an edge the computation has already discarded.</p>
<figure class="reader-demo">
<div class="forks">{''.join(cards)}</div>
<figcaption>Schematic of the original engine. A–D identify individual reads in this example. The blue circle is a thunk, green squares are cells and thin filled arrows are <code>get</code> edges. Magenta on an arrow means signaled. The outline around x0 marks the edit. Only edges carry signal states. Struck-through entries belong to storage and have no arrow in the DCG.</figcaption>
</figure>
<h3>Why three more records per edit?</h3>
<figure class="reader-demo">
<div class="reader-path"><div>{path()}</div>
<div><strong>After signaling, before repair</strong>
<p>Follow the magenta path down. The two thick, hollow-headed arrows are <code>force</code> edges. T4 reads x0 with a thin <code>get</code>. All arrows point from the actor to its target, even though signaling travels back toward T1.</p>
<p>Now look right. T3, T5 and x1 never change. Each time the three thunks on the left run again, they replace their dependencies on those three siblings. Each sibling keeps one more obsolete reader.</p></div></div>
<figcaption>Schematic of the edited path and its siblings. The subtrees under T3 and T5 are omitted. <a href="https://github.com/Adapton/adapton-consensus/blob/main/standard/README.md#drawing-a-demanded-computation-graph">DCG drawing conventions</a></figcaption>
<div class="reader-count"><label>After repair at edit <select id="reader-n"><option>1</option><option selected>10</option><option>100</option><option>1000</option><option>10000</option></select></label>
<output id="reader-total" for="reader-n" aria-live="polite"></output>
<button type="button" id="reader-plot">Compare with the patch ↑</button></div>
</figure>
"""
