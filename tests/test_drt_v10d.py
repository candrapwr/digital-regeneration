import base64
import bz2
import lzma
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
import zlib

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import drt_v10d as drt
from tools.benchmark_v10d import demo


class V10DTests(unittest.TestCase):
    def test_matrix_order(self):
        for shape in drt.SHAPES:
            h, w = shape
            seq = np.arange(2 * h * 96)
            blocks = drt.tiles(seq, shape)
            self.assertEqual(blocks[0].tolist(), [96*i+j for i in range(h) for j in range(w)])
            np.testing.assert_array_equal(drt.flatten(blocks, shape), seq)
            for n in (0, 1, 2, 3, 72, 73, 144, 145, 216, 217):
                raw = bytes(range(n))
                blocks, valid = drt.target_tiles(raw, shape)
                self.assertTrue(np.all(valid > 0))
                self.assertEqual(sum(valid), len(base64.b64encode(raw).rstrip(b"=")))

    def test_search_against_brute_force(self):
        rng = np.random.default_rng(10)
        for shape in drt.SHAPES:
            d = drt.cells(shape)
            a = rng.integers(0, 64, (70, d), dtype=np.uint8)
            b = rng.integers(0, 64, (11, d), dtype=np.uint8)
            a[0] = a[1] = b[0] = 63
            expected = {}
            for i, x in enumerate(a):
                for j, y in enumerate(b):
                    v = sum(((int(s)+int(t)) % 64) << (7*k)
                            for k, (s, t) in enumerate(zip(x[::-1], y[::-1])))
                    expected.setdefault(v, (i << 14) | j)
            wanted = np.array(sorted(set(expected) | {0}), dtype=np.uint64)
            expected_ids = [expected.get(int(v), -1) for v in wanted]
            np.testing.assert_array_equal(drt.search(wanted, a, b), expected_ids)
            with patch.object(drt, "bucket", np.zeros_like):
                np.testing.assert_array_equal(drt.search(wanted, a, b), expected_ids)

    def test_packing(self):
        ids = np.array([0, 1, 16383, 16384, 2**29-1], dtype=np.uint32)
        packed = drt.bitpack(ids)
        np.testing.assert_array_equal(drt.parse_ids(packed, 0, len(ids)), ids)
        with self.assertRaises(ValueError):
            drt.unpack(packed[:-1] + b"\xff", len(ids))
        stream = np.stack([ids >> 14, ids & 16383]).astype(">u2").tobytes()
        for i, compressor in enumerate((zlib.compress, bz2.compress, lzma.compress), 1):
            compressed = compressor(stream)
            np.testing.assert_array_equal(drt.parse_ids(compressed, i, len(ids)), ids)
            for invalid in (compressed + b"x", compressed[:-1], compressor(stream * 2)):
                with self.assertRaises(ValueError):
                    drt.parse_ids(invalid, i, len(ids))

    def test_positive_and_gap(self):
        sources, samples = demo()
        mixer = drt.Mixer(sources, (3, 3))
        (info, recipe), (gap, missing) = mixer.build(list(samples.values()))
        trace = []
        self.assertEqual(drt.restore(recipe, sources, lambda *a: trace.append(a)), samples["demo"])
        self.assertEqual(trace, [(i, 0, 1) for i in range(1024)])
        self.assertEqual(info["covered"], 9216)
        self.assertEqual(gap["missing"], 9)
        self.assertIsNone(missing)
        self.assertEqual(recipe, next(mixer.build([samples["demo"]]))[1])

    def test_corruption_and_wrong_sources(self):
        sources, samples = demo()
        packet = next(drt.Mixer(sources, (3, 3)).build([samples["demo"]]))[1]
        for s in (sources[::-1], [sources[0]] * 2, [sources[0], b"x"]):
            with self.assertRaises(ValueError):
                drt.restore(packet, s)
        for bad in (b"", b"x"+packet[1:], packet[:-1], packet+b"x",
                    packet[:80]+bytes([packet[80]^1])+packet[81:]):
            with self.assertRaises((ValueError, zlib.error, OSError, lzma.LZMAError)):
                drt.restore(bad, sources)
        with self.assertRaises(ValueError):
            drt.Mixer([sources[0]] * 2)
        with self.assertRaises(ValueError):
            drt.dictionary(bytes(512), (3, 3), 0)

    def test_shuffled(self):
        sources, _ = demo()
        for shape in drt.SHAPES:
            m = drt.Mixer(sources, shape, True)
            out = (m.left[2] + m.right[5]) % 64
            seq = drt.flatten(np.tile(out, (96 // shape[1], 1)), shape)
            target = base64.b64decode(np.frombuffer(drt.ALPHABET, dtype=np.uint8)[seq].tobytes())
            for raw in (target, b""):
                packet = next(m.build([raw]))[1]
                self.assertEqual(drt.restore(packet, sources), raw)

    def test_partial_last_tile(self):
        # One source contributes 1 everywhere, the other supplies its complement.
        for shape in drt.SHAPES:
            width = drt.WIDTH * shape[0]
            for raw in (b"Z", b"Xx", bytes(range(120))):
                seq = np.pad(drt.symbols(raw), (0, -len(drt.symbols(raw)) % width))
                a = np.ones(len(seq), dtype=np.uint8)
                b = (seq + 63) & 63
                sources = [base64.b64decode(np.frombuffer(drt.ALPHABET, dtype=np.uint8)[x].tobytes())
                           for x in (a, b)]
                packet = next(drt.Mixer(sources, shape).build([raw]))[1]
                self.assertEqual(drt.restore(packet, sources), raw)

    def test_cli_fails_closed(self):
        sources, samples = demo()
        with tempfile.TemporaryDirectory() as tmp:
            for name, raw in zip(("a", "b", "demo", "gap"), [*sources, *samples.values()]):
                (Path(tmp)/name).write_bytes(raw)
            def make(name):
                return subprocess.run([sys.executable, str(ROOT / "drt_v10d.py"), "buat",
                                       name, "a", "b", "packet", "--shape", "3x3"],
                                      cwd=tmp, capture_output=True).returncode
            self.assertEqual(make("gap"), 2)
            packet = Path(tmp)/"packet"
            self.assertFalse(packet.exists())
            self.assertEqual(make("demo"), 0)
            data = packet.read_bytes()
            self.assertEqual(make("demo"), 1)
            self.assertEqual(packet.read_bytes(), data)


if __name__ == "__main__":
    unittest.main()
