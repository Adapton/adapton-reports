"""Illustrations paired with the small executable models in 039–042."""
from pathlib import Path

here = Path(__file__).parent
plates = {
    '039': ('Same total, different dependencies',
            'What if we exchange two subtrees? Follow the edges as they change parents. This small example keeps the leaves intact and repairs the summaries above them.',
            'An oak with a golden route from a root tip to the canopy',
            'A root tip and a distant branch share one path through the trunk. The fine arcs across the canopy suggest dependencies that cross the tree’s physical branches. In the model, the input tree and the calculation over it can change in different ways.'),
    '040': ('A fork on one worker',
            'Follow one path through three joins. At each fork the unchanged sibling supplies a saved result. A single worker can use the fork structure to decide which work to skip.',
            'A forked twig with a single coral leaf and gold stem',
            'Trace the coral leaf back to the cut stem. At each fork there is another twig whose leaves stayed green. That is the saved sibling result in the explorer. The drawing omits the bookkeeping that makes the shortcut possible.'),
    '041': ('Two views of one graph',
            'Keep the whole answer and its left subtotal available. Edit the rightmost input and watch what each observer can reuse. The model shows changed sums. The timings in Results also include the cost of checking dependencies.',
            'An open fern and a curled frond share a rhizome beneath two glowing observers',
            'The open frond and the curled tip share a base. The two bright points stand for readers with different views of overlapping work. A quiet frond may still cost time to inspect.'),
    '042': ('Four writes, two publications',
            'A writer can hold several assignments until the next demand. Step through the private edits, then watch the graph receive just the final contents of each touched block.',
            'Four coral points feed two golden veins in a translucent leaf',
            'Follow the bright tips inward. Many tiny veins feed a smaller number of collecting veins before joining the midrib. In the explorer the writes split three to one across the two blocks. The drawing shows the convergence, while the model preserves write order.')
}

def illustrate(number, body):
    title, intro, alt, caption = plates[number]
    model = (here/'explorer.inc').read_text().replace('EXPLORER_TITLE',title).replace('EXPLORER_LEAD',intro)
    if number == '040':
        model = model.replace('<div class="grove">', '<figure id="fork-model"><div class="grove">')
        model = model.replace('<small>', '<figcaption>').replace('</small>', '</figcaption></figure>')
    body = body.replace("EXPLORER_MODEL",model.replace("<h2 ", "<h3 ").replace("</h2>", "</h3>"))
    return body + f"""
<h3 id="artwork">Artwork</h3>
<figure><a href="art.webp"><img loading="lazy" src="art.webp" alt="{alt}" width="1536" height="1024" style="height:auto"></a><figcaption>{caption}</figcaption></figure>
<p>AI-generated botanical study after <a href="../037/#artwork">Report 037’s illustrations</a>. <a href="#explorer">Return to the interactive model</a>.</p>
"""
