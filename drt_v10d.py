#!/usr/bin/env python3
"""DRT V10-D. Synthesize Base64 tiles by adding two local tiles modulo 64."""
import argparse
import base64
import bz2
from hashlib import sha256
import json
import lzma
from pathlib import Path
import struct
import sys
import zlib

import numpy as np

ALPHABET = b"ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/"
TO_IDS = bytes.maketrans(ALPHABET, bytes(range(64)))
WIDTH = 96
SHAPES = ((2, 2), (2, 3), (3, 3), (1, 4))
LIMIT = 8 << 20
BOOK_LIMIT = 64 << 20
HEADER = struct.Struct(">4sBBBI32s32s32s")
CODECS = ("packed", "zlib", "bz2", "lzma")
# Rank fields use 15 and 14 bits. Table order is fixed before seeing a target.
CAPS = (32768, 16384)
SEEDS = (7103, 7109)


def read(path, cap):
    with Path(path).open("rb") as stream:
        raw = stream.read(cap + 1)
    if len(raw) > cap:
        raise ValueError("Input exceeds limit")
    return raw


def symbols(data):
    raw = base64.b64encode(data).rstrip(b"=").translate(TO_IDS)
    return np.frombuffer(raw, dtype=np.uint8)


def cells(shape):
    return shape[0] * shape[1]


def tiles(flat, shape):
    h, w = shape
    return (flat.reshape(-1, h, WIDTH // w, w).transpose(0, 2, 1, 3)
            .reshape(-1, h * w))


def flatten(blocks, shape):
    h, w = shape
    return (blocks.reshape(-1, WIDTH // w, h, w).transpose(0, 2, 1, 3)
            .reshape(-1))


def target_tiles(data, shape):
    seq = symbols(data)
    extra = (-len(seq)) % (WIDTH * shape[0])
    full = np.pad(seq, (0, extra))
    valid = tiles(np.arange(len(full)) < len(seq), shape).sum(axis=1)
    # Entirely empty tiles are predictable and carry no address.
    active = valid > 0
    return tiles(full, shape)[active], valid[active]


def keys(blocks):
    # One spare bit per lane prevents carry from changing a neighbour.
    out = np.zeros(len(blocks), dtype=np.uint64)
    for column in blocks.T:
        out = (out << 7) | column.astype(np.uint64)
    return out


def dictionary(data, shape, side, shuffled=False):
    if len(data) > BOOK_LIMIT:
        raise ValueError("Dictionary too large")
    seq = symbols(data)
    if shuffled:
        seq = seq.copy()
        np.random.Generator(np.random.PCG64(SEEDS[side])).shuffle(seq)
    unit = shape[0] * WIDTH
    seq = seq[:len(seq) // unit * unit]
    # Read complete rows in batches. Drop all-zero tiles, then keep the
    # first distinct tiles in raster order. Offsets refer to these ranks.
    known = set()
    chosen = []
    step = unit * 512
    for i in range(0, len(seq), step):
        batch = tiles(seq[i:i + step], shape)
        for row, key in zip(batch, keys(batch).tolist()):
            if key and key not in known:
                known.add(key)
                chosen.append(row.copy())
                if len(chosen) == CAPS[side]:
                    return np.array(chosen)
    if not chosen:
        raise ValueError("No complete nonzero dictionary tiles")
    return np.array(chosen)


def bucket(k):
    # Only a prefilter. Search always checks the entire key afterwards.
    return (k * np.uint64(11400714819323198485)) >> 40


def search(wanted, left, right):
    """First lexicographic pair for each sorted unique key, -1 if absent."""
    if left.shape[1] != right.shape[1]:
        raise ValueError("Unequal tile dimensions")
    answer = np.full(len(wanted), -1, np.int32)
    if not len(wanted):
        return answer
    a, b = keys(left), keys(right)
    mask = np.uint64(sum(63 << (7 * i) for i in range(left.shape[1])))
    live = np.zeros(1 << 24, dtype=bool)
    live[bucket(wanted)] = True
    remaining = len(wanted)
    for start in range(0, len(a), 64):
        if not remaining:
            break
        summed = ((a[start:start + 64, None] + b) & mask).ravel()
        pos = np.flatnonzero(live[bucket(summed)])
        if not len(pos):
            continue
        values = summed[pos]
        indexes = np.searchsorted(wanted, values)
        indexes = np.minimum(indexes, len(wanted) - 1)
        valid = (wanted[indexes] == values) & (answer[indexes] == -1)
        distinct, first = np.unique(indexes[valid], return_index=True)
        locations = pos[valid][first]
        answer[distinct] = ((start + locations // len(b)) << 14) | (locations % len(b))
        remaining -= len(distinct)
        # Refresh from all unresolved keys so collisions cannot hide a tile.
        if len(distinct) and remaining and (start // 64) % 32 == 0:
            live.fill(False)
            live[bucket(wanted[answer < 0])] = True
    return answer


def bitpack(ids):
    bits = np.unpackbits(ids.astype(">u4").view(np.uint8)).reshape(-1, 32)
    return np.packbits(bits[:, 3:].reshape(-1)).tobytes()


def unpack(raw, n):
    if len(raw) != (n * 29 + 7) // 8:
        raise ValueError("Wrong address length")
    bits = np.unpackbits(np.frombuffer(raw, dtype=np.uint8))
    if bits[n * 29:].any():
        raise ValueError("Nonzero address padding")
    lanes = np.zeros((n, 32), dtype=np.uint8)
    lanes[:, 3:] = bits[:n * 29].reshape(n, 29)
    return np.packbits(lanes).view(">u4").astype(np.uint32)


def encode(ids, raw, sources, shape, shuffled):
    """Only address pairs, plus integrity and format metadata."""
    if np.any(ids < 0) or np.any(ids >= (1 << 29)):
        raise ValueError("Missing or invalid pair")
    packed = bitpack(ids)
    by_rank = np.stack([ids >> 14, ids & 16383]).astype(">u2").tobytes()
    options = [packed, zlib.compress(by_rank, 9), bz2.compress(by_rank),
               lzma.compress(by_rank, preset=6)]
    codec = min(range(len(options)), key=lambda i: len(options[i]))
    header = HEADER.pack(b"D10D", SHAPES.index(shape), int(shuffled), codec, len(raw),
                         *(sha256(x).digest() for x in (*sources, raw)))
    return header + options[codec], len(header) + len(packed)


def parse_ids(payload, codec, n):
    if not codec:
        return unpack(payload, n)
    decompress = (zlib.decompressobj() if codec == 1 else
                  bz2.BZ2Decompressor() if codec == 2 else
                  lzma.LZMADecompressor(memlimit=128 << 20))
    data = decompress.decompress(payload, 4 * n + 1)
    if len(data) != 4 * n or not decompress.eof or decompress.unused_data:
        raise ValueError("Invalid address stream")
    a, b = np.frombuffer(data, dtype=">u2").reshape(2, n).astype(np.uint32)
    if np.any(a >= CAPS[0]) or np.any(b >= CAPS[1]):
        raise ValueError("Rank field overflow")
    return (a << 14) | b


def restore(packet, sources, trace=None):
    if len(packet) < HEADER.size:
        raise ValueError("Truncated header")
    magic, fmt, sh, codec, n, aid, bid, digest = HEADER.unpack_from(packet)
    if (magic != b"D10D" or fmt >= len(SHAPES) or sh > 1 or codec >= len(CODECS)
            or n > LIMIT):
        raise ValueError("Invalid D10D header")
    if [sha256(x).digest() for x in sources] != [aid, bid] or aid == bid:
        raise ValueError("Wrong or identical dictionaries")
    shape = SHAPES[fmt]
    size = (8 * n + 5) // 6
    total = size + (-size) % (WIDTH * shape[0])
    active = tiles(np.arange(total) < size, shape).any(axis=1)
    ids = parse_ids(packet[HEADER.size:], codec, int(active.sum()))
    left, right = [dictionary(data, shape, i, sh) for i, data in enumerate(sources)]
    a, b = ids >> 14, ids & 16383
    if np.any(a >= len(left)) or np.any(b >= len(right)):
        raise ValueError("Rank outside local dictionary")
    grid = np.zeros((len(active), cells(shape)), dtype=np.uint8)
    grid[active] = (left[a] + right[b]) & 63
    out = flatten(grid, shape)
    if out[size:].any():
        raise ValueError("Nonzero matrix padding")
    s = np.frombuffer(ALPHABET, dtype=np.uint8)[out[:size]].tobytes()
    raw = base64.b64decode(s + b"=" * (-size % 4), validate=True)
    if base64.b64encode(raw).rstrip(b"=") != s or sha256(raw).digest() != digest:
        raise ValueError("Reconstruction mismatch")
    if trace is not None:
        for i, x, y in zip(np.flatnonzero(active), a, b):
            trace(int(i), int(x), int(y))
    return raw


class Mixer:
    def __init__(self, sources, shape=(2, 2), shuffled=False):
        if shape not in SHAPES or len(sources) != 2 or sources[0] == sources[1]:
            raise ValueError("Expected two distinct sources and a supported shape")
        self.sources, self.shape, self.shuffled = sources, shape, shuffled
        self.left, self.right = [dictionary(d, shape, i, shuffled)
                                 for i, d in enumerate(sources)]

    def build(self, targets):
        """Batch targets share search work. Each gets an independent recipe."""
        if any(len(t) > LIMIT for t in targets):
            raise ValueError("Target too large")
        plans = [target_tiles(t, self.shape) for t in targets]
        all_keys = [keys(blocks) for blocks, _ in plans]
        wanted = np.unique(np.concatenate(all_keys))
        pairs = search(wanted, self.left, self.right)
        for raw, (blocks, weights), k in zip(targets, plans, all_keys):
            ids = pairs[np.searchsorted(wanted, k)]
            count = int(weights.sum())
            covered = int(weights[ids >= 0].sum())
            info = dict(symbols=count, tiles=len(k), matched=int((ids >= 0).sum()),
                        covered=covered, missing=count - covered,
                        left=len(self.left), right=len(self.right),
                        a_only=int(weights[np.isin(k, keys(self.left))].sum()),
                        b_only=int(weights[np.isin(k, keys(self.right))].sum()),
                        unique_pairs=len(np.unique(ids[ids >= 0])))
            packet = None
            if np.all(ids >= 0):
                packet, packed = encode(ids, raw, self.sources, self.shape, self.shuffled)
                info.update(recipe_bytes=len(packet), packed_bytes=packed,
                            codec=CODECS[HEADER.unpack_from(packet)[3]])
                if restore(packet, self.sources) != raw:
                    raise RuntimeError("Verification failed")
            yield info, packet


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    for name in ("buat", "pulihkan", "audit"):
        sub = commands.add_parser(name)
        for arg in ("input", "a", "b"):
            sub.add_argument(arg, type=Path)
        if name != "audit":
            sub.add_argument("output", type=Path)
        if name == "buat":
            sub.add_argument("--shape", choices=["%dx%d" % s for s in SHAPES], default="2x2")
            sub.add_argument("--shuffle", action="store_true")
    args = parser.parse_args()
    try:
        sources = [read(args.a, BOOK_LIMIT), read(args.b, BOOK_LIMIT)]
        if args.action == "buat":
            shape = tuple(map(int, args.shape.split("x")))
            mixer = Mixer(sources, shape, args.shuffle)
            info, result = next(mixer.build([read(args.input, LIMIT)]))
            if result is None:
                print(json.dumps(info))
                return 2
        else:
            trace = (lambda i, a, b: print(json.dumps(dict(tile=i, a=a, b=b))))
            result = restore(read(args.input, 2 * LIMIT + 4096), sources,
                             trace if args.action == "audit" else None)
            info = dict(output_bytes=len(result), sha256=sha256(result).hexdigest())
        if args.action != "audit":
            with args.output.open("xb") as f:
                f.write(result)
        print(json.dumps(info))
        return 0
    except (OSError, ValueError, zlib.error, lzma.LZMAError) as exc:
        print(str(exc), file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
