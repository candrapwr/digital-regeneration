"""Reproduce V8 controls, optionally using the four archived inputs from V7."""

import argparse
import csv
from hashlib import sha256
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import drt_v8 as drt


def digest(data):
    return sha256(data).hexdigest()


def samples(archive, wallpaper):
    book = (ROOT / "examples/kamus_v8.txt").read_bytes()
    yield "cookbook", (ROOT / "examples/pesan_v8.txt").read_bytes(), book
    yield "repeat", b"abcdefgh" * 512, b"000abcdefgh111"
    yield "gap", b"abcdefgh!abcdefgh", b"000abcdefgh111"
    yield "overlap", b"abcdefghi", b"abcdefgh|bcdefghi"
    if archive is None:
        return
    other = drt.read(wallpaper, drt.BOOK_LIMIT) if wallpaper else None
    book = (archive / "A/kamus.bin").read_bytes()
    with (ROOT / "reports/history.csv").open(encoding="utf-8") as stream:
        rows = [r for r in csv.DictReader(stream) if r["stage"] == "peta-v7"]
    if len(rows) != 4:
        raise ValueError("Expected four historical targets")
    for row in rows:
        target = (archive / row["sample"]).read_bytes()
        if (digest(target), digest(book)) != (row["input_sha256"], row["book_sha256"]):
            raise ValueError("Historical input mismatch: " + row["sample"])
        yield row["sample"], target, book
        if other is not None:
            yield row["sample"] + "_png", target, other


def check_receiver(packet, book, k, target):
    # Separate process and directory, on one machine. No target argument or file.
    with tempfile.TemporaryDirectory() as tmp:
        receiver = Path(tmp)
        (receiver / "book").write_bytes(book)
        (receiver / "recipe").write_bytes(packet)
        (receiver / "drt_v8.py").write_bytes((ROOT / "drt_v8.py").read_bytes())
        subprocess.run([sys.executable, "-I", "drt_v8.py", "pulihkan",
                        "recipe", "book", "out", "--min", str(k)],
                       cwd=tmp, stdout=subprocess.PIPE, check=True)
        if (receiver / "out").read_bytes() != target:
            raise RuntimeError("Receiver mismatch")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path, help="Directory containing A/kamus.bin and samples")
    parser.add_argument("--wallpaper", type=Path, help="Second dictionary for the same four inputs")
    args = parser.parse_args()
    if args.wallpaper and not args.archive:
        parser.error("--wallpaper requires --archive")
    seen = set()
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(["sample", "k", "target_bytes", "covered_bytes", "missing_bytes",
                     "coverage_pct", "records", "recipe_bytes", "receiver_identical",
                     "input_sha256", "book_sha256", "recipe_sha256"])
    for name, target, book in samples(args.archive, args.wallpaper):
        fingerprint = digest(book)
        if fingerprint not in seen:
            seen.add(fingerprint)
            pairs = len(set(zip(book, memoryview(book)[1:])))
            print(f"{fingerprint}  bytes={len(book)}  pairs={pairs}", file=sys.stderr)
        # A per-byte substitution control is measured but never serialized.
        alphabet = set(book)
        covered = sum(value in alphabet for value in target)
        writer.writerow([name, 1, len(target), covered, len(target) - covered,
                         round(100 * covered / len(target), 6), "", "", "",
                         digest(target), digest(book), ""])
        for k in drt.MINIMA:
            info, packet = drt.create(target, book, k)
            if packet is not None:
                check_receiver(packet, book, k, target)
            writer.writerow([name, k, len(target), info["covered_bytes"],
                             info["missing_bytes"], info["coverage_pct"], info["records"],
                             info["recipe_bytes"], "yes" if packet else "",
                             digest(target), digest(book), digest(packet) if packet else ""])
            sys.stdout.flush()


if __name__ == "__main__":
    main()
