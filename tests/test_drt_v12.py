from itertools import product
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import zlib

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import drt_v12 as drt
from tools.benchmark_v12 import demo

v10 = drt.v10


def reference(left, right, target, side):
    choices = [[(i, j) for i, j in product(range(len(left)), range(len(right)))
                if np.array_equal((left[i]+right[j]) % 64, block)] for block in target]
    pos = 0
    result = []
    while pos+2 < len(target):
        best = []
        for x, y in product(choices[pos], choices[pos+1]):
            pairs = [x, y]
            for options in choices[pos+2:]:
                expected = x[side]+len(pairs)*(y[side]-x[side])
                match = next((p for p in options if p[side] == expected), None)
                if match is None:
                    break
                pairs.append(match)
            if len(pairs) > len(best):
                best = pairs
        if len(best) >= 3:
            result.append((pos, len(best), best[0][side], best[1][side],
                           [p[1-side] for p in best]))
            pos += len(best)
        else:
            pos += 1
    return result


class TestV12(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        cls.binary = drt.compile_search(tmp.name)
        cls.sources, cls.samples = demo()
        cls.results = list(drt.build(cls.binary, cls.sources, (1, 4), False,
                                     list(cls.samples.values())))

    def test_both_sides_against_brute_force(self):
        rng = np.random.default_rng(12)
        a = np.array([[i, 63, 62, 63] for i in range(12)], dtype=np.uint8)
        b = np.array([[i, 62, 63, 63] for i in range(10)], dtype=np.uint8)
        t = (a[rng.integers(0, len(a), 60)] + b[rng.integers(0, len(b), 60)]) & 63
        t[6:11] = t[5]
        _, _, found = next(drt.search(self.binary, a, b, [t]))
        for side, runs in enumerate(found):
            actual = [(p, n, x, y, z.tolist()) for p, n, x, y, z in runs]
            self.assertEqual(actual, reference(a, b, t, side))

    def test_known_rules_and_partner_cost(self):
        for i, (mode, start, step, bits) in enumerate([("a3", 4000, 1, 14),
                                                       ("b3", 6000, -1, 15)]):
            info, packets = self.results[i]
            trace = []
            drt.restore(packets[mode], self.sources, trace.append)
            self.assertEqual(trace, [dict(start=0, length=4096, side=mode[0].upper(),
                                          first=start, step=step, partner_bits=bits)])
            self.assertEqual(info[mode]["partner_bytes"], bits*4096//8)
            self.assertEqual(info["best"], mode)

    def test_packet_accounting(self):
        for raw, (info, packets) in zip(self.samples.values(), self.results):
            self.assertEqual(len(packets[info["best"]]), min(map(len, packets.values())))
            for mode, packet in packets.items():
                self.assertEqual(drt.restore(packet, self.sources), raw)
                stats = info[mode]
                self.assertEqual(107 + sum(stats[k] for k in
                                 ("rule_bytes", "partner_bytes", "remaining_bytes")), len(packet))
                if mode.endswith("4"):
                    trace = []
                    drt.restore(packet, self.sources, trace.append)
                    self.assertTrue(all(r["length"] >= 4 for r in trace))

    def test_packed_stream_lengths(self):
        for width in drt.BITS:
            ranks = np.array([0, 1, 2**width-1], dtype=np.uint32)
            data = drt.pack(ranks, width)
            values, off = drt.unpack(data, 0, len(ranks), width)
            np.testing.assert_array_equal(values, ranks)
            self.assertEqual(off, len(data))
            with self.assertRaises(ValueError):
                drt.unpack(data[:-1]+b"\xff", 0, len(ranks), width)
            with self.assertRaises(ValueError):
                drt.pack(np.array([1 << width]), width)

    def test_compressed_layout(self):
        raw = self.samples["predict_a"]
        m = v10.Mixer(self.sources, (1, 4))
        rng = np.random.default_rng(1201)
        b = rng.integers(len(m.right), size=4096)
        first = (np.arange(4000,8096) << 14) | b
        runs = [(pos, 4, 4000+pos, 4001+pos, b[pos:pos+4]) for pos in range(0,4096,4)]
        packet, stats = drt.encode(raw, self.sources, (1,4), False, first, 0, runs)
        self.assertGreater(stats["layout_saved"], 0)
        self.assertEqual(drt.restore(packet, self.sources), raw)
        with self.assertRaises((ValueError, zlib.error)):
            drt.restore(packet[:112]+b"\xff"*12+packet[124:], self.sources)

    def test_partial_and_empty(self):
        for shape in drt.SHAPES:
            for raw in (b"Z", b"hello", bytes(range(74))):
                seq = np.pad(v10.symbols(raw), (0, 192-len(v10.symbols(raw))))
                import base64
                sources = [base64.b64decode(np.frombuffer(v10.ALPHABET, dtype=np.uint8)[x].tobytes())
                           for x in (np.ones(192, dtype=np.uint8), (seq+63) & 63)]
                (_, packets), (_, empty) = drt.build(self.binary, sources, shape, False, [raw,b""])
                for mode in drt.MODES:
                    self.assertEqual(drt.restore(packets[mode], sources), raw)
                    self.assertEqual(drt.restore(empty[mode], sources), b"")

    def test_corruption(self):
        packet = self.results[0][1]["a3"]
        h = v10.HEADER.size
        for invalid in (packet[:5], b"x"+packet[1:], packet[:-1], packet+b"x",
                        packet[:h]+b"\0", packet[:h]+b"\1\3\xff\xff\x70",
                        packet[:-3]+bytes([packet[-3]^1])+packet[-2:],
                        packet[:6]+b"\xff"+packet[7:]):
            with self.assertRaises(ValueError):
                drt.restore(invalid, self.sources)
        with self.assertRaises(ValueError):
            drt.restore(packet, self.sources[::-1])

    def test_cli_gap(self):
        with tempfile.TemporaryDirectory() as tmp:
            for name, data in zip(("a", "b", "raw"), [bytes(range(256)),
                                    bytes(reversed(range(256))), b"missing"]):
                (Path(tmp)/name).write_bytes(data)
            cmd = [sys.executable, str(ROOT/"drt_v12.py"), "buat", "raw", "a", "b", "packet"]
            proc = subprocess.run(cmd, cwd=tmp, capture_output=True)
            self.assertEqual(proc.returncode, 2, proc.stderr)
            self.assertFalse((Path(tmp)/"packet").exists())


if __name__ == "__main__":
    unittest.main()
