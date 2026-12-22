"""DRT V12 synthetic controls and optional comparison with the V11-B archive."""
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
import drt_v12 as drt
from drt_v10d import ALPHABET, Mixer, read, BOOK_LIMIT, LIMIT, sha256


def digest(data):
    return sha256(data).hexdigest()


def demo():
    sources = [np.random.default_rng(seed).bytes(24576) for seed in (1101, 1102)]
    m = Mixer(sources, (1, 4))
    rng = np.random.default_rng(1201)
    def make(a, b):
        seq = ((m.left[a] + m.right[b]) & 63).ravel()
        return base64.b64decode(np.frombuffer(ALPHABET, dtype=np.uint8)[seq].tobytes())
    a = np.arange(4000, 8096)
    b = np.arange(6000, 1904, -1)
    free_b = rng.integers(len(m.right), size=len(a))
    free_a = rng.integers(len(m.left), size=len(b))
    return sources, {"predict_a": make(a, free_b), "predict_b": make(free_a, b),
                     "both": make(a, b), "neither": make(free_a, free_b)}


def verify_receiver(packet, sources, raw):
    with tempfile.TemporaryDirectory() as tmp:
        for name, data in zip(("a", "b", "packet"), [*sources, packet]):
            (Path(tmp)/name).write_bytes(data)
        subprocess.run([sys.executable, str(ROOT/"drt_v12.py"), "pulihkan",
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
        original = b"D11B" + packets["plain"][4:]
        if old is not None:
            row = old[name, label, str(int(shuffle))]
            for key, data in zip(("a", "b", "input", "plain"), [*sources, raw, original]):
                if row[key+"_sha256"] != digest(data):
                    raise ValueError("V11-B mismatch: " + name + " " + key)
        for mode, packet in packets.items():
            verify_receiver(packet, sources, raw)
            yield dict(sample=name, shape=label, shuffled=int(shuffle), mode=mode,
                       original_bytes=len(raw), tiles=info["tiles"], **info[mode],
                       v11b_best_bytes=row["best_bytes"] if old is not None else "",
                       delta_plain=len(packet)-len(original), best=info["best"],
                       receiver_identical="yes", input_sha256=digest(raw),
                       a_sha256=digest(sources[0]), b_sha256=digest(sources[1]),
                       recipe_sha256=digest(packet))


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
            with (ROOT/"reports/v11b.csv").open() as stream:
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
