"""Additional sizes for the Report 030 type-checking chain."""
from scale import chain, measure


def cases():
    for n in (5000, 10000, 25000):
        yield chain(n)


if __name__ == '__main__':
    measure(cases)
