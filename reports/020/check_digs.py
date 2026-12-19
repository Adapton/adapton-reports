"""Exhaustively compare entry-cost repairs with fresh Floyd–Warshall on a 3 by 3 board."""
from itertools import combinations

tiles = range(9)
neighbors = [[j for j in tiles if sum(abs(a-b) for a,b in
              zip(divmod(i,3),divmod(j,3))) == 1] for i in tiles]


def floyd(mask):
    d = [[0 if i == j else 1 + ((mask >> j) & 1) if j in neighbors[i]
          else float('inf') for j in tiles] for i in tiles]
    for k in tiles:
        for row in d:
            for j in tiles:
                row[j] = min(row[j], row[k] + d[k][j])
    return d


def dig(d, x):
    via = [min(row[u] for u in neighbors[x]) + 1 for row in d]
    return [[min(row[j], cost + d[x][j]) for j in tiles]
            for row, cost in zip(d, via)]


if __name__ == '__main__':
    fresh = [floyd(mask) for mask in range(512)]
    for n in (1, 2):
        trials = changed = 0
        for mask, before in enumerate(fresh):
            for edits in combinations([x for x in tiles if mask & (1 << x)], n):
                after = before
                for x in edits:
                    after = dig(after, x)
                expected = fresh[mask - sum(1 << x for x in edits)]
                assert after == expected, (mask, edits)
                changed += sum(a != b for r,s in zip(before, after) for a,b in zip(r,s))
                trials += 1
        print(n, 'digs:', trials, 'transitions,', changed, 'changed of', trials * 81)
