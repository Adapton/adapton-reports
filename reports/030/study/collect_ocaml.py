"""Extract the paired OCaml run from the Report 030 workflow log."""
import json
from pathlib import Path
import sys

from plans import cases


def collect(lines):
    expected = {name: len(answers) for name, _, answers in cases()}
    methods = {'adapton', 'optimized', 'incremental', 'fresh'}
    result = {name: {} for name in expected}
    for line in lines:
        if 'DATA [' not in line:
            continue
        name, method, rows = json.loads(line.split('DATA ', 1)[1])
        if name not in result or method not in methods or method in result[name]:
            raise ValueError(f'Unexpected record for {name} {method}')
        if len(rows) != 24 or any(len(row) != expected[name] or
                any(type(n) is not int or n < 0 for n in row) for row in rows):
            raise ValueError(f'Invalid timing for {name} {method}')
        result[name][method] = rows
    if any(set(series) != methods for series in result.values()):
        raise ValueError('Incomplete four-way comparison')
    return result


if __name__ == '__main__':
    rows = collect(Path(sys.argv[1]).read_text().splitlines())
    Path(__file__).with_name('ocaml-optimized.json').write_text(
        json.dumps(rows, separators=(',', ':')) + '\n')
