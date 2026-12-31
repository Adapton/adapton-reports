"""Refresh only the inventory. Preserve the hand-written backlog and bibliography."""
import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / "reports/benchmarks"
SITE = "https://adapton.github.io/adapton-reports/"
MATCHES = {'Related · [Points-to][pta]. Seed and copy constraints only.': ['Allocation sites · successive deletions'],
 'Family · [Dynamic closure][closure]. Related · [Large data][large] bounded reachability.': ['Directed transitive closure'],
 'Related · [Names][names] level trees. Standalone conversion open.': ['listtree-list', 'listtree-tree'],
 'Family · [CEAL][ceal], [compiler][compiler], [Names][names] and [SAC][sac] reversal.': ['Reverse chunked list'],
 'Family · [Adapton][adapton], [CEAL][ceal], [compiler][compiler], [Traceable][trace] and [Large data][large] merge sort.': ['mergesort-list',
                                                                                   'mergeSort-tree · Full '
                                                                                   'demand (100%)'],
 'Family · [Adapton][tr] varying sorted demand. Exact cutoffs differ.': ['mergeSort-tree · First chunk',
                                                                         'mergeSort-tree · 10%',
                                                                         'mergeSort-tree · 25%',
                                                                         'mergeSort-tree · 50%',
                                                                         'Removal and prefix demand'],
 'Family · [Adapton][tr], [compiler][compiler], [Traceable][trace] and [CEAL][ceal] quicksort.': ['quickSort-tree · Full demand (100%)'],
 'Related · [Large data][large] blocked sorting.': ['Array block sort'],
 'Open · internal comparison.': ['Rust Report 95 comparison'],
 'Related · [Type rules][types] §6 incremental checking. Different language and scope edits.': ['typecheck',
                                                                                                'typecheck-rename-8',
                                                                                                'typecheck-rename-17',
                                                                                                'Single-name '
                                                                                                'scope · '
                                                                                                'General',
                                                                                                'Single-name '
                                                                                                'scope · '
                                                                                                'Bespoke',
                                                                                                'Eight-name '
                                                                                                'scope · '
                                                                                                'General',
                                                                                                'Eight-name '
                                                                                                'scope · '
                                                                                                'Bespoke',
                                                                                                'typecheck-scope',
                                                                                                'General '
                                                                                                'chunking '
                                                                                                'and trie '
                                                                                                'widths',
                                                                                                'Direct '
                                                                                                'binding '
                                                                                                'reads',
                                                                                                'Hazel '
                                                                                                'General and '
                                                                                                'Bespoke',
                                                                                                'Hazel '
                                                                                                'rename and '
                                                                                                'scope',
                                                                                                'Hazel '
                                                                                                'sparse '
                                                                                                'traversal '
                                                                                                'and gaps',
                                                                                                'Hazel '
                                                                                                'summaries '
                                                                                                'and browser '
                                                                                                'replay'],
 'Related · [Adapton][adapton] invalidation. Exact counter experiment open.': ['Live DCG and obsolete '
                                                                               'readers',
                                                                               'Direct signaling counts'],
 'Related · [Names][names] reduction. Trie diagnostic open.': ['Loop.reduce and trie paths'],
 'Related · [Queues][queues] FIFO structures. Command replay open.': ['FIFO command replay'],
 'Family · [Traceable][trace] BFS on graphs.': ['Gnome Dig BFS',
                                                'BFS on distinct boards',
                                                'BFS · editable quadtree'],
 'Family · [Traceable][trace] Dijkstra. Distance and hop experiments differ.': ['Dijkstra · editable '
                                                                                'quadtree',
                                                                                'Dijkstra proposal trace',
                                                                                'Split distance and hop'],
 'Family · [Incremental A*][astar] changing paths. Different update algorithm.': ['A* · editable quadtree',
                                                                                  'A* on a fork',
                                                                                  'Weighted A* comparisons'],
 'Related · [Dynamic APSP][apsp] maintains all pairs.': ['Demand-driven distances · multiple agents',
                                                         'Two gnomes and all pairs'],
 'Related · [Point sets][points] dynamic spatial subdivision.': ['Quadtree construction · uniform', 'Quadtree construction · clustered',
                                                                 'Geo19 insert and remove',
                                                                 'Geo19 move, replace and swap'],
 'Open · no verified matching intersection workload.': ['Quadtree hits and intersections'],
 'Family · [Distance browsing][near] incremental nearest neighbors.': ['Nearest neighbors and lazy buckets'],
 'Family · [SAC][sac], [CEAL][ceal], [compiler][compiler] and [Names][names] QuickHull. See [ΔML][delta] for CIRCLES. Input laws and output construction differ.': ['QuickHull '
                                                                                                                '· '
                                                                                                                'earlier '
                                                                                                                'global '
                                                                                                                'iterator',
                                                                                                                'QuickHull '
                                                                                                                '· '
                                                                                                                'chunked '
                                                                                                                'y-coordinates',
                                                                                                                'QuickHull '
                                                                                                                '· '
                                                                                                                'isolated '
                                                                                                                'pivots '
                                                                                                                '· '
                                                                                                                'Gaussian',
                                                                                                                'QuickHull '
                                                                                                                '· '
                                                                                                                'isolated '
                                                                                                                'pivots '
                                                                                                                '· '
                                                                                                                'uniform '
                                                                                                                'disk',
                                                                                                                'QuickHull '
                                                                                                                '· '
                                                                                                                'isolated '
                                                                                                                'pivots '
                                                                                                                '· '
                                                                                                                'circle',
                                                                                                                'QuickHull '
                                                                                                                'iterator '
                                                                                                                '· '
                                                                                                                'Gaussian',
                                                                                                                'QuickHull '
                                                                                                                'iterator '
                                                                                                                '· '
                                                                                                                'uniform '
                                                                                                                'disk',
                                                                                                                'QuickHull '
                                                                                                                'iterator '
                                                                                                                '· '
                                                                                                                'circle',
                                                                                                                'QuickHull '
                                                                                                                '· '
                                                                                                                'recursive '
                                                                                                                'destinations'],
 'Family · [GEMM][gemm] dense product. [Names][names] executes multiplication in IMP.': ['Dense matrix '
                                                                                         'multiplication · edit A', 'Dense matrix multiplication · edit B'],
 'Family · [SpGEMM][sp] sparse × sparse. Related · [Large data][large] matrix–vector iteration.': ['Sparse '
                                                                                                   'matrix '
                                                                                                   'multiplication']}

MATCHES['Related · [Dynamic closure][closure]. Acyclic tabled queries.'] = [
    'Tabled Datalog · ' + case for case in ('Share', 'Swap', 'Hidden', 'Switch')]
MATCHES['Related · [Names][names]. Dynamic predecessors.'] = [
    'Moving forest · named sites', 'Moving forest · stable tree', 'Moving forest · Indexed K3',
    'Moving forest · Compact K3']

def inventory():
    catalog = json.loads((REPORT / "catalog.json").read_text())
    notes = {name: note for note, names in MATCHES.items() for name in names}
    diff = notes.keys() - {r["name"] for r in catalog}
    if diff:
        raise SystemExit(f"Review literature matches for {sorted(diff)}")
    for family in dict.fromkeys(r["family"] for r in catalog):
        yield f"\n### {family}\n"
        yield "| Experiment | Role | OCaml | Rust | Earlier work |"
        yield "|---|---|---|---|---|"
        for r in catalog:
            if r["family"] != family:
                continue
            name, path = r["name"], r["report"]
            url = path if path.startswith("https:") else SITE + path.replace("#", "/#", 1) if "/" not in path else SITE + path
            yield f"| [{name}]({url}) | {r['role']} | {r['ocaml']['grade']} | {r['rust']['grade']} | {notes.get(name, 'Open · literature review pending.')} |"
    yield "\n### Browser OCaml (js_of_ocaml)\n"
    yield "| Experiment | Browser grade | Earlier work |"
    yield "|---|---|---|"
    for r in catalog:
        if "browser" in r:
            data = r["browser"]
            url = SITE + data["report"].replace("#", "/#", 1)
            name = r["name"] + (", " + data["size"] if "size" in data else "")
            yield f"| [{name}]({url}) | {data['grade']} | {notes.get(r['name'], 'Open')} |"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    doc = ROOT / "BENCHMARKS.md"
    old = doc.read_text()
    before, rest = old.split("<!-- inventory -->")
    after = rest.split("<!-- end inventory -->")[1]
    new = before + "<!-- inventory -->\n" + "\n".join(inventory()) + "\n\n<!-- end inventory -->" + after
    if parser.parse_args().check:
        if old != new:
            raise SystemExit("Regenerate BENCHMARKS.md")
    else:
        doc.write_text(new)
