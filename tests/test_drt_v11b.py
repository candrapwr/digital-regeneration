import base64
from itertools import product
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import drt_v11b as drt
from tools.benchmark_v11b import demo

v10 = drt.v10


def reference(a, b, target, first_only):
    choices = [[(i, j) for i, j in product(range(len(a)), range(len(b)))
                if np.array_equal((a[i]+b[j]) % 64, cell)] for cell in target]
    if first_only:
        choices = [row[:1] for row in choices]
    pos = 0
    runs = []
    while pos + 2 < len(target):
        length = 2
        for (x, y), (u, v) in product(choices[pos], choices[pos+1]):
            n = 2
            while (pos+n < len(target) and
                   (x+n*(u-x), y+n*(v-y)) in choices[pos+n]):
                n += 1
            if n > length:
                length = n
                best = [pos, length, x*16384+y, u*16384+v]
        if length > 2:
            runs.append(best)
            pos += length
        else:
            pos += 1
    return runs


class V11BTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        cls.binary = drt.compile_search(tmp.name)
        cls.sources, cls.samples = demo()
        cls.result = list(drt.build(cls.binary, cls.sources, (1, 4), False,
                                    list(cls.samples.values())))

    def test_exhaustive_reference(self):
        rng = np.random.default_rng(110)
        # Many decompositions, modulo wrap and repeated blocks.
        a = np.array([[i, 63, 62, 63] for i in range(12)], dtype=np.uint8)
        b = np.array([[i, 62, 63, 63] for i in range(10)], dtype=np.uint8)
        t = (a[rng.integers(0, 12, 50)]+b[rng.integers(0, 10, 50)]) & 63
        t[6:11] = t[5]
        counts, first, runs = next(drt.search(self.binary, a, b, [t]))
        np.testing.assert_array_equal(counts, [sum(i+j == int(x[0]) for i in range(12)
                                                  for j in range(10)) for x in t])
        for group, flag in zip(runs, (True, False)):
            self.assertEqual(group, reference(a, b, t, flag))
        self.assertTrue(len(first) == len(t))

    def test_positive_control(self):
        info, packets = self.result[0]
        self.assertEqual(info["best"], "alt")
        self.assertGreater(info["alt_changed"], 0)
        self.assertEqual(info["alt_longest"], 4096)
        self.assertEqual(info["alt_bytes"], 119)
        trace = []
        out = drt.restore(packets["alt"], self.sources, trace.append)
        self.assertEqual(out, self.samples["formula"])
        self.assertEqual(trace, [dict(start=0, length=4096, a=4000, b=6000, da=1, db=-1)])
        self.assertLess(self.result[1][0]["alt_longest"], 4096)

    def test_modes_and_v10_baseline(self):
        for raw, (info, packets) in zip(self.samples.values(), self.result):
            for packet in packets.values():
                self.assertEqual(drt.restore(packet, self.sources), raw)
            baseline = next(v10.Mixer(self.sources, (1, 4)).build([raw]))[1]
            self.assertEqual(baseline, b"D10D"+packets["plain"][4:])
            self.assertEqual(info["first_changed"], 0)
            self.assertEqual(len(packets[info["best"]]), min(map(len, packets.values())))

    def test_constant_runs_and_partial_tile(self):
        for shape in drt.SHAPES:
            for shuffle in (True, False):
                m = v10.Mixer(self.sources, shape, shuffle)
                block = (m.left[2]+m.right[1]) & 63
                seq = v10.flatten(np.tile(block, (96, 1)), shape)
                raw = base64.b64decode(np.frombuffer(v10.ALPHABET, dtype=np.uint8)[seq].tobytes())
                (info, p), (_, empty) = drt.build(self.binary, self.sources, shape, shuffle,
                                                   [raw, b""])
                self.assertEqual(info["alt_longest"], 96)
                self.assertEqual(drt.restore(p["alt"], self.sources), raw)
                self.assertEqual(drt.restore(empty["plain"], self.sources), b"")
        for raw in (b"Z", b"hello", bytes(range(74))):
            seq = np.pad(v10.symbols(raw), (0, 192-len(v10.symbols(raw))))
            sources = [base64.b64decode(np.frombuffer(v10.ALPHABET, dtype=np.uint8)[x].tobytes())
                       for x in (np.ones(192, dtype=np.uint8), (seq+63) & 63)]
            info, p = next(drt.build(self.binary, sources, (2, 2), False, [raw]))
            self.assertEqual(drt.restore(p["alt"], sources), raw)

    def test_missing_rejected(self):
        sources = [bytes(range(256)), bytes(reversed(range(256)))]
        info, packets = next(drt.build(self.binary, sources, (1, 4), False, [b"missing"]))
        self.assertGreater(info["missing_symbols"], 0)
        self.assertEqual(packets, {})

    def test_reject_invalid_packets(self):
        packet = self.result[0][1]["alt"]
        h = v10.HEADER.size
        for bad in (packet[:h-1], packet[:-1], packet+b"x", b"x"+packet[1:],
                    packet[:h]+b"\0", packet[:h]+b"\x81\x00"+packet[h+1:],
                    packet[:h]+b"\1\0\x04"+bytes(4), packet[:-4]+b"\xff"*4,
                    packet[:h]+b"\x80"*4, packet[:h]+b"\x01\x01"+packet[h+2:]):
            with self.assertRaises(ValueError):
                drt.restore(bad, self.sources)
        with self.assertRaises(ValueError):
            drt.restore(packet, self.sources[::-1])
        for run in ((0, 3, 1, 0), (0, 3, 16383, 16384), (0, 2, 1, 2)):
            with self.assertRaises(ValueError):
                drt.expand(run)

    def test_cli_no_overwrite(self):
        with tempfile.TemporaryDirectory() as folder:
            for name, data in zip(("a", "b", "recipe"), [*self.sources, self.result[0][1]["alt"]]):
                (Path(folder)/name).write_bytes(data)
            cmd = [sys.executable, str(ROOT/"drt_v11b.py"), "pulihkan", "recipe", "a", "b", "out"]
            for expected in (0, 1):
                proc = subprocess.run(cmd, cwd=folder, capture_output=True)
                self.assertEqual(proc.returncode, expected)
                self.assertEqual((Path(folder)/"out").read_bytes(), self.samples["formula"])


if __name__ == "__main__":
    unittest.main()
