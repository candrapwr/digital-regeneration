"""Test all DRT9 position encodings, layouts and numeric compression wrappers."""
import base64
from hashlib import sha256
import random
import unittest

import drt_v9 as v9


def packet_for(raw, layout, codec, stream):
    return v9.HEADER.pack(b"DRT9", len(raw), layout, codec, sha256(raw).digest()) + v9.wrap(stream, codec)


class PositionTests(unittest.TestCase):
    def test_gaps(self):
        for gaps in ([], [0], [4, 0, 0, 0, 0], [2, 1, 3]*50,
                     [31, 5, 124, 0, 1111], [9] * 1000):
            for mode, payload in [(0, v9.deltas(gaps)), (1, v9.runs(gaps)), (2, v9.period(gaps)),
                                  (3, v9.rice(gaps))]:
                if payload is None:
                    continue
                result = list(v9.decode_gaps(mode, payload, len(gaps), sum(gaps) + len(gaps)))
                self.assertEqual(result, gaps)

    def test_each_candidate(self):
        rng = random.Random(12)
        files = [b"", b"x", b"xy", b"xyz", bytes(range(256)), b"\x00" * 1024,
                 base64.b64decode(b"ABAC"*111), bytes(rng.randrange(256) for _ in range(83))]
        for raw in files:
            symbols = base64.b64encode(raw).rstrip(b"=")
            for layout in range(len(v9.LAYOUTS)):
                for stream in v9.layout_recipes(symbols, layout):
                    for codec in range(4):
                        self.assertEqual(v9.restore(packet_for(raw, layout, codec, stream)), raw)

    def test_position_formula(self):
        # ABAC where A has positions 0,2,4,6 and constant gaps of 1.
        self.assertEqual(v9.gap_list(b"ABACABAC", b"A"), [0, 1, 1, 1])
        p = v9.period([0, 1, 1, 1])
        self.assertEqual(list(v9.decode_gaps(2, p, 4, 8)), [0, 1, 1, 1])
        packet, _ = v9.create(base64.b64decode(b"ABAC"*1000), plain=True)
        self.assertEqual(v9.restore(packet), base64.b64decode(b"ABAC"*1000))

    def test_corrupt(self):
        raw = b"hello"
        stream, _ = v9.layout_recipes(base64.b64encode(raw).rstrip(b"="), 0)
        packet = packet_for(raw, 0, 0, stream)
        for broken in (b"", packet[:-1], packet+b"x", b"FAIL"+packet[4:],
                       packet[:10]+bytes(32)+packet[42:]):
            with self.assertRaises(ValueError):
                v9.restore(broken)
        # Permutation duplicates, a bad formula and a position past the end.
        for layout, body in ((2, bytes(64)),
                             (0, b"\x01\x04\x00"),
                             (0, b"\x01\x00\x01\x7f")):
            with self.assertRaises(ValueError):
                v9.restore(packet_for(raw, layout, 0, body))

    def test_overlap(self):
        # Each of the first two symbols claims the same location.
        stream = v9.record([0], False) * 2 + v9.record([], False) * 62
        with self.assertRaisesRegex(ValueError, "overlapping"):
            v9.restore(packet_for(b"x", 0, 0, stream))

    def test_bounded_unwrap(self):
        for codec in range(4):
            with self.assertRaises(ValueError):
                v9.unwrap(v9.wrap(b"x" * 1000, codec), codec, 10)


if __name__ == "__main__":
    unittest.main()
