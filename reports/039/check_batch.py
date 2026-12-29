"""Executable specification for the proposed Standing byte-block adapter.

Run with Python 3. This models publication, not a native engine or its timing.
"""
from itertools import product


class Blocks:
    def __init__(self, owner, data, width):
        if not data or width <= 0:
            raise ValueError("invalid layout")
        self.owner, self.width = owner, width
        self.data = bytearray(data)
        self.seen = [False] * ((len(data) - 1) // width + 1)

    def publish(self, owner, edits):
        if owner is not self.owner:
            raise ValueError("foreign owner")
        for i, value in edits:
            if not 0 <= i < len(self.data) or not 0 <= value < 256:
                raise ValueError("invalid edit")
        touched = []
        for i, value in edits:
            j = i // self.width
            if not self.seen[j]:
                self.seen[j] = True
                touched.append(j)
            self.data[i] = value
        writes = []
        for j in touched:
            lo = j * self.width
            writes.append((j, bytes(self.data[lo:lo+self.width])))
            self.seen[j] = False
        return writes


def check():
    owner = object()
    initial = bytes([0, 1, 0])
    alphabet = list(product(range(3), range(2)))
    cases = 0
    for width in [1, 2, 3, 4]:
        for length in range(5):
            for edits in product(alphabet, repeat=length):
                for split in range(length+1):
                    b = Blocks(owner, initial, width)
                    published = [initial[i:i+width] for i in range(0, 3, width)]
                    expected = bytearray(initial)
                    for batch in [edits[:split], edits[split:]]:
                        old = published.copy()
                        before = bytes(expected)
                        for i, value in batch:
                            expected[i] = value
                        writes = b.publish(owner, batch)
                        assert [j for j, _ in writes] == list(dict.fromkeys(i//width for i, _ in batch))
                        assert not any(b.seen)
                        for j, block in writes:
                            published[j] = block
                        assert b''.join(published) == expected
                        assert b"".join(old) == before
                    cases += 1
    b = Blocks(owner, initial, 2)
    for target, edits in [(object(), [(0, 1)]), (owner, [(0, 1), (3, 1)]),
                          (owner, [(-1, 0)]), (owner, [(1, 256)])]:
        try:
            b.publish(target, edits)
        except ValueError:
            assert b.data == initial and not any(b.seen)
        else:
            raise AssertionError("invalid publication accepted")
    # A retained snapshot survives a later write. An intervening read matters.
    first = b.publish(owner, [(0, 1)])[0][1]
    second = b.publish(owner, [(0, 0)])[0][1]
    assert first == b'\x01\x01' and second == b'\x00\x01'
    assert b.publish(owner, [(0, 1), (0, 0)]) == [(0, second)]
    print(cases, "two-batch cases passed, plus invalid inputs and read boundaries")


if __name__ == '__main__':
    check()
