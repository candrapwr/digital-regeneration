#!/usr/bin/env python3
"""DRT V8. Exact coverage by disjoint dictionary ranges, with no literal opcode."""

import argparse
from array import array
from hashlib import sha256
import json
from pathlib import Path
import struct
import sys

# A packet contains a header, zero or more (offset, length, copies) records,
# then a checksum of those bytes. The checksum never contributes to output.
HEADER = struct.Struct(">4sBI32s")
SPAN = struct.Struct(">IHH")
DIGEST = 32
MINIMA = (2, 4, 8)
LIMIT = 8 * 1024 * 1024
BOOK_LIMIT = 128 * 1024 * 1024
PACKET_LIMIT = HEADER.size + LIMIT // 2 * SPAN.size + DIGEST


def read(path, limit):
    with Path(path).open("rb") as stream:
        data = stream.read(limit + 1)
    if len(data) > limit:
        raise ValueError(f"{path} melebihi batas {limit} byte")
    return data


def match_ranges(target, book, k):
    """For each start store a longest match capped at 2k-1 and its first offset.

    A longer range always splits into a k-byte range and another legal range.
    Therefore this cap preserves exact coverage, not necessarily minimum cost.
    """
    n = len(target)
    lengths = bytearray(n)
    offsets = array("I", [0]) * n
    starts = range(n - k + 1)
    for width in range(k, min(n, len(book), 2 * k - 1) + 1):
        needed = {target[i:i + width] for i in starts}
        if not needed:
            break
        hits = {}
        if len(needed) < 12:
            for key in needed:
                pos = book.find(key)
                if pos >= 0:
                    hits[key] = pos
        else:
            for pos in range(len(book) - width + 1):
                key = book[pos:pos + width]
                if key in needed:
                    hits[key] = pos
                    needed.remove(key)
                    if not needed:
                        break
        if not hits:
            break
        for i in starts:
            pos = hits.get(target[i:i + width])
            if pos is not None:
                lengths[i] = width
                offsets[i] = pos
        # Both overlapping width-byte windows must match somewhere.
        starts = array("I", (i for i in starts if i + width < n
                            and lengths[i] == width and lengths[i + 1] == width))
    return lengths, offsets


def plan(target, book, k):
    """Maximize covered bytes over non-overlapping spans. A zero choice is a gap."""
    if k not in MINIMA:
        raise ValueError("Minimum V8 harus 2, 4, atau 8")
    lengths, offsets = match_ranges(target, book, k)
    n = len(target)
    best = array("I", [0]) * (n + 1)
    choices = bytearray(n)
    for i in range(n - 1, -1, -1):
        score = best[i + 1]
        for width in range(k, lengths[i] + 1):
            candidate = width + best[i + width]
            if candidate >= score:
                score = candidate
                choices[i] = width
        best[i] = score
    return best[0], choices, offsets


def adjacent(choices, offsets):
    """Combine contiguous dictionary ranges when they fit a record."""
    i = 0
    while i < len(choices):
        size = choices[i]
        if not size:
            raise ValueError("Cakupan tidak lengkap")
        off = offsets[i]
        i += size
        while (i < len(choices) and choices[i] and offsets[i] == off + size
               and size + choices[i] <= 65535):
            size += choices[i]
            i += choices[i]
        yield off, size


def records(choices, offsets):
    """Run-length encode equal adjacent references."""
    previous = None
    count = 0
    for span in adjacent(choices, offsets):
        if span == previous and count < 65535:
            count += 1
        else:
            if previous is not None:
                yield (*previous, count)
            previous, count = span, 1
    if previous is not None:
        yield (*previous, count)


def restore(packet, book, minimum=2):
    """Only book slices can be written. Validate bounds before every expansion."""
    if minimum not in MINIMA or len(book) > BOOK_LIMIT:
        raise ValueError("Batas atau kamus tidak valid")
    body_size = len(packet) - DIGEST
    if (body_size < HEADER.size or len(packet) > PACKET_LIMIT
            or (body_size - HEADER.size) % SPAN.size):
        raise ValueError("Panjang paket tidak valid")
    body = memoryview(packet)[:body_size]
    if sha256(body).digest() != packet[body_size:]:
        raise ValueError("Checksum paket salah")
    magic, k, n, book_id = HEADER.unpack_from(body)
    if magic != b"DRT8" or k not in MINIMA or k < minimum or n > LIMIT:
        raise ValueError("Header atau batas minimum ditolak")
    if sha256(book).digest() != book_id:
        raise ValueError("Kamus berbeda")
    out = bytearray()
    for off, size, count in SPAN.iter_unpack(body[HEADER.size:]):
        if size < k or off + size > len(book) or not count or size * count > n - len(out):
            raise ValueError("Rujukan tidak valid")
        out.extend(book[off:off + size] * count)
    if len(out) != n:
        raise ValueError("Panjang keluaran salah")
    return bytes(out)


def create(target, book, k=2):
    if len(target) > LIMIT or len(book) > BOOK_LIMIT:
        raise ValueError("Target atau kamus terlalu besar")
    n = len(target)
    covered, choices, offsets = plan(target, book, k)
    result = dict(k=k, target_bytes=n, covered_bytes=covered, missing_bytes=n - covered,
                  coverage_pct=round(100 * covered / n, 6) if n else 100.0,
                  recipe_bytes=None, records=None, identical=None)
    if covered != n:
        return result, None
    body = bytearray(HEADER.pack(b"DRT8", k, n, sha256(book).digest()))
    for record in records(choices, offsets):
        body.extend(SPAN.pack(*record))
    count = (len(body) - HEADER.size) // SPAN.size
    body.extend(sha256(body).digest())
    packet = bytes(body)
    if restore(packet, book, k) != target:
        raise RuntimeError("Verifikasi byte gagal")
    result.update(recipe_bytes=len(packet), records=count, identical=True)
    return result, packet


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="cmd", required=True)
    for name in ("buat", "pulihkan", "audit"):
        sub = commands.add_parser(name)
        sub.add_argument("input", type=Path, help="target (buat) atau resep")
        sub.add_argument("kamus", type=Path)
        if name != "audit":
            sub.add_argument("output", type=Path)
        else:
            sub.add_argument("--trace", action="store_true",
                             help="tampilkan satu baris JSON per rujukan sebelum ringkasan")
        sub.add_argument("--min", type=int, choices=MINIMA, default=2,
                         help="batas minimum panjang rujukan dalam byte")
    args = parser.parse_args(argv)
    try:
        book = read(args.kamus, BOOK_LIMIT)
        if args.cmd == "buat":
            info, data = create(read(args.input, LIMIT), book, args.min)
            if data is None:
                print(json.dumps(info))
                return 2
        else:
            packet = read(args.input, PACKET_LIMIT)
            data = restore(packet, book, args.min)
            info = dict(k=HEADER.unpack_from(packet)[1], output_bytes=len(data),
                        records=(len(packet) - HEADER.size - DIGEST) // SPAN.size,
                        literal_bytes=0, output_sha256=sha256(data).hexdigest())
        if args.cmd == "audit" and args.trace:
            cursor = 0
            spans = memoryview(packet)[HEADER.size:-DIGEST]
            for off, size, copies in SPAN.iter_unpack(spans):
                print(json.dumps(dict(output_offset=cursor, book_offset=off,
                                      length=size, copies=copies)))
                cursor += size * copies
        if args.cmd != "audit":
            with args.output.open("xb") as stream:
                stream.write(data)
        print(json.dumps(info))
        return 0
    except (OSError, ValueError) as exc:
        print(str(exc), file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
