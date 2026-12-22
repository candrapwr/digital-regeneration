"""Run V13 on random files only. Pass --compare-v12 for the matched baseline."""
import argparse
import csv
import os
from pathlib import Path
import subprocess
import sys
import tempfile

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import drt_v10d as base
import drt_v12 as v12
import drt_v13 as v13

SIZES = (1, 4, 16, 64, 128, 256, 512, 1024, 2048, 4096, 8192)


def prepare(folder, sources, shape):
    tables = [base.dictionary(s, shape, i) for i, s in enumerate(sources)]
    for table, name in zip(tables, ("left", "right")):
        base.keys(table).astype(np.uint32).tofile(folder/name)
    return tables


def receive(binary, shape):
    td = Path.cwd()
    sources = [(td/k).read_bytes() for k in ("a", "b")]
    tables = prepare(td, sources, shape)
    subprocess.run([binary], check=True)
    order = np.fromfile("order", dtype=np.uint32)
    for p in td.glob("*.d13"):
        raw = v13.restore(p.read_bytes(), shape, sources, tables, order)
        p.with_suffix(".out").write_bytes(raw)


def baseline(binary, sources, shape, samples):
    sizes = {}
    # Keep each batch within V11-B's four-million-tile limit.
    for batch in (SIZES[:-2], SIZES[-2:-1], SIZES[-1:]):
        targets = [samples[k] for k in batch]
        results = v12.build(binary, sources, shape, False, targets)
        for k, (info, packets) in zip(batch, results, strict=True):
            if not packets:
                raise RuntimeError("Missing V12 block")
            packet = packets[info["best"]]
            with tempfile.TemporaryDirectory() as tmp:
                td = Path(tmp)
                for name, data in zip(("a", "b", "packet"), [*sources, packet]):
                    (td/name).write_bytes(data)
                subprocess.run([sys.executable, str(ROOT/"drt_v12.py"), "pulihkan",
                                "packet", "a", "b", "out"], cwd=td, check=True,
                               stdout=subprocess.DEVNULL)
                if (td/"out").read_bytes() != samples[k]:
                    raise RuntimeError("V12 mismatch")
            sizes[k] = len(packet)
    return sizes


def send(folder, receiver, samples, sources, label, old):
    rows = []
    for k, raw in samples.items():
        ids = np.fromfile(folder/f"{k}.ids", dtype=np.uint32)
        runs = np.fromfile(folder/f"{k}.runs", dtype=np.uint32).reshape(-1, 4).tolist()
        for mode in range(4):
            data, stats = v13.packet(raw, label, sources, ids, runs, mode)
            (receiver/f"{k}-{mode}.d13").write_bytes(data)
            rows.append(dict(kib=k, shape="%dx%d" % label, mode=mode,
                             input_sha256=v13.digest(raw).hex(), tiles=len(ids),
                             **stats, exact=True, v12_bytes=old.get(k, "")))
    return rows


def check(rows, receiver, samples):
    for row in rows:
        path = receiver/("%d-%d.out" % (row["kib"], row["mode"]))
        if path.read_bytes() != samples[row["kib"]]:
            raise RuntimeError("V13 mismatch")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("a", type=Path)
    p.add_argument("b", type=Path)
    p.add_argument("--samples", type=Path, help="Reuse a folder of random files named by KiB")
    p.add_argument("--compare-v12", action="store_true")
    args = p.parse_args()
    sources = [base.read(path, base.BOOK_LIMIT) for path in (args.a, args.b)]
    if sources[0] == sources[1]:
        p.error("Use two distinct materials")
    samples = {}
    for k in SIZES:
        raw = (base.read(args.samples/str(k), k*1024) if args.samples else os.urandom(k*1024))
        if len(raw) != k*1024:
            p.error(f"Expected {k} KiB")
        samples[k] = raw
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp).resolve()
        binary = root/"transform"
        subprocess.run(["c++", "-std=c++20", "-O3", str(ROOT/"tools/v13_transform.cpp"),
                        "-o", str(binary)], check=True)
        if args.compare_v12:
            old_binary = v12.compile_search(root)
        rows = []
        for shape in v13.SHAPES:
            label = "%dx%d" % shape
            old = baseline(old_binary, sources, shape, samples) if args.compare_v12 else {}
            folder, receiver = root/label, root/(label+"-receiver")
            folder.mkdir()
            receiver.mkdir()
            prepare(folder, sources, shape)
            for name, data in zip(("a", "b"), sources):
                (receiver/name).write_bytes(data)
            for k, data in samples.items():
                tiles = base.target_tiles(data, shape)[0]
                base.keys(tiles).astype(np.uint32).tofile(folder/f"{k}.keys")
            subprocess.run([binary, *map(str, SIZES)], cwd=folder, check=True)
            batch = send(folder, receiver, samples, sources, shape, old)
            subprocess.run([sys.executable, str(Path(__file__).resolve()), "_receive",
                            binary, label], cwd=receiver, check=True)
            check(batch, receiver, samples)
            rows.extend(batch)
        writer = csv.DictWriter(sys.stdout, list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    if len(sys.argv) == 4 and sys.argv[1] == "_receive":
        receive(sys.argv[2], tuple(map(int, sys.argv[3].split("x"))))
    else:
        main()
