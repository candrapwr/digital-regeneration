#!/usr/bin/env python3
"""Replay the 32 archived recipes. Run from the distribution with its local data."""
import argparse
import csv
import hashlib
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]


def sha(data):
    return hashlib.sha256(data).hexdigest()


def require(ok, label):
    if not ok:
        raise ValueError(label)


class Archive:
    def __init__(self, folder):
        self.base = (folder / "data").resolve()
        with (folder / "catalog.csv").open(encoding="utf-8", newline="") as inp:
            self.items = {r["path"]: r for r in csv.DictReader(inp)}

    def get(self, name):
        r = self.items[name]
        src = (self.base / r["stored_as"]).resolve()
        require(self.base in src.parents, "Outside archive")
        data = src.read_bytes()
        require(len(data) == int(r["bytes"]) and sha(data) == r["sha256"], name)
        return data


def cli(program, folder, *args):
    call = subprocess.run([sys.executable, "-B", "-X", "utf8", str(program), *args],
                          cwd=folder, capture_output=True, encoding="utf-8")
    if call.returncode:
        raise RuntimeError(call.stderr + call.stdout)


def replay(archive, regenerate=False):
    with (ROOT / "reports" / "history.csv").open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    require(len({(r["stage"], r["sample"]) for r in rows}) == len(rows) == 32,
            "Expected 32 independent stage/sample pairs")
    tool = ROOT / "peta_base64_v7.py"
    book = archive.get("kamus_os_2/B/kamus.bin")
    require(book == archive.get("kamus_os_2/A/kamus.bin"), "A and B differ")
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        (tmp / "book.bin").write_bytes(book)
        book_id = sha(book)
        for row in rows:
            stage, name = row["stage"], row["sample"]
            source = archive.get("kamus_os_2/" + name)
            packet = archive.get(row["archive_path"])
            require(sha(source) == row["input_sha256"], "Bad input")
            require(sha(packet) == row["recipe_sha256"], "Bad recipe")
            require(book_id == row["book_sha256"], "Bad reference")
            require(len(packet) == int(row["recipe_bytes"]), "Bad recorded size")
            require(len(source) == int(row["input_bytes"]), "Bad original size")
            require(len(source) - len(packet) == int(row["saved_bytes"]), "Bad difference")
            require(packet[:4].decode("ascii") == row["format"], "Bad format")
            tag = stage + "-" + name
            (tmp / (tag + ".packet")).write_bytes(packet)
            decoder = ROOT / "legacy" / "kamus_os.py" if stage == "kamus-os" else tool
            cli(decoder, tmp, "pulihkan", tag + ".packet", "book.bin", tag + ".out")
            require((tmp / (tag + ".out")).read_bytes() == source, tag)
            print(f"{tag:<19} {len(packet):>8} bytes   OK", flush=True)
            if stage == "peta-v7" and regenerate:
                (tmp / (tag + ".source")).write_bytes(source)
                cli(tool, tmp, "buat", tag + ".source", "book.bin", tag + ".new")
                cli(tool, tmp, "pulihkan", tag + ".new", "book.bin", tag + ".new.out")
                new = (tmp / (tag + ".new")).read_bytes()
                require((tmp / (tag + ".new.out")).read_bytes() == source, tag)
                print(f"  V7 regenerated {len(new)} bytes, same packet = {new == packet}", flush=True)
    print(f"{len(rows)} recipes decoded and compared byte for byte.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path, nargs="?", default=ROOT.parent / "arsip-lokal")
    parser.add_argument("--rerun-v7", action="store_true", help="Also encode all four V7 inputs again")
    args = parser.parse_args()
    if not (args.archive / "catalog.csv").is_file():
        parser.error("Local archive missing. For the public repository use tools/experiment.py.")
    replay(Archive(args.archive), args.rerun_v7)


if __name__ == "__main__":
    main()
