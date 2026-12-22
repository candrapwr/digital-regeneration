"""Independent checks for V8's coverage calculation and strict decoder."""

from functools import lru_cache
from hashlib import sha256
from itertools import product
from pathlib import Path
import json
import random
import subprocess
import sys
import tempfile
import unittest

import drt_v8 as drt


def brute_force(target, book, k):
    @lru_cache(None)
    def best(i):
        if i == len(target):
            return 0
        score = best(i + 1)
        for end in range(i + k, len(target) + 1):
            if target[i:end] in book:
                score = max(score, end - i + best(end))
        return score
    return best(0)


def forged(book, n, records, k=2, magic=b"DRT8"):
    body = drt.HEADER.pack(magic, k, n, sha256(book).digest())
    body += b"".join(drt.SPAN.pack(*rec) for rec in records)
    return body + sha256(body).digest()


class PureTests(unittest.TestCase):
    def check_case(self, target, book, k):
        result, packet = drt.create(target, book, k)
        self.assertEqual(result["covered_bytes"], brute_force(target, book, k))
        self.assertEqual(packet is None, result["covered_bytes"] != len(target))
        if packet is not None:
            self.assertEqual(drt.restore(packet, book, k), target)
            # Independently trace all emitted bytes to dictionary ranges.
            out = bytearray()
            for off, length, copies in drt.SPAN.iter_unpack(packet[drt.HEADER.size:-32]):
                self.assertGreaterEqual(length, k)
                self.assertLessEqual(off + length, len(book))
                self.assertGreater(copies, 0)
                out.extend(book[off:off + length] * copies)
            self.assertEqual(out, target)

    def test_small_exhaustive(self):
        strings = [bytes(x) for n in range(6) for x in product(range(2), repeat=n)]
        for target in strings:
            for book in strings:
                self.check_case(target, book, 2)

    def test_seeded(self):
        rng = random.Random(12345)
        for _ in range(150):
            book = bytes(rng.randrange(3) for _ in range(43))
            target = bytes(rng.randrange(3) for _ in range(18)) + book[10:32]
            for k in drt.MINIMA:
                self.check_case(target, book, k)

    def test_non_greedy(self):
        # Choosing abc first strands d. ab + cd succeeds.
        self.check_case(b"abcd", b"abcXcd", 2)

    def test_overlap(self):
        info, packet = drt.create(b"abcdefghi", b"abcdefghXbcdefghi", 8)
        self.assertEqual(info["covered_bytes"], 8)
        self.assertIsNone(packet)

    def test_no_single_byte_mode(self):
        for k in (0, 1, 3):
            with self.assertRaises(ValueError):
                drt.create(b"A", bytes(range(256)), k)
        self.assertIsNone(drt.create(b"A", bytes(range(256)))[1])

    def test_repetitions(self):
        book = b"12345678"
        target = book * 65536
        info, packet = drt.create(target, book, 8)
        self.assertEqual(info["records"], 2)
        self.assertEqual(drt.restore(packet, book), target)

    def test_malformed(self):
        book = b"abc"
        good = forged(book, 2, [(0, 2, 1)])
        self.assertEqual(drt.restore(good, book), b"ab")
        for bad in (good[:-1], good + b"x", good[:-1] + bytes([good[-1] ^ 1]),
                    forged(book, 2, [(0, 2, 1)], magic=b"DRT7"),
                    forged(book, 1, [(0, 1, 1)], k=1),
                    forged(book, 2, [(0, 1, 2)]),
                    forged(book, 2, [(2, 2, 1)]),
                    forged(book, 2, [(0, 2, 0)]),
                    forged(book, 2, [(0, 2, 65535)]),
                    forged(book, 3, [(0, 2, 1)]),
                    forged(book, drt.LIMIT + 1, [])):
            with self.assertRaises(ValueError):
                drt.restore(bad, book)
        with self.assertRaises(ValueError):
            drt.restore(good, b"abc!")
        with self.assertRaises(ValueError):
            drt.restore(good, book, 4)

    def test_cli(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)

            def run(*args):
                return subprocess.run([sys.executable, str(Path(drt.__file__).resolve()), *args],
                                      cwd=tmp, capture_output=True, text=True)

            (folder / "d").write_bytes(b"abcdefgh")
            (folder / "f").write_bytes(b"ab!cd")
            self.assertEqual(run("buat", "f", "d", "r").returncode, 2)
            self.assertFalse((folder / "r").exists())
            (folder / "f").write_bytes(b"cdab")
            self.assertEqual(run("buat", "f", "d", "r").returncode, 0)
            (folder / "f").unlink()
            audit = run("audit", "r", "d", "--trace")
            self.assertEqual(audit.returncode, 0)
            lines = [json.loads(line) for line in audit.stdout.splitlines()]
            self.assertEqual([r["book_offset"] for r in lines[:-1]], [2, 0])
            self.assertEqual(lines[-1]["literal_bytes"], 0)
            self.assertEqual(run("pulihkan", "r", "d", "out").returncode, 0)
            self.assertEqual((folder / "out").read_bytes(), b"cdab")
            self.assertEqual(run("pulihkan", "r", "d", "d").returncode, 1)
            self.assertEqual((folder / "d").read_bytes(), b"abcdefgh")


if __name__ == "__main__":
    unittest.main()
