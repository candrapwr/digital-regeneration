#!/usr/bin/env python3
"""DRT V11-B. Search alternative pairs for simultaneous arithmetic runs."""
import argparse
import json
import lzma
from pathlib import Path
import struct
import subprocess
import sys
import tempfile
import zlib

import numpy as np

import drt_v10d as v10

ROOT = Path(__file__).resolve().parent
SHAPES = ((2, 2), (1, 4))
RUN_FLAG = 128
MAX_TILES = 4_000_000


def compile_search(directory):
    binary = Path(directory) / "v11b_search"
    subprocess.run(["c++", "-std=c++17", "-O3", str(ROOT / "tools/v11b_search.cpp"),
                    "-o", str(binary)], check=True)
    return binary


def search(binary, left, right, targets):
    """One exhaustive pair enumeration per set of tables, no cross-file runs."""
    if not 1 <= len(targets) <= 1024 or sum(map(len, targets)) > MAX_TILES:
        raise ValueError("Too many targets or tiles for one batch")
    data = [np.array([len(left), len(right), len(targets)], dtype=np.uint32),
            v10.keys(left), v10.keys(right)]
    for t in targets:
        data.extend(([len(t)], v10.keys(t)))
    payload = b"".join(np.asarray(part, dtype=np.uint32).tobytes() for part in data)
    reply = subprocess.run([str(binary)], input=payload, stdout=subprocess.PIPE,
                           check=True).stdout
    words = np.frombuffer(reply, dtype=np.uint32)
    for t in targets:
        counts, first = words[:2*len(t)].reshape(-1, 2).T
        words = words[2*len(t):]
        runs = []
        if counts.all():
            for _ in range(2):
                n = int(words[0])
                runs.append(words[1:1+4*n].reshape(-1, 4).tolist())
                words = words[1+4*n:]
        yield counts, first, runs
    if words.size:
        raise RuntimeError("Unexpected search output")


def varint(x):
    data = bytearray()
    while x >= 128:
        data.append(128 | (x & 127))
        x >>= 7
    data.append(x)
    return data


def read_int(data, pos):
    x = 0
    for i in range(4):
        if pos >= len(data):
            raise ValueError("Truncated formula")
        v = data[pos]
        pos += 1
        x |= (v & 127) << (7 * i)
        if v < 128:
            if i and not v:
                raise ValueError("Noncanonical integer")
            return x, pos
    raise ValueError("Formula integer overflow")


def expand(run):
    _, length, x, y = run
    if max(x, y) >= 1 << 29 or length < 3:
        raise ValueError("Invalid formula")
    a, b = x >> 14, x & 16383
    da, db = (y >> 14) - a, (y & 16383) - b
    if not (0 <= a + (length-1)*da < 32768 and 0 <= b + (length-1)*db < 16384):
        raise ValueError("Formula out of range")
    return (x + np.arange(length, dtype=np.int64)*(y-x)).astype(np.uint32)


def encode(raw, sources, shape, shuffle, first, runs):
    """Store runs separately and encode the remaining address pairs as in V10-D."""
    cursor = 0
    keep = np.ones(len(first), dtype=bool)
    table = bytearray()
    if runs:
        table.extend(varint(len(runs)))
    for pos, length, x, y in runs:
        if pos < cursor or length < 3 or pos+length > len(first):
            raise ValueError("Bad run interval")
        table.extend(varint(pos-cursor))
        table.extend(varint((length << 1) | int(x != y)))
        table.extend(struct.pack(">I", x))
        if x != y:
            table.extend(struct.pack(">I", y))
        cursor = pos + length
        keep[pos:cursor] = False
    plain, _ = v10.encode(first[keep], raw, sources, shape, shuffle)
    header = list(v10.HEADER.unpack_from(plain))
    header[0] = b"D11B"
    if table:
        header[3] |= RUN_FLAG
    return v10.HEADER.pack(*header) + table + plain[v10.HEADER.size:]


def restore(packet, sources, trace=None):
    if len(packet) < v10.HEADER.size:
        raise ValueError("Truncated header")
    header = list(v10.HEADER.unpack_from(packet))
    magic, fmt, sh, codec, size = header[:5]
    if (magic != b"D11B" or fmt >= len(v10.SHAPES) or v10.SHAPES[fmt] not in SHAPES
            or sh > 1 or size > v10.LIMIT or (codec & 127) >= len(v10.CODECS)):
        raise ValueError("Invalid D11B header")
    shape = v10.SHAPES[fmt]
    symbols = (size*8 + 5)//6
    total = symbols + (-symbols) % (v10.WIDTH * shape[0])
    n = int(v10.tiles(np.arange(total) < symbols, shape).any(axis=1).sum())
    cursor, offset = 0, v10.HEADER.size
    ids = np.empty(n, dtype=np.uint32)
    keep = np.ones(n, dtype=bool)
    if codec & RUN_FLAG:
        count, offset = read_int(packet, offset)
        if not 1 <= count <= n//3:
            raise ValueError("Invalid formula count")
        for _ in range(count):
            gap, offset = read_int(packet, offset)
            tag, offset = read_int(packet, offset)
            start, length = cursor + gap, tag >> 1
            cursor = start + length
            end = offset + (8 if tag & 1 else 4)
            if cursor > n or end > len(packet):
                raise ValueError("Invalid formula bounds")
            x = struct.unpack_from(">I", packet, offset)[0]
            y = struct.unpack_from(">I", packet, offset+4)[0] if tag & 1 else x
            if tag & 1 and x == y:
                raise ValueError("Redundant formula step")
            offset = end
            ids[start:cursor] = expand((start, length, x, y))
            keep[start:cursor] = False
            if trace is not None:
                trace(dict(start=start, length=length, a=x >> 14, b=x & 16383,
                           da=(y >> 14)-(x >> 14), db=(y & 16383)-(x & 16383)))
    ids[keep] = v10.parse_ids(packet[offset:], codec & 127, int(keep.sum()))
    # Reuse the checked V10-D synthesis and canonical padding checks. The
    # receiver never runs the pair search or reads a target file.
    header[0], header[3] = b"D10D", 0
    return v10.restore(v10.HEADER.pack(*header) + v10.bitpack(ids), sources)


def stats(runs, first):
    changed = 0
    for run in runs:
        pos, length = run[:2]
        changed += int(np.count_nonzero(expand(run) != first[pos:pos+length]))
    return dict(runs=len(runs), run_tiles=sum(r[1] for r in runs),
                longest=max((r[1] for r in runs), default=0),
                moving_tiles=sum(r[1] for r in runs if r[2] != r[3]),
                changed=changed)


def build(binary, sources, shape, shuffle, targets):
    if shape not in SHAPES or any(len(t) > v10.LIMIT for t in targets):
        raise ValueError("Unsupported shape or oversized target")
    mixer = v10.Mixer(sources, shape, shuffle)
    plans = [v10.target_tiles(t, shape) for t in targets]
    results = search(binary, mixer.left, mixer.right, [p[0] for p in plans])
    for raw, (_, weights), (counts, first, runs) in zip(targets, plans, results, strict=True):
        info = dict(tiles=len(first), missing_symbols=int(weights[counts == 0].sum()),
                    multiple=int((counts > 1).sum()), pair_count=int(counts.sum()))
        if not runs:
            yield info, {}
            continue
        packets = {}
        for name, spans in zip(("plain", "first", "alt"), ([], *runs), strict=True):
            if not spans:
                packet = packets.get("plain")
            else:
                packet = None
            if packet is None:
                packet = encode(raw, sources, shape, shuffle, first, spans)
                if restore(packet, sources) != raw:
                    raise RuntimeError("Verification failed: " + name)
            packets[name] = packet
            info[name + "_bytes"] = len(packet)
            if name != "plain":
                info.update({name+"_"+k: v for k, v in stats(spans, first).items()})
        info["best"] = min(packets, key=lambda k: len(packets[k]))
        yield info, packets


def main():
    p = argparse.ArgumentParser(description=__doc__)
    actions = p.add_subparsers(dest="action", required=True)
    for name in ("buat", "pulihkan", "audit"):
        sub = actions.add_parser(name)
        for arg in ("input", "a", "b"):
            sub.add_argument(arg, type=Path)
        if name != "audit":
            sub.add_argument("output", type=Path)
        if name == "buat":
            sub.add_argument("--shape", choices=("2x2", "1x4"), default="2x2")
            sub.add_argument("--shuffle", action="store_true")
            sub.add_argument("--mode", choices=("best", "plain", "first", "alt"), default="best")
    args = p.parse_args()
    try:
        sources = [v10.read(x, v10.BOOK_LIMIT) for x in (args.a, args.b)]
        if args.action == "buat":
            shape = tuple(map(int, args.shape.split("x")))
            raw = v10.read(args.input, v10.LIMIT)
            with tempfile.TemporaryDirectory() as tmp:
                info, packets = next(build(compile_search(tmp), sources, shape, args.shuffle, [raw]))
            if not packets:
                print(json.dumps(info))
                return 2
            selected = info["best"] if args.mode == "best" else args.mode
            info["selected"] = selected
            result = packets[selected]
        else:
            trace = (lambda row: print(json.dumps(row))) if args.action == "audit" else None
            result = restore(v10.read(args.input, v10.LIMIT*4 + 4096), sources, trace)
            info = dict(output_bytes=len(result), sha256=v10.sha256(result).hexdigest())
        if args.action != "audit":
            with args.output.open("xb") as f:
                f.write(result)
        print(json.dumps(info))
        return 0
    except (OSError, ValueError, subprocess.CalledProcessError, zlib.error, lzma.LZMAError) as exc:
        print(str(exc), file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
