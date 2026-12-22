"""DRT V13 experiment. Rank local sums and optionally predict consecutive tiles."""
import base64
from hashlib import sha256
import struct

import numpy as np

import drt_v10d as base
from drt_v11b import varint, read_int

SHAPES = ((1, 4), (2, 2))


def digest(raw):
    return sha256(raw).digest()


def packet(raw, shape, sources, ids, runs, mode):
    """Mode 0 uses ranks, 1 walks pairs, 2 adds feedback, 3 allows both."""
    if shape not in SHAPES or mode not in range(4) or len(raw) > base.LIMIT:
        raise ValueError("Invalid shape, mode or target size")
    spans = []
    last = 0
    for pos, n, pair, code in runs:
        if pos < last or not mode & (1 << (code >> 2)):
            continue
        spans.append((pos, n, pair, code))
        last = pos+n
    header = base.HEADER.pack(b'D13T', base.SHAPES.index(shape), mode, 0, len(raw),
                              *(digest(s) for s in sources), digest(raw))
    body = bytearray()
    if mode:
        body.extend(varint(len(spans)))
    keep = np.ones(len(ids), dtype=bool)
    end = 0
    for pos, n, pair, code in spans:
        body.extend(varint(2*(pos-end)+int(n > 2)))
        if n > 2:
            body.extend(varint(n-3))
        body.extend(struct.pack('>I', (pair << 3) | code))
        end = pos+n
        keep[pos:end] = False
    descriptors = len(body)
    body.extend(ids[keep].astype('>u4').view('u1').reshape(-1, 4)[:, 1:].tobytes())
    return header+body, dict(runs=len(spans), covered=int((~keep).sum()),
                             maxlen=max((r[1] for r in spans), default=0),
                             spec=descriptors, bytes=len(header)+len(body))


def restore(data, shape, sources, tables, order):
    """Use only the packet and the two receiver-side materials and their index."""
    if len(data) < base.HEADER.size or shape not in SHAPES:
        raise ValueError("Invalid header or shape")
    magic, fmt, mode, flags, n, a, b, h = base.HEADER.unpack_from(data)
    if (magic != b'D13T' or fmt != base.SHAPES.index(shape) or mode > 3 or
            flags or n > base.LIMIT or a == b or [digest(s) for s in sources] != [a, b]):
        raise ValueError("Invalid packet or sources")
    ns = (n*8+5)//6
    total = ns+(-ns) % (base.WIDTH*shape[0])
    active = base.tiles(np.arange(total) < ns, shape).any(axis=1)
    count = int(active.sum())
    keep = np.ones(count, dtype=bool)
    out = np.zeros((count, 4), dtype=np.uint8)
    offset = base.HEADER.size
    end = 0
    left, right = tables
    if mode:
        nr, offset = read_int(data, offset)
        if nr > count//2:
            raise ValueError("Invalid span count")
        for _ in range(nr):
            token, offset = read_int(data, offset)
            start = end+(token >> 1)
            length = 2
            if token & 1:
                extra, offset = read_int(data, offset)
                length = extra+3
            end = start+length
            if end > count or offset+4 > len(data):
                raise ValueError("Bad span")
            q = struct.unpack_from('>I', data, offset)[0]
            offset += 4
            x, y, code = q >> 17, (q >> 3) & 16383, q & 7
            if not mode & (1 << (code >> 2)):
                raise ValueError("Invalid operation")
            for j in range(start, end):
                if not (0 <= x < len(left) and 0 <= y < len(right)):
                    raise ValueError("Address out of bounds")
                z = left[x]+right[y]
                if j > start and code & 4:
                    z = z+np.roll(out[j-1], -1)
                out[j] = z & 63
                x += -1 if code & 1 else 1
                y += -1 if code & 2 else 1
            keep[start:end] = False
    if len(data)-offset != 3*int(keep.sum()):
        raise ValueError("Incorrect rank stream size")
    idx = np.frombuffer(data, dtype='u1', offset=offset).reshape(-1, 3).astype(np.uint32)
    ranks = (idx[:, 0] << 16) | (idx[:, 1] << 8) | idx[:, 2]
    if np.any(ranks >= len(order)):
        raise ValueError("Unknown rank")
    pair = order[ranks]
    out[keep] = (left[pair >> 14]+right[pair & 16383]) & 63
    full = np.zeros((len(active), 4), np.uint8)
    full[active] = out
    seq = base.flatten(full, shape)
    if seq[ns:].any():
        raise ValueError("Invalid matrix padding")
    s = np.frombuffer(base.ALPHABET, dtype='u1')[seq[:ns]].tobytes()
    raw = base64.b64decode(s+b'='*(-ns % 4), validate=True)
    if len(raw) != n or base64.b64encode(raw).rstrip(b'=') != s or digest(raw) != h:
        raise ValueError("Reconstruction mismatch")
    return raw
