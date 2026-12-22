"""Check real hulls, the direct edge and the deliberately deferred Var path."""
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory
import sys
from check_settled import endpoint_hull


def check(lines, answers):
    previous = -1  # No hull was available before the first stabilization.
    for line, expected in zip(lines, answers, strict=True):
        *hull, watched, direct = map(int, line.split())
        if hull != expected[:-1] or direct != expected[-1] or watched != previous:
            raise ValueError((line, expected, previous))
        print(f"vertices={len(hull)} first={hull[0]} direct={direct} watched={watched}")
        previous = expected[-1]


if __name__ == '__main__':
    commands, answers = endpoint_hull()
    with TemporaryDirectory() as folder:
        plan = Path(folder)/'endpoint'
        plan.write_text('\n'.join(commands)+'\n')
        check(check_output([sys.argv[1],plan],text=True).splitlines(), answers)
