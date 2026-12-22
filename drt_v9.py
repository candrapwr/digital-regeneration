#!/usr/bin/env python3
"""DRT V9: regenerate Base64 from numeric position recipes over 64 symbols.

Position streams are explicit encodings of the target, not claims of new
information. The alphabet is fixed and no external dictionary is needed.
"""
import argparse
import base64
import bz2
from array import array
from hashlib import sha256
import itertools
import json
import lzma
from pathlib import Path
import struct
import sys
import zlib

ALPHABET = b"ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/"
LIMIT = 8 * 1024 * 1024
HEADER = struct.Struct(">4sIBB32s")
CODECS = ("none", "zlib", "bz2", "lzma")
LAYOUTS = ("absolute", "remaining-id", "remaining-frequency",
           "absolute-sparse", "remaining-id-sparse", "remaining-frequency-sparse")
MODE_NAMES = ("delta", "run", "period", "rice")
# Original length uniquely determines the Base64 length with '=' omitted.
def symbol_count(n):
    return (8 * n + 5) // 6


def uint(n):
    if n < 0:
        raise ValueError("negative integer")
    b = bytearray()
    while n >= 128:
        b.append((n & 127) | 128)
        n >>= 7
    b.append(n)
    return bytes(b)


class Reader:
    def __init__(self, data):
        self.data = data
        self.i = 0

    def take(self, n):
        end = self.i + n
        if end > len(self.data):
            raise ValueError("truncated recipe")
        b = self.data[self.i:end]
        self.i = end
        return b

    def number(self):
        n = 0
        for shift in range(0, 35, 7):
            b = self.take(1)[0]
            n |= (b & 127) << shift
            if b < 128:
                return n
        raise ValueError("integer overflow")

    def done(self):
        if self.i != len(self.data):
            raise ValueError("extra recipe data")


def deltas(g):
    return b"".join(map(uint, g))


def runs(g):
    """Encode runs of identical gaps (APs), or a list of numeric gaps."""
    out = bytearray()
    pending = []

    def flush():
        if pending:
            out.extend(uint(2 * len(pending)))
            out.extend(deltas(pending))
            pending.clear()

    for x, group in itertools.groupby(g):
        count = sum(1 for _ in group)
        if count >= 3:
            flush()
            out.extend(uint(2 * count + 1))
            out.extend(uint(x))
        else:
            pending.extend([x] * count)
    flush()
    return bytes(out)


def period(g):
    """First location, then a periodic pattern of gaps (up to 32 terms)."""
    if len(g) < 4:
        return None
    tail = g[1:]
    for p in range(1, min(32, len(tail) // 2) + 1):
        if tail[0] == tail[p] and tail[p:] == tail[:-p]:
            return uint(g[0]) + uint(p) + deltas(tail[:p])
    return None


class Bits:
    def __init__(self):
        self.buf = bytearray()
        self.value = self.n = 0

    def put(self, v, n):
        self.value = (self.value << n) | v
        self.n += n
        while self.n >= 8:
            self.n -= 8
            self.buf.append((self.value >> self.n) & 255)
        self.value &= (1 << self.n) - 1

    def zeroes(self, n):
        # Avoid building huge integers for long unary quotients.
        if self.n + n < 8:
            self.put(0, n)
            return
        if self.n:
            fill = 8 - self.n
            self.put(0, fill)
            n -= fill
        self.buf.extend(bytes(n // 8))
        self.n = n % 8

    def finish(self):
        if self.n:
            self.buf.append(self.value << (8 - self.n))
        return bytes(self.buf)


class BitReader:
    def __init__(self, data):
        self.r = Reader(data)
        self.value = self.n = 0

    def get(self, n):
        while self.n < n:
            self.value = (self.value << 8) | self.r.take(1)[0]
            self.n += 8
        self.n -= n
        v = self.value >> self.n
        self.value &= (1 << self.n) - 1
        return v

    def done(self):
        self.r.done()
        if self.value:
            raise ValueError("nonzero padding bits")


def rice(g):
    if not g:
        return b"\0"
    # Minimize exact Rice bit count, including the cost of unary quotients.
    n = len(g)
    mean = sum(g) // n
    k = min(range(max(0, mean.bit_length() - 3), mean.bit_length() + 3),
            key=lambda k: n * (k + 1) + sum(x >> k for x in g))
    b = Bits()
    mask = (1 << k) - 1
    for x in g:
        b.zeroes(x >> k)
        b.put(1, 1)
        b.put(x & mask, k)
    return bytes([k]) + b.finish()


def record(g, optimized=True):
    options = [(0, deltas(g))]
    if optimized and g:
        p = period(g)
        if p is not None:
            options.append((2, p))
        options.extend([(1, runs(g)), (3, rice(g))])
    mode, data = min(options, key=lambda item: len(item[1]))
    return uint(len(g)) + bytes([mode]) + uint(len(data)) + data


def decode_gaps(mode, data, count, space):
    r = Reader(data)
    total = 0
    if mode == 0:
        for _ in range(count):
            yield r.number()
    elif mode == 1:
        while total < count:
            cmd = r.number()
            n = cmd >> 1
            if not 0 < n <= count - total:
                raise ValueError("invalid run length")
            if cmd & 1:
                yield from itertools.repeat(r.number(), n)
            else:
                for _ in range(n):
                    yield r.number()
            total += n
    elif mode == 2:
        if count < 2:
            raise ValueError("invalid period count")
        yield r.number()
        n = r.number()
        if not 1 <= n <= min(32, count - 1):
            raise ValueError("invalid period")
        seq = [r.number() for _ in range(n)]
        yield from itertools.islice(itertools.cycle(seq), count - 1)
    elif mode == 3:
        k = r.take(1)[0]
        if k > 30:
            raise ValueError("invalid Rice parameter")
        b = BitReader(data[r.i:])
        for _ in range(count):
            q = 0
            while not b.get(1):
                q += 1
                if q << k > space:
                    raise ValueError("Rice gap out of range")
            yield (q << k) + b.get(k)
        b.done()
        return
    else:
        raise ValueError("unknown formula")
    r.done()


def gap_list(seq, char):
    gaps = []
    prev = -1
    while True:
        p = seq.find(char, prev + 1)
        if p < 0:
            return gaps
        gaps.append(p - prev - 1)
        prev = p


def layout_recipes(s, layout):
    kind = layout % 3
    sparse = layout >= 3
    order = bytes(c for c in ALPHABET if c in s) if sparse else ALPHABET
    if kind == 2:
        order = bytes(sorted(order, key=lambda c: (s.count(bytes([c])), c)))
        ids = bytes(ALPHABET.index(c) for c in order)
        prefix = bytes([len(ids)]) + ids if sparse else ids
    elif sparse:
        mask = sum(1 << ALPHABET.index(c) for c in order)
        prefix = mask.to_bytes(8, "big")
    else:
        prefix = b""
    simple = bytearray(prefix)
    tuned = bytearray(prefix)
    remaining = s
    for char in order[:-1] if kind else order:
        char = bytes([char])
        gaps = gap_list(remaining, char)
        raw = record(gaps, False)
        better = record(gaps)
        simple.extend(raw)
        tuned.extend(better)
        if kind:
            remaining = remaining.replace(char, b"")
    return bytes(simple), bytes(tuned)


def wrap(data, codec):
    if codec == 0:
        return data
    if codec == 1:
        return zlib.compress(data, 9)
    if codec == 2:
        return bz2.compress(data, 9)
    return lzma.compress(data, preset=6)


def unwrap(payload, codec, cap):
    if codec == 0:
        if len(payload) > cap:
            raise ValueError("recipe exceeds bound")
        return payload
    decoder = (zlib.decompressobj() if codec == 1 else
               bz2.BZ2Decompressor() if codec == 2 else lzma.LZMADecompressor(memlimit=128 * 1024**2))
    data = decoder.decompress(payload, cap + 1)
    if len(data) > cap or not decoder.eof or decoder.unused_data:
        raise ValueError("invalid compressed position stream")
    return data


def restore(packet):
    if len(packet) < HEADER.size:
        raise ValueError("short header")
    magic, n, layout, codec, digest = HEADER.unpack_from(packet)
    if magic != b"DRT9" or n > LIMIT or layout >= len(LAYOUTS) or codec >= len(CODECS):
        raise ValueError("invalid header")
    size = symbol_count(n)
    r = Reader(unwrap(packet[HEADER.size:], codec, 8 * size + 2048))
    kind = layout % 3
    sparse = layout >= 3
    if kind == 2:
        count = r.take(1)[0] if sparse else 64
        order = r.take(count)
        if len(set(order)) != count or any(i >= 64 for i in order) or count > 64:
            raise ValueError("invalid alphabet permutation")
        order = bytes(ALPHABET[i] for i in order)
    elif sparse:
        mask = int.from_bytes(r.take(8), "big")
        order = bytes(c for i, c in enumerate(ALPHABET) if mask & (1 << i))
    else:
        order = ALPHABET
    if size and not order:
        raise ValueError("empty alphabet for nonempty target")
    result = bytearray(size)
    available = array("I", range(size)) if kind else None
    for char in order[:-1] if kind else order:
        count, mode, byte_count = r.number(), r.take(1)[0], r.number()
        space = len(available) if kind else size
        if count > space:
            raise ValueError("impossible symbol count")
        data = r.take(byte_count)
        prev = -1
        kept = array("I") if kind else None
        for gap in decode_gaps(mode, data, count, space):
            p = prev + 1 + gap
            if not 0 <= p < space:
                raise ValueError("position out of range")
            if kind:
                kept.extend(available[prev + 1:p])
                result[available[p]] = char
            elif result[p]:
                raise ValueError("overlapping positions")
            else:
                result[p] = char
            prev = p
        if kind:
            kept.extend(available[prev + 1:])
            available = kept
    if kind and order:
        for p in available:
            result[p] = order[-1]
    r.done()
    if 0 in result:
        raise ValueError("unfilled position")
    output = base64.b64decode(result + b"=" * (-size % 4), validate=True)
    if len(output) != n or base64.b64encode(output).rstrip(b"=") != result or sha256(output).digest() != digest:
        raise ValueError("output verification failed")
    return output


def create(target, plain=False):
    if len(target) > LIMIT:
        raise ValueError("file exceeds limit")
    s = base64.b64encode(target).rstrip(b"=")
    best_packet = None
    best_plain_packet = None
    details = {}
    digest = sha256(target).digest()
    for layout, layout_name in enumerate(LAYOUTS):
        for strategy, data in zip(("delta", "adaptive"), layout_recipes(s, layout)):
            base = HEADER.size + len(data)
            if best_plain_packet is None or base < len(best_plain_packet):
                best_plain_packet = HEADER.pack(b"DRT9", len(target), layout, 0, digest) + data
            details[layout_name + ":" + strategy + ":none"] = base
            for codec in range(1 if plain else len(CODECS)):
                payload = wrap(data, codec)
                h = HEADER.pack(b"DRT9", len(target), layout, codec, digest)
                packet = h + payload
                details[layout_name + ":" + strategy + ":" + CODECS[codec]] = len(packet)
                if best_packet is None or len(packet) < len(best_packet):
                    best_packet = packet
                    best_method = layout_name + ":" + strategy + ":" + CODECS[codec]
    if restore(best_packet) != target or restore(best_plain_packet) != target:
        raise RuntimeError("round trip failed")
    return best_packet, dict(original_bytes=len(target), base64_symbols=len(s), recipe_bytes=len(best_packet),
                             plain_bytes=len(best_plain_packet), method=best_method, candidates=details)


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="action", required=True)
    for action in ("buat", "pulihkan"):
        c = sub.add_parser(action)
        c.add_argument("input", type=Path)
        c.add_argument("output", type=Path)
        if action == "buat":
            c.add_argument("--plain", action="store_true", help="do not compress numeric recipes")
    a = p.parse_args(argv)
    try:
        with a.input.open("rb") as f:
            limit = LIMIT if a.action == "buat" else 12 * LIMIT
            data = f.read(limit + 1)
        if len(data) > limit:
            raise ValueError("input exceeds limit")
        if a.action == "buat":
            out, info = create(data, a.plain)
        else:
            out = restore(data)
            info = dict(output_bytes=len(out), sha256=sha256(out).hexdigest())
        with a.output.open("xb") as f:
            f.write(out)
        print(json.dumps(info))
        return 0
    except (OSError, ValueError, lzma.LZMAError, zlib.error) as exc:
        print(str(exc), file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
