"""DRT V11-B synthetic controls and optional comparison with the V10-D archive."""
import argparse
import base64
import csv
from pathlib import Path
import subprocess
import sys
import tempfile

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import drt_v11b as drt
from drt_v10d import ALPHABET, Mixer, read, BOOK_LIMIT, LIMIT, sha256


def digest(data):
    return sha256(data).hexdigest()


def demo():
    sources = [np.random.default_rng(seed).bytes(24576) for seed in (1101, 1102)]
    m = Mixer(sources, (1, 4))
    # Positive control. The target is intentionally derived from the materials.
    seq = ((m.left[4000:8096] + m.right[6000:1904:-1]) & 63).ravel()
    raw = base64.b64decode(np.frombuffer(ALPHABET, dtype=np.uint8)[seq].tobytes())
    # Same blocks and frequency, different order.
    scrambled = np.random.default_rng(1103).permutation(
        np.frombuffer(raw, dtype=np.uint8).reshape(-1, 3), axis=0).tobytes()
    return sources, {"formula": raw, "permuted": scrambled}


def verify_receiver(packet, sources, raw):
    with tempfile.TemporaryDirectory() as tmp:
        for name, data in zip(("a", "b", "packet"), [*sources, packet]):
            (Path(tmp)/name).write_bytes(data)
        subprocess.run([sys.executable, str(ROOT/"drt_v11b.py"), "pulihkan",
                        "packet", "a", "b", "out"], cwd=tmp, check=True,
                       stdout=subprocess.DEVNULL)
        if (Path(tmp)/"out").read_bytes() != raw:
            raise RuntimeError("Receiver output differs")


def measure(binary, sources, samples, shape, shuffle, old=None):
    label = "%dx%d" % shape
    print(list(samples), label, "shuffle", shuffle, file=sys.stderr, flush=True)
    results = drt.build(binary, sources, shape, shuffle, list(samples.values()))
    for (name, raw), (info, packets) in zip(samples.items(), results, strict=True):
        if not packets:
            raise RuntimeError("Incomplete benchmark target: " + name)
        original = b"D10D" + packets["plain"][4:]
        if old is not None:
            row = old[name, label, str(int(shuffle))]
            for key, data in zip(("a", "b", "input", "recipe"), [*sources, raw, original]):
                if row[key+"_sha256"] != digest(data):
                    raise ValueError("V10-D mismatch: " + name + " " + key)
        for packet in packets.values():
            verify_receiver(packet, sources, raw)
        best = packets[info["best"]]
        yield dict(sample=name, shape=label, shuffled=int(shuffle),
                   original_bytes=len(raw), **info, best_bytes=len(best),
                   alt_minus_plain=len(packets["alt"])-len(original),
                   receiver_identical="all", input_sha256=digest(raw),
                   a_sha256=digest(sources[0]), b_sha256=digest(sources[1]),
                   v10d_sha256=digest(original),
                   **{k+"_sha256": digest(v) for k, v in packets.items()})


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--demo-dir", type=Path)
    p.add_argument("--archive", type=Path)
    p.add_argument("--wallpaper", type=Path)
    args = p.parse_args()
    if bool(args.archive) != bool(args.wallpaper):
        p.error("--archive and --wallpaper must be used together")
    sources, samples = demo()
    if args.demo_dir:
        args.demo_dir.mkdir(parents=True, exist_ok=False)
        for name, data in zip(("a", "b", *samples), [*sources, *samples.values()]):
            (args.demo_dir/name).write_bytes(data)
    with tempfile.TemporaryDirectory() as tmp:
        binary = drt.compile_search(tmp)
        rows = list(measure(binary, sources, samples, (1, 4), False))
        if args.archive:
            sources = [read(args.archive/"A/kamus.bin", BOOK_LIMIT),
                       read(args.wallpaper, BOOK_LIMIT)]
            samples = {x: read(args.archive/x, LIMIT)
                       for x in ("teks", "lisensi", "foto", "acak")}
            with (ROOT/"reports/v10d.csv").open() as stream:
                old = {(r["sample"], r["shape"], r["shuffled"]): r
                       for r in csv.DictReader(stream)}
            for shuffle in (False, True):
                for shape in drt.SHAPES:
                    rows.extend(measure(binary, sources, samples, shape, shuffle, old))
    writer = csv.DictWriter(sys.stdout, list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)


if __name__ == "__main__":
    main()
