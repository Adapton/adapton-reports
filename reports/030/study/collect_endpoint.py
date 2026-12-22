"""Join the verified endpoint job log to the exact source geometry."""
import csv
import json
from pathlib import Path
import re
import sys
from check_settled import STANDARD, endpoint_hull

matches = re.findall(r'vertices=(\d+) first=(\d+) direct=(\d+) watched=(-?\d+)',
                     Path(sys.argv[1]).read_text())
with (STANDARD/'quickhull-v8.csv').open() as f:
    points = {i:[x,y] for i,x,y in (map(int,row) for row in csv.reader(f))}
states = []
previous = -1
for answer, fields in zip(endpoint_hull()[1], matches, strict=True):
    n, first, direct, watched = map(int,fields)
    if [n, first, direct, watched] != [len(answer)-1, answer[0], answer[-1], previous]:
        raise ValueError(fields)
    states.append(dict(hull=answer[:-1], reader=answer[-1], direct=direct,
                       watched=None if watched == -1 else watched))
    previous = first
Path(__file__).with_name('hull-reader.json').write_text(
    json.dumps(dict(points=points,states=states),separators=(',',':'))+'\n')
