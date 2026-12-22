"""Scale the two-state endpoint regression while preserving its reader IDs."""
import csv
import math
from pathlib import Path
import random
from tempfile import TemporaryDirectory

import check_settled


def points(n):
    assert n in (10000, 20000, 50000)
    rng = random.Random(30)
    coords = []
    for i in range(n):
        theta = math.tau * (i + rng.uniform(-0.25, 0.25)) / n
        coords.append((round(10**13 * math.cos(theta)), round(10**13 * math.sin(theta))))
    assert len(set(coords)) == n
    # Stable identifiers, independent of the incoming circular order.
    rng.shuffle(coords)
    first, second = sorted(coords)[:2]
    for idx, point in [(0,first), (18,second)]:
        j = coords.index(point)
        coords[idx], coords[j] = coords[j], coords[idx]
    return coords


def endpoint(n):
    if n == 24:
        return check_settled.endpoint_hull()
    original = check_settled.STANDARD
    with TemporaryDirectory() as folder:
        with (Path(folder)/'quickhull-v8.csv').open('w', newline='') as file:
            csv.writer(file).writerows((i,x,y) for i,(x,y) in enumerate(points(n)))
        try:
            check_settled.STANDARD = Path(folder)
            commands, answers = check_settled.endpoint_hull()
        finally:
            check_settled.STANDARD = original
    assert [len(row)-1 for row in answers] == [n,n-1,n]
    assert [row[0] for row in answers] == [0,18,0]
    remaining = answers[0][1:-1]
    start = remaining.index(18)
    assert remaining[start:] + remaining[:start] == answers[1][:-1]
    return commands, answers
