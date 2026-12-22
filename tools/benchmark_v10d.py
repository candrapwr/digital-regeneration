"""Reproduce the V10-D controls and optionally evaluate the V9 archive."""
import argparse
import base64
import csv
from hashlib import sha256
from pathlib import Path
import subprocess
import sys
import tempfile

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import drt_v10d as drt


def digest(x):
    return sha256(x).hexdigest()


def demo():
    sources = [bytes(range(256)), bytes(reversed(range(256)))]
    shape = (3, 3)
    a, b = [drt.dictionary(x, shape, i) for i, x in enumerate(sources)]
    block = (a[0] + b[1]) & 63
    seq = drt.flatten(np.tile(block, (1024, 1)), shape)
    alphabet = np.frombuffer(drt.ALPHABET, dtype=np.uint8)
    good = base64.b64decode(alphabet[seq].tobytes())
    seq[0] = (seq[0] + 1) % 64
    gap = base64.b64decode(alphabet[seq].tobytes())
    return sources, {"demo": good, "gap": gap}


def receiver(packet, sources):
    # Fresh working directory and interpreter. No target argument or file.
    with tempfile.TemporaryDirectory() as tmp:
        for name, data in zip(("a", "b", "packet"), [*sources, packet]):
            (Path(tmp) / name).write_bytes(data)
        subprocess.run([sys.executable, str(ROOT / "drt_v10d.py"), "pulihkan",
                        "packet", "a", "b", "out"], cwd=tmp, check=True,
                       stdout=subprocess.DEVNULL)
        return (Path(tmp) / "out").read_bytes()


def run(sources, samples):
    for shuffled in (False, True):
        for shape in drt.SHAPES:
            label = "%dx%d" % shape
            print(list(samples), label, "shuffle", shuffled, file=sys.stderr, flush=True)
            mixer = drt.Mixer(sources, shape, shuffled)
            for (name, raw), (info, packet) in zip(samples.items(),
                    mixer.build(list(samples.values())), strict=True):
                if packet is not None and receiver(packet, sources) != raw:
                    raise RuntimeError("Receiver mismatch")
                yield dict(sample=name, shape=label, shuffled=int(shuffled),
                           original_bytes=len(raw), **info,
                           coverage_pct="%.8f" % (info["covered"] * 100 / info["symbols"]),
                           receiver_identical="yes" if packet is not None else "",
                           input_sha256=digest(raw), a_sha256=digest(sources[0]),
                           b_sha256=digest(sources[1]),
                           recipe_sha256=digest(packet) if packet is not None else "")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--demo-dir", type=Path)
    p.add_argument("--archive", type=Path, help="A/kamus.bin, teks, lisensi, foto, acak")
    p.add_argument("--wallpaper", type=Path)
    args = p.parse_args()
    if bool(args.archive) != bool(args.wallpaper):
        p.error("--archive and --wallpaper must be used together")
    sources, samples = demo()
    if args.demo_dir:
        args.demo_dir.mkdir(parents=True, exist_ok=False)
        for name, data in zip(("a", "b", "demo", "gap"), [*sources, *samples.values()]):
            (args.demo_dir / name).write_bytes(data)
    rows = list(run(sources, samples))
    if args.archive:
        sources = [drt.read(args.archive / "A/kamus.bin", drt.BOOK_LIMIT),
                   drt.read(args.wallpaper, drt.BOOK_LIMIT)]
        with (ROOT / "reports/v9.csv").open() as f:
            hashes = {r["sample"]: r["input_sha256"] for r in csv.DictReader(f)}
        samples = {x: drt.read(args.archive / x, drt.LIMIT)
                   for x in ("teks", "lisensi", "foto", "acak")}
        for name, raw in samples.items():
            if digest(raw) != hashes[name]:
                raise ValueError("V9 sample mismatch: " + name)
        rows.extend(run(sources, samples))
    fields = list(dict.fromkeys(k for row in rows for k in row))
    writer = csv.DictWriter(sys.stdout, fields, lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)


if __name__ == "__main__":
    main()
