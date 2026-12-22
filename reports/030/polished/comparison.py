"""Compare startup, repair-only totals and cumulative time from the same traces."""
from statistics import median
from results import cases, read, root, validate


def comparisons():
    counts = {name: [0, 0, 0, 0] for name in ['Fresh', 'Salsa', 'Incremental (OCaml)', 'Incremental (Rust)']}
    for driver, n, w in cases():
        key = f'{driver}-{n}-{w}'
        samples = read(root / (key + '.json'))
        seeds, clients = validate(key, samples)
        metrics = {}
        for client in clients:
            by_seed = []
            for seed in seeds:
                runs = [samples[f'{seed}/{i}/{client}'] for i in range(len(clients))]
                phases = [(r[0], r[-1] - r[0], r[-1]) for r in runs]
                by_seed.append(tuple(map(median, zip(*phases))))
            metrics[client] = by_seed
        for client in [c for c in clients if c in ('general','bespoke','adapton')]:
            for other in (['fresh','peer','incremental'] if driver=='rust' else ['fresh','peer']):
                name = 'Fresh' if other == 'fresh' else ('Incremental (Rust)' if other=='incremental' else 'Salsa' if driver == 'rust' else 'Incremental (OCaml)')
                row = counts[name]
                ours = list(map(median, zip(*metrics[client])))
                theirs = list(map(median, zip(*metrics[other])))
                for i in range(3):
                    assert ours[i] != theirs[i], (key, client, other, 'tie')
                    row[i] += ours[i] < theirs[i]
                row[3] += 1
                # Guard the manuscript's claim about the direction at every seed.
                for a,b in zip(metrics[client], metrics[other]):
                    assert (a[2]-b[2]) * (ours[2]-theirs[2]) > 0
    return ''.join('<tr><td>'+name+'</td>'+''.join(f'<td>{v} of {total}</td>'
                   for v in (first, edits, full))+'</tr>'
                   for name,(first,edits,full,total) in counts.items())
