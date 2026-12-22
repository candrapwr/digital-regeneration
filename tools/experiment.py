#!/usr/bin/env python3
"""Controlled V7 experiment. The decoder gets a dictionary and a recipe only."""
import argparse
import csv
import hashlib
from collections import Counter
from pathlib import Path
import random
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
PROGRAM = ROOT / "peta_base64_v7.py"
START = 1536
LENGTH = 4096


def digest(data):
    return hashlib.sha256(data).hexdigest()


def fixtures():
    """All three books have the same number of occurrences of every byte."""
    rng = random.Random(12345)
    original = bytes(rng.randrange(256) for _ in range(8192))
    target = original[START:START + LENGTH]
    near = bytearray(original)
    for j, i in enumerate(rng.sample(range(START, START + LENGTH), 41)):
        k = j
        while near[k] == near[i]:
            k += 41
        if k >= START:
            raise RuntimeError("No distinct byte available in prefix")
        near[k], near[i] = near[i], near[k]
    shuffled = bytearray(original)
    rng.shuffle(shuffled)
    return target, {"exact": original, "41-swaps": bytes(near), "shuffled": bytes(shuffled)}


def cli(folder, *args):
    command = [sys.executable, "-B", "-S", "-X", "utf8", str(PROGRAM), *args]
    call = subprocess.run(command, cwd=folder, capture_output=True, encoding="utf-8")
    if call.returncode:
        raise RuntimeError(call.stdout + call.stderr)


def run():
    target, books = fixtures()
    results = []
    with tempfile.TemporaryDirectory() as tmp:
        for name, book in books.items():
            if Counter(books["exact"]) != Counter(book):
                raise RuntimeError("Histogram mismatch")
            sender = Path(tmp) / name / "A"
            receiver = Path(tmp) / name / "B"
            for folder in (sender, receiver):
                folder.mkdir(parents=True)
                (folder / "book.bin").write_bytes(book)
            (sender / "input.bin").write_bytes(target)
            cli(sender, "buat", "input.bin", "book.bin", "recipe.p64", "--peta")
            packet = (sender / "recipe.p64").read_bytes()
            (receiver / "recipe.p64").write_bytes(packet)
            cli(receiver, "pulihkan", "recipe.p64", "book.bin", "out.bin")
            recovered = (receiver / "out.bin").read_bytes()
            if recovered != target:
                raise RuntimeError("Recovery failed for " + name)
            same = sum(a == b for a, b in zip(target, book[START:START + LENGTH]))
            results.append(dict(case=name, target_bytes=len(target), book_bytes=len(book),
                                equal_at_offset=same, recipe_bytes=len(packet),
                                saved_bytes=len(target) - len(packet), identical="yes",
                                format=packet[:4].decode("ascii"),
                                target_sha256=digest(target), book_sha256=digest(book),
                                recipe_sha256=digest(packet)))
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--csv", type=Path, help="Optional new CSV path")
    args = parser.parse_args()
    rows = run()
    print("case          same at offset   recipe bytes  saved bytes   identical")
    for row in rows:
        print("{case:<13} {equal_at_offset:>14} {recipe_bytes:>14} "
              "{saved_bytes:>12}   {identical}".format(**row))
    if args.csv:
        with args.csv.open("x", encoding="utf-8", newline="") as output:
            writer = csv.DictWriter(output, fieldnames=list(rows[0]), lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)


if __name__ == "__main__":
    main()
