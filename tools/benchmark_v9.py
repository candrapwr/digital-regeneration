"""V9 positional recipe comparison. Historic samples are optional."""
import argparse
import base64
import bz2
import csv
from hashlib import sha256
import json
import lzma
from pathlib import Path
import subprocess
import sys
import tempfile
import time
import zlib

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import drt_v9 as v9


def digest(value):
    return sha256(value).hexdigest()


def cases(archive):
    yield "periodic", base64.b64decode(b"ABAC" * 262144)
    # One localized perturbation in a deterministic mostly periodic target.
    changed = bytearray(b"ABAC" * 262144)
    for i in range(17, len(changed), 4093):
        changed[i] = ord("Z")
    yield "perturbed", base64.b64decode(changed)
    if archive:
        with (ROOT / "reports/history.csv").open(encoding="utf-8") as f:
            rows = [r for r in csv.DictReader(f) if r["stage"] == "peta-v7"]
        for row in rows:
            data = (archive / row["sample"]).read_bytes()
            if digest(data) != row["input_sha256"]:
                raise ValueError("historical input mismatch")
            yield row["sample"], data


def receiver(packet, target):
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        (folder / "recipe").write_bytes(packet)
        (folder / "drt_v9.py").write_bytes((ROOT / "drt_v9.py").read_bytes())
        subprocess.run([sys.executable, "-I", "drt_v9.py", "pulihkan", "recipe", "out"],
                       cwd=tmp, check=True, stdout=subprocess.PIPE)
        if (folder / "out").read_bytes() != target:
            raise RuntimeError("receiver mismatch")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--archive", type=Path, help="kamus_os_2 directory with historical targets")
    p.add_argument("--candidates", type=Path, help="write size of every tested recipe candidate")
    p.add_argument("--skip-controls", action="store_true")
    args = p.parse_args()
    with (ROOT / "reports/history.csv").open(encoding="utf-8") as f:
        v7 = {r["sample"]: r["recipe_bytes"] for r in csv.DictReader(f) if r["stage"] == "peta-v7"}
    with (ROOT / "reports/v8.csv").open(encoding="utf-8") as f:
        v8 = {r["sample"]: r["recipe_bytes"] for r in csv.DictReader(f) if r["k"] == "2"}
    fields = ("sample", "original_bytes", "base64_symbols", "v7_bytes", "v8_font_bytes",
              "v8_wallpaper_bytes", "v9_plain_bytes", "v9_best_bytes", "v9_method",
              "zlib_bytes", "bz2_bytes", "lzma_bytes", "identical", "input_sha256", "recipe_sha256")
    writer = csv.DictWriter(sys.stdout, fieldnames=fields, lineterminator="\n")
    writer.writeheader()
    all_candidates = {}
    for name, target in cases(args.archive):
        if args.skip_controls and name in ("periodic", "perturbed"):
            continue
        start = time.perf_counter()
        packet, info = v9.create(target)
        receiver(packet, target)
        all_candidates[name] = info["candidates"]
        writer.writerow(dict(sample=name, original_bytes=len(target), base64_symbols=info["base64_symbols"],
                             v7_bytes=v7.get(name, ""), v8_font_bytes=v8.get(name, ""),
                             v8_wallpaper_bytes=v8.get(name + "_png", ""), v9_plain_bytes=info["plain_bytes"],
                             v9_best_bytes=len(packet), v9_method=info["method"], zlib_bytes=len(zlib.compress(target, 9)),
                             bz2_bytes=len(bz2.compress(target, 9)), lzma_bytes=len(lzma.compress(target, preset=6)),
                             identical="yes", input_sha256=digest(target), recipe_sha256=digest(packet)))
        sys.stdout.flush()
        print(f"{name}: {len(packet)} byte ({info['method']}); {time.perf_counter()-start:.2f}s", file=sys.stderr)
    if args.candidates:
        args.candidates.write_text(json.dumps(all_candidates, indent=2) + "\n")


if __name__ == "__main__":
    main()
