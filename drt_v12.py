#!/usr/bin/env python3
"""DRT V12. One arithmetic address stream and one explicit partner per tile."""
import argparse
import json
import lzma
from pathlib import Path
import subprocess
import sys
import tempfile
import zlib

import numpy as np

import drt_v10d as v10
from drt_v11b import SHAPES, MAX_TILES, compile_search, varint, read_int

BITS = (15, 14)
MODES = ("plain", "a3", "b3", "a4", "b4")


def search(binary, left, right, targets):
    if not 1 <= len(targets) <= 1024 or sum(map(len, targets)) > MAX_TILES:
        raise ValueError("Invalid batch size")
    data = [[len(left), len(right), len(targets)], v10.keys(left), v10.keys(right)]
    for t in targets:
        data.extend(([len(t)], v10.keys(t)))
    payload = b"".join(np.asarray(x, dtype=np.uint32).tobytes() for x in data)
    out = subprocess.run([str(binary), "--single"], input=payload,
                         stdout=subprocess.PIPE, check=True).stdout
    yield from parse_search(out, targets)


def parse_search(out, targets):
    words = np.frombuffer(out, dtype=np.uint32)
    pos = 0
    for t in targets:
        end = pos+2*len(t)
        counts, first = words[pos:end].reshape(len(t), 2).T
        pos = end
        sides = []
        if counts.all():
            for _ in range(2):
                end = pos+1+int(words[pos])
                pos += 1
                runs = []
                while pos < end:
                    start, n, x, y = map(int, words[pos:pos+4])
                    pos += 4
                    runs.append((start, n, x, y, words[pos:pos+n]))
                    pos += n
                if pos != end:
                    raise ValueError("Bad search result")
                sides.append(runs)
        yield counts, first, sides
    if pos != len(words):
        raise ValueError("Trailing search result")


def pack(values, width):
    if np.any(values >= 1 << width) or np.any(values < 0):
        raise ValueError("Rank overflow")
    bits = np.unpackbits(values.astype(">u2").view(np.uint8)).reshape(-1, 16)
    return np.packbits(bits[:, -width:].ravel()).tobytes()


def unpack(data, pos, n, width):
    end = pos+(n*width+7)//8
    if end > len(data):
        raise ValueError("Truncated rank stream")
    bits = np.unpackbits(np.frombuffer(data[pos:end], dtype=np.uint8))
    if bits[n*width:].any():
        raise ValueError("Nonzero padding")
    values = np.zeros((n, 16), dtype=np.uint8)
    values[:, -width:] = bits[:n*width].reshape(n, width)
    return np.packbits(values).view(">u2").astype(np.int64), end


def encode(raw, sources, shape, shuffle, first, side, runs):
    keep = np.ones(len(first), dtype=bool)
    cursor = 0
    table = bytearray()
    starts, partners = [], []
    if runs:
        table.extend(varint(len(runs)))
    for pos, length, x, y, free in runs:
        if pos < cursor or length < 3 or pos+length > len(first) or len(free) != length:
            raise ValueError("Invalid run")
        table.extend(varint(4*(pos-cursor)+min(3, length-3)))
        if length >= 6:
            table.extend(varint(length-6))
        starts.extend((x, y))
        partners.append(free)
        cursor = pos+length
        keep[pos:cursor] = False
    partner_bytes = layout_saved = 0
    if runs:
        compressed = zlib.compress(table, 9)
        compressed = varint(len(compressed)) + compressed
        if len(compressed) < len(table):
            layout_saved = len(table)-len(compressed)
            table = compressed
        table.extend(pack(np.asarray(starts), BITS[side]))
        stream = pack(np.concatenate(partners), BITS[1-side])
        partner_bytes = len(stream)
        table.extend(stream)
    base, _ = v10.encode(first[keep], raw, sources, shape, shuffle)
    header = list(v10.HEADER.unpack_from(base))
    header[0] = b"D12S"
    if runs:
        header[3] |= (side+1) << 4
        if layout_saved:
            header[3] |= 64
    tail = base[v10.HEADER.size:]
    packet = v10.HEADER.pack(*header) + table + tail
    stats = dict(runs=len(runs), predicted=int((~keep).sum()),
                 moving=sum(r[1] for r in runs if r[2] != r[3]),
                 longest=max((r[1] for r in runs), default=0),
                 rule_bytes=len(table)-partner_bytes, layout_saved=layout_saved,
                 partner_bytes=partner_bytes,
                 remaining_bytes=len(tail), recipe_bytes=len(packet))
    return packet, stats


def restore(packet, sources, trace=None):
    if len(packet) < v10.HEADER.size:
        raise ValueError("Short header")
    header = list(v10.HEADER.unpack_from(packet))
    magic, fmt, sh, flags, size = header[:5]
    side, codec = ((flags >> 4) & 3)-1, flags & 15
    if (magic != b"D12S" or fmt >= len(v10.SHAPES) or v10.SHAPES[fmt] not in SHAPES
            or flags & 128 or (flags & 64 and side < 0)
            or size > v10.LIMIT or sh > 1 or side > 1 or codec >= len(v10.CODECS)):
        raise ValueError("Invalid V12 header")
    shape = v10.SHAPES[fmt]
    symbols = (size*8+5)//6
    total = symbols + (-symbols) % (v10.WIDTH*shape[0])
    n = int(v10.tiles(np.arange(total) < symbols, shape).any(axis=1).sum())
    offset = v10.HEADER.size
    keep = np.ones(n, dtype=bool)
    ids = np.empty(n, dtype=np.uint32)
    if side >= 0:
        layout, ptr = packet, offset
        if flags & 64:
            length, offset = read_int(packet, offset)
            stream = zlib.decompressobj()
            # At most two four-byte integers per run and one count.
            layout = stream.decompress(packet[offset:offset+length], 8*(n//3)+5)
            if not stream.eof or stream.unused_data or offset+length > len(packet):
                raise ValueError("Invalid compressed layout")
            offset += length
            ptr = 0
        count, ptr = read_int(layout, ptr)
        if not 1 <= count <= n//3:
            raise ValueError("Invalid run count")
        cursor = 0
        lengths = np.empty(count, dtype=np.int64)
        for i in range(count):
            token, ptr = read_int(layout, ptr)
            start, length = cursor+(token >> 2), 3+(token & 3)
            if length == 6:
                extra, ptr = read_int(layout, ptr)
                length += extra
            cursor = start+length
            if cursor > n:
                raise ValueError("Run outside target")
            keep[start:cursor] = False
            lengths[i] = length
        if flags & 64:
            if ptr != len(layout):
                raise ValueError("Trailing layout data")
        else:
            offset = ptr
        starts, offset = unpack(packet, offset, count*2, BITS[side])
        predicted = int(lengths.sum())
        free, offset = unpack(packet, offset, predicted, BITS[1-side])
        x = starts[::2]
        steps = starts[1::2]-x
        last = x+(lengths-1)*steps
        if (last < 0).any() or (last >= v10.CAPS[side]).any():
            raise ValueError("Step outside address space")
        begin = lengths.cumsum()-lengths
        k = np.arange(predicted)-np.repeat(begin, lengths)
        fixed = np.repeat(x, lengths)+np.repeat(steps, lengths)*k
        a, b = (fixed, free) if side == 0 else (free, fixed)
        ids[~keep] = (a << 14) | b
    ids[keep] = v10.parse_ids(packet[offset:], codec, int(keep.sum()))
    header[0], header[3] = b"D10D", 0
    raw = v10.restore(v10.HEADER.pack(*header)+v10.bitpack(ids), sources)
    if trace is not None and side >= 0:
        for i, pos in enumerate(np.flatnonzero(~keep)[begin]):
            trace(dict(start=int(pos), length=int(lengths[i]), side="AB"[side],
                       first=int(x[i]), step=int(steps[i]), partner_bits=BITS[1-side]))
    return raw


def build(binary, sources, shape, shuffle, targets):
    if shape not in SHAPES or any(len(t) > v10.LIMIT for t in targets):
        raise ValueError("Unsupported shape or oversized target")
    m = v10.Mixer(sources, shape, shuffle)
    plans = [v10.target_tiles(t, shape) for t in targets]
    results = search(binary, m.left, m.right, [p[0] for p in plans])
    for raw, (_, weights), (counts, first, sides) in zip(targets, plans, results, strict=True):
        info = dict(tiles=len(first), missing_symbols=int(weights[counts == 0].sum()))
        packets = {}
        if sides:
            for mode in MODES:
                side = int(mode.startswith("b"))
                runs = [] if mode == "plain" else [r for r in sides[side] if r[1] >= int(mode[1])]
                if not runs and mode != "plain":
                    packets[mode], info[mode] = packets["plain"], info["plain"].copy()
                    continue
                packet, stats = encode(raw, sources, shape, shuffle, first, side, runs)
                if restore(packet, sources) != raw:
                    raise RuntimeError("Verification failed")
                packets[mode], info[mode] = packet, stats
            info["best"] = min(packets, key=lambda name: len(packets[name]))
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
            sub.add_argument("--mode", choices=("best", *MODES), default="best")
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
