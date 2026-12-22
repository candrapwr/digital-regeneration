#!/usr/bin/env python3
"""Resep64 v3 | Python 3.8+, tanpa paket pihak ketiga

  python3 resep64_v3.py demo
  python3 resep64_v3.py analisis data.bin
  python3 resep64_v3.py buat baru.csv kirim.r64 --kamus lama.csv --hanya-hemat
  python3 resep64_v3.py info kirim.r64 --kamus lama.csv
  python3 resep64_v3.py pulihkan kirim.r64 hasil.csv --kamus lama.csv
  python3 resep64_v3.py kamus bersama.rkd template.docx lampiran.jpg
  python3 resep64_v3.py uji file1.pdf file2.jpg file3.zip

Kedua komputer memerlukan skrip ini. Kamus bawaan selalu tersedia. Kamus
tambahan boleh berupa satu file biasa atau gabungan dari perintah kamus.
Jika resep terpilih memakai kamus tambahan, gunakan file kamus yang identik
saat pemulihan. Biaya penyediaan kamus terpisah dari ukuran resep.

Hanya isi biner yang dipulihkan. Nama dan izin file tidak disimpan.
Pencarian menguji sejumlah kandidat, bukan jaminan ukuran minimum global.
Ukuran yang ditampilkan mencakup header, data koreksi, dan penanda kamus.
Opsi --lapis mengatur jumlah maksimum pengemasan ulang program blok.
Seluruh pemrosesan lokal dan di memori. Batas awal 64 MiB per file.
"""
import bz2
import hashlib
import lzma
import argparse
import math
import os
import random
import struct
import zlib
from base64 import b64decode, b64encode
from collections import Counter
from functools import lru_cache
from math import factorial
from pathlib import Path
from struct import Struct
from zlib import crc32

# Format lama tetap bisa dipulihkan tanpa perlu skrip terpisah.
# Penanda versi dan mode, lebar baris, ukuran asli, CRC32 isi asli.
HEADER = Struct(">4sHQI")
SAME, MIXED, SHORT = b"R61S", b"R61M", b"R61T"


def check(condition, message="Format resep tidak valid atau data terpotong."):
    if not condition:
        raise ValueError(message)


def block_size(width):
    check(4 <= width <= 256 and width % 4 == 0,
          "Lebar harus kelipatan 4 dari 4 sampai 256.")
    return width // 4 * 3


class Pattern:
    """Nomor urut leksikografis untuk sebuah kumpulan karakter tertentu."""

    def __init__(self, key):
        self.counts = Counter(key)
        self.symbols = sorted(self.counts)
        self.width = len(key)
        total = factorial(self.width)
        for count in self.counts.values():
            total //= factorial(count)
        self.total = total
        self.bits = (total - 1).bit_length()

    @lru_cache(maxsize=512)
    def rank(self, row):
        counts = self.counts.copy()
        n, total, index = self.width, self.total, 0
        for symbol in row:
            # Lewati semua susunan dengan awalan yang lebih kecil.
            smaller = sum(counts[c] for c in self.symbols if c < symbol)
            index += total * smaller // n
            total = total * counts[symbol] // n
            counts[symbol] -= 1
            n -= 1
        return index

    @lru_cache(maxsize=512)
    def restore(self, index):
        check(0 <= index < self.total, "Nomor susunan di luar rentang.")
        counts = self.counts.copy()
        n, total = self.width, self.total
        row = bytearray()
        while n:
            for c in self.symbols:
                size = total * counts[c] // n
                if index < size:
                    row.append(c)
                    total = size
                    counts[c] -= 1
                    n -= 1
                    break
                index -= size
        return b64decode(row, validate=True)


def encode(data, width=8):
    block = block_size(width)
    n, tail = divmod(len(data), block)

    def header(mode):
        return HEADER.pack(mode, width, len(data), crc32(data))

    if not n:
        return header(SHORT) + data

    # Setiap blok berisi kelipatan 3 byte, jadi baris penuh tidak memerlukan '='.
    text = b64encode(data[:n * block])

    def rows():
        for i in range(0, len(text), width):
            yield text[i:i + width]

    # Batasi memori kamus dengan memilih pola dari sampel 8.192 baris awal.
    sample = text[:8192 * width]
    common = Counter(bytes(sorted(sample[i:i + width]))
                     for i in range(0, len(sample), width))
    key = common.most_common(1)[0][0]
    model = Pattern(key)
    mask = bytearray((n + 7) // 8)
    ids, literals = bytearray(), bytearray()
    buf = used = 0
    for i, row in enumerate(rows()):
        if bytes(sorted(row)) != key:
            mask[i // 8] |= 1 << (7 - i % 8)
            literals.extend(data[i * block:(i + 1) * block])
            continue
        buf = (buf << model.bits) | model.rank(row)
        used += model.bits
        while used >= 8:
            used -= 8
            ids.append(buf >> used)
            buf &= (1 << used) - 1
    if used:
        ids.append(buf << (8 - used))
    mode = MIXED if literals else SAME
    if mode == SAME:
        mask.clear()
    # Kunci terurut juga Base64 valid. Simpan dengan 6 bit per simbol.
    return b"".join([header(mode), b64decode(key, validate=True), mask,
                     ids, literals, data[n * block:]])


def decode(recipe, limit=64 * 1024**2):
    check(len(recipe) >= HEADER.size)
    mode, width, length, crc = HEADER.unpack_from(recipe)
    check(length <= limit, "Ukuran hasil melewati batas. Periksa --maks-mib.")
    block = block_size(width)
    n, tail = divmod(length, block)
    start = HEADER.size
    if mode == SHORT:
        check(not n and len(recipe) == start + tail)
        out = recipe[start:]
    else:
        check(mode in (SAME, MIXED) and n and len(recipe) >= start + block)
        key = b64encode(recipe[start:start + block])
        check(key == bytes(sorted(key)))
        model = Pattern(key)
        start += block
        mask_len = (n + 7) // 8 if mode == MIXED else 0
        mask = recipe[start:start + mask_len]
        check(len(mask) == mask_len)
        if mask and n % 8:
            check(not (mask[-1] & ((1 << (8 - n % 8)) - 1)))
        exceptions = sum(bin(x).count("1") for x in mask)
        start += mask_len
        id_len = ((n - exceptions) * model.bits + 7) // 8
        raw = start + id_len
        check(len(recipe) == raw + exceptions * block + tail)
        buf = used = 0
        out = bytearray()
        for i in range(n):
            if mask and mask[i // 8] & (1 << (7 - i % 8)):
                out.extend(recipe[raw:raw + block])
                raw += block
                continue
            while used < model.bits:
                buf = (buf << 8) | recipe[start]
                start += 1
                used += 8
            used -= model.bits
            out.extend(model.restore(buf >> used))
            buf &= (1 << used) - 1
        check(buf == 0)
        out.extend(recipe[raw:])
    check(len(out) == length and crc32(out) == crc, "Pemeriksaan CRC32 gagal.")
    return bytes(out)


# Pencarian rumus. Di memori setiap simbol direpresentasikan sebagai angka 0..63.
ABC = b'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/'
TO_VAL = bytes.maketrans(ABC, bytes(range(64)))
TO_CHAR = bytes.maketrans(bytes(range(64)), ABC)
BITCOUNT = getattr(int, "bit_count", lambda n: bin(n).count("1"))
LIMIT = 64 * 1024**2


def digits(raw):
    return b64encode(raw).rstrip(b'=').translate(TO_VAL)


def binary(txt):
    return b64decode(txt.translate(TO_CHAR) + b'=' * (-len(txt) % 4), validate=True)


def varint(i):
    out = bytearray()
    while i >= 128:
        out.append(128 | (i & 127))
        i >>= 7
    out.append(i)
    return bytes(out)


def sample_rows(n, count):
    if n <= count:
        return list(range(n))
    # Campur baris berurutan dan tersebar agar sampel tidak terkunci pada satu fase.
    part = max(2, count // 3)
    return sorted(set(range(part)) | {j*(n-1)//(count-part) for j in range(1, count-part+1)})


def align(rows, width):
    """Cari rotasi kanan yang paling sering benar pada pasangan baris.
    Beberapa baris diuji serentak dalam satu bilangan bulat lebar."""
    a = int.from_bytes(b''.join(x[:width] for x, y in rows), 'little')
    b = int.from_bytes(b''.join(y[:width] for x, y in rows), 'little')
    k = len(rows)
    keep = int.from_bytes((b'\xff'*(width-1)+b'\0')*k, 'little')
    ones = int.from_bytes(b'\x01'*(width*k), 'little')
    end = 8*(width-1)
    best, shift = width*k+1, 0
    for s in range(width):
        v = a ^ b
        v |= v >> 4
        v |= v >> 2
        v |= v >> 1
        diff = BITCOUNT(v & ones)
        if diff < best:
            best, shift = diff, s
            if not best:
                break
        a = ((a & keep) << 8) | ((a & ~keep) >> end)
    return 1 - best / (width*k), shift


def most(seq):
    return Counter(seq).most_common(1)[0]


def period(rows, w):
    """Cari periode pendek di dalam baris, termasuk saat w tidak habis dibagi p."""
    if w <= 1:
        return 1
    # Bandingkan hanya pasangan dalam baris yang sama.
    rows = rows[:8]
    x = int.from_bytes(b''.join(rows), 'little')
    best = (-1, w)
    for p in range(1, w//2+1):
        mask = int.from_bytes((b'\x01'*(w-p)+b'\0'*p)*len(rows), 'little')
        v = x ^ (x >> (8*p))
        v |= v >> 4
        v |= v >> 2
        v |= v >> 1
        score = 1 - BITCOUNT(v & mask) / ((w - p)*len(rows))
        if score == 1:
            return p
        if score > best[0] + 0.035:
            best = score, p
    return best[1] if best[0] >= .48 else w


def make_geo(txt, w, p, s):
    slots = [Counter() for _ in range(p)]
    for r in sample_rows(len(txt)//w, 28):
        for c, val in enumerate(txt[r*w:r*w+w]):
            slots[(c-s*r) % p][val] += 1
    seed = bytes(slot.most_common(1)[0][0] for slot in slots)
    # Hilangkan periode rangkap dalam motif, tanpa mengubah nilai prediksi.
    for q in range(1, p//2+1):
        if p % q == 0 and seed == seed[:q]*(p//q):
            seed, p, s = seed[:q], q, s % q
            break
    if (w+s) % p == 0:
        w, s = p, 0
    return ('G', w, s, seed)


def affine(txt, widths):
    if len(txt) < 8:
        return []
    sample = sample_rows(len(txt)-1, 384)
    b, freq = most((txt[i+1]-txt[i]) % 64 for i in sample)
    if freq < .22 * len(sample):
        return []
    choices = []
    for w in widths:
        if w*2 > len(txt):
            continue
        ix = [i for i in sample if i+w < len(txt)]
        if not ix:
            continue
        a, hits = most((txt[i+w]-txt[i]) % 64 for i in ix)
        if hits < .25 * len(ix):
            continue
        d, n = most((txt[i]-a*(i//w)-b*(i%w)) % 64 for i in sample)
        if n >= .25 * len(sample):
            choices.append((n, ('F', w, a, b, d)))
    return [item for _, item in sorted(choices, key=lambda t:-t[0])[:4]]


def vertical(txt, widths):
    # Baris yang diisi satu karakter. Pola perubahan antarbaris boleh bebas.
    probes = sample_rows(len(txt)-1, 256)
    if sum(txt[i] == txt[i+1] for i in probes) < .65*len(probes):
        return []
    proposals = []
    for w in widths:
        if w <= 1 or 3*w > len(txt):
            continue
        n = min(512, len(txt)//w)
        col = txt[w//2:n*w:w]
        p = period([col], n)
        if p == n:
            continue
        seed = bytes(most(col[j::p])[0] for j in range(p))
        score = sum(txt[i] == seed[(i//w) % p] for i in probes)
        proposals.append((score - p*.04, ('V', w, seed)))
    return [item for _, item in sorted(proposals, key=lambda q:-q[0])[:3]]


def models(txt, max_width=256, fixed=None):
    """Saring dengan sampel, lalu periksa kandidat terbaik pada file penuh."""
    n = len(txt)
    if n < 8:
        return []
    widths = [fixed] if fixed else range(1, min(max_width, n//2)+1)
    candidates = set(affine(txt, widths) + vertical(txt, widths))
    scores = []
    for w in widths:
        if 2*w > n:
            continue
        ids = sample_rows(n//w-1, 10)
        pairs = [(txt[i*w:(i+1)*w], txt[(i+1)*w:(i+2)*w]) for i in ids]
        score, s = align(pairs, w)
        if score >= .24:
            scores.append((score, w, s))
    # Cakup lebar kecil dan lebar dengan tingkat kecocokan tertinggi.
    top = sorted(scores, key=lambda v:(-v[0], v[1]))[:14]
    # Beberapa lebar besar dapat menunjukkan pola berulang yang sama.
    # Sisakan tempat untuk lebar kecil meski sedikit kalah akibat gangguan.
    if top:
        short = [t for t in scores if t[0] >= .90*top[0][0]][:8]
        top += [t for t in short if t not in top]
    for _, w, s in top:
        ids = sample_rows(n//w-1, 12)
        pairs = [(txt[i*w:(i+1)*w], txt[(i+1)*w:(i+2)*w]) for i in ids]
        p = period([a for a,b in pairs], w)
        candidates.add(make_geo(txt, w, w, s))
        if p != w:
            _, short_s = align(pairs, p)
            candidates.add(make_geo(txt, w, p, short_s))
    # Uji lagi pada blok terpisah untuk mengurangi bias dari baris awal.
    ix = [j for start in sample_rows(max(1, n-31), 48)
          for j in range(start, min(n, start+32))]
    ranked = []
    for rule in sorted(candidates):
        mode, w = rule[:2]
        if mode == 'G':
            _, _, s, seed = rule
            p = len(seed)
            hits = sum(txt[i] == seed[(i%w-s*(i//w)) % p] for i in ix)
        elif mode == 'V':
            seed = rule[2]
            hits = sum(txt[i] == seed[(i//w) % len(seed)] for i in ix)
        else:
            a,b,d = rule[2:]
            hits = sum(txt[i] == (a*(i//w)+b*(i%w)+d) % 64 for i in ix)
        if hits >= .20 * len(ix):
            cost = len(rule_bytes(rule))
            rank = hits / len(ix) - cost / max(2048, n)
            ranked.append((rank, cost, rule))
    return [rule for _,_,rule in sorted(ranked, key=lambda x:(-x[0],x[1],x[2]))[:4]]


def rule_bytes(rule):
    mode, w = rule[:2]
    params = varint(w)
    if mode == 'F':
        return params + bytes(rule[2:])
    seed = rule[-1]
    if mode == 'G':
        params += varint(rule[2])
    return params + varint(len(seed)) + seed.translate(TO_CHAR)


def prediction(rule, size):
    """Bangun simbol Base64 tanpa membaca file asli."""
    mode, w = rule[:2]
    n = (8*size+5)//6
    if mode == 'F':
        a,b,d = rule[2:]
        loop = 64 // math.gcd(64, a)
        cycle = bytes((a*r+b*c+d) % 64 for r in range(loop) for c in range(w))
    elif mode == 'V':
        cycle = b''.join(bytes([x])*w for x in rule[2])
    else:
        s,seed = rule[2:]
        p = len(seed)
        loop = p // math.gcd(p, s)
        pattern = seed*(w//p+2)
        cycle = b''.join(pattern[k:k+w] for k in ((-i*s) % p for i in range(loop)))
    q, r = divmod(n, len(cycle))
    out = bytearray(cycle)*q
    out.extend(cycle[:r])
    # Bit pengisi pada simbol Base64 terakhir selalu nol.
    if size % 3:
        out[-1] &= 48 if size % 3 == 1 else 60
    return out

# Format R62. Ukuran asli ditulis sebagai bilangan dengan panjang variabel.
def header(mode, size, crc):
    return b'R62' + mode.encode('ascii') + varint(size) + struct.pack('>I', crc)


class Cursor:
    def __init__(self, data):
        self.data = data
        self.at = 0

    def read(self, n):
        end = self.at+n
        check(end <= len(self.data))
        part = self.data[self.at:end]
        self.at = end
        return part

    def integer(self):
        num = 0
        for i in range(0, 64, 7):
            check(self.at < len(self.data))
            ch = self.data[self.at]
            self.at += 1
            num |= (ch & 127) << i
            if ch < 128:
                check(i == 0 or ch != 0)
                return num
        raise ValueError("Bilangan di luar rentang format.")


def inflate(blob, cap):
    obj = zlib.decompressobj()
    data = obj.decompress(blob, cap + 1)
    check(obj.eof and not obj.unused_data and len(data) <= cap)
    return data


def difference(left, right):
    check(len(left) == len(right))
    out = bytearray()
    for i in range(0, len(left), 65536):
        x, y = left[i:i+65536], right[i:i+65536]
        bits = int.from_bytes(x, 'little') ^ int.from_bytes(y, 'little')
        out.extend(bits.to_bytes(len(x), 'little'))
    return out


def corrections(actual, predicted):
    if predicted == actual:
        return b'', 0
    delta = difference(predicted, actual)
    errors = len(delta) - delta.count(0)
    # X menyimpan selisih XOR terkompresi. D dan Z menyimpan celah dan nilai.
    best = b'X' + zlib.compress(delta, 6)
    if errors * 5 <= len(delta):
        gaps = bytearray()
        start = 0
        for i, x in enumerate(delta):
            if x:
                gaps += varint(i-start)
                gaps.append(actual[i])
                start = i+1
        best = min(best, b'D'+gaps, b'Z'+zlib.compress(gaps, 9), key=len)
    return best, errors


def correct(txt, patch):
    if not patch:
        return txt, 0
    tag, data = patch[:1], patch[1:]
    check(tag in (b'D', b'Z', b'X') and data)
    if tag == b'X':
        change = inflate(data, len(txt))
        check(len(change) == len(txt) and max(change, default=0) < 64)
        return difference(txt, change), len(change) - change.count(0)
    if tag == b'Z':
        data = inflate(data, 2*len(txt))
    c = Cursor(data)
    i = count = 0
    while c.at < len(data):
        i += c.integer()
        check(i < len(txt))
        value = c.read(1)[0]
        check(value < 64)
        txt[i] = value
        i += 1
        count += 1
    return txt, count


def describe(rule):
    mode, w = rule[:2]
    prefix = f"Lebar {w}. "
    if mode == 'F':
        a,b,d = rule[2:]
        return prefix + f"Indeks Base64 = ({a}*r + {b}*c + {d}) % 64"
    p = len(rule[-1])
    seed = rule[-1].translate(TO_CHAR).decode('ascii')
    display = seed if len(seed) <= 104 else seed[:100]+'...'
    if mode == 'V':
        formula = f"P[r % {p}]"
    else:
        formula = f"P[(c - {rule[2]}*r) % {p}]"
    return prefix + f"P = {display}. Karakter = {formula}"


def unpack_v2(blob, limit=LIMIT):
    if blob[:3] == b'R61':
        data = decode(blob, limit)
        mode, w = HEADER.unpack_from(blob)[:2]
        return data, [f"Nomor susunan v1. Lebar {w}."]
    rd = Cursor(blob)
    check(rd.read(3) == b'R62', "Penanda versi resep tidak dikenal.")
    mode = chr(rd.read(1)[0])
    size = rd.integer()
    check(size <= limit, "Ukuran hasil melewati batas --maks-mib.")
    crc, = struct.unpack('>I', rd.read(4))
    if mode == 'R':
        data = blob[rd.at:]
        notes = ["Data asli dibungkus tanpa kompresi."]
    elif mode == 'Z':
        data = inflate(blob[rd.at:], size)
        notes = ["Kompresi umum zlib."]
    else:
        check(mode in ('G','F','V') and size > 0)
        w = rd.integer()
        check(1 <= w <= 4096)
        if mode == 'F':
            coeffs = rd.read(3)
            check(max(coeffs) < 64)
            rule = (mode, w, *coeffs)
        else:
            s = rd.integer() if mode == 'G' else 0
            p = rd.integer()
            check(1 <= p <= (w if mode == 'G' else 256) and s < p)
            seed = rd.read(p)
            check(all(x in ABC for x in seed))
            seed = seed.translate(TO_VAL)
            rule = (mode, w, s, seed) if mode == 'G' else (mode, w, seed)
        predicted = prediction(rule, size)
        txt, errors = correct(predicted, blob[rd.at:])
        if size % 3:
            check(not (txt[-1] & (15 if size % 3 == 1 else 3)))
        data = binary(bytes(txt))
        notes = [describe(rule), f"Rumus dan metadata {rd.at} byte. "
                 f"Koreksi {errors} karakter memakai {len(blob)-rd.at} byte."]
    check(len(data) == size and crc32(data) == crc, "Ukuran atau CRC32 tidak cocok.")
    return data, notes


def enum_width(txt, fixed):
    widths = [fixed] if fixed else [4,8,12,16,20,24,32,48,64]
    scores = []
    for w in widths:
        if w % 4 or w > 256 or len(txt) < w*2:
            continue
        n = min(512, len(txt)//w)
        key, hits = most(bytes(sorted(txt[i*w:i*w+w])) for i in range(n))
        if hits < .12*n:
            continue
        bits = Pattern(key).bits
        score = (1-bits/(6*w))*hits/n - int(hits!=n)/(6*w)
        scores.append((score, w, bits))
    return max(scores, key=lambda t: (t[0], -t[1]), default=(0,0,0))


def search_v2(data, max_width=256, fixed=None, sparse=None):
    check(1 <= max_width <= 4096 and (fixed is None or 1 <= fixed <= 4096),
          "Lebar valid 1 sampai 4096.")
    size, crc = len(data), crc32(data)
    txt = digits(data)
    trials = []
    best = None

    def consider(name, blob, comment=''):
        nonlocal best
        trials.append((name, len(blob), comment))
        if best is None or len(blob) < len(best):
            best = blob

    for rule in models(txt, max_width, fixed):
        prefix = header(rule[0], size, crc) + rule_bytes(rule)
        if best is not None and len(best) <= len(prefix):
            continue
        pred = prediction(rule, size)
        patch, count = corrections(txt, pred)
        del pred
        if sparse is not None and 0 < count <= len(txt)//5:
            sparse.append((len(prefix)+len(patch),rule))
        consider('Rumus', prefix + patch, describe(rule) + f". Koreksi {count}.")
    consider('zlib', header('Z', size, crc) + zlib.compress(data, 9))
    # Uji v1 bila pola hitungan berulang dan masih mungkin mengalahkan pemenang.
    score, w, bits = enum_width(txt, fixed)
    if score > 0:
        min_bits = min(bits, 6*w)
        if (len(txt)//w*min_bits)//8 + HEADER.size < len(best):
            consider('Nomor susunan v1', encode(data, w), f"Lebar {w}.")
    consider('Asli dibungkus', header('R', size, crc) + data)
    restored, notes = unpack_v2(best, max(size,1))
    check(restored == data, "Pemeriksaan byte demi byte gagal.")
    return best, trials, notes

def pretty(n):
    return f"{n:,}".replace(",", ".")


# ---------------------------------------------------------------------------
# v3. Kamus bawaan bersifat tetap untuk semua berkas R63.
# Kamus tambahan tidak pernah dipilih atau diambil dari komputer secara diam-diam.
BUILTIN = b'\0'.join((
    ABC, b'0123456789abcdef0123456789ABCDEF', bytes(range(256)),
    bytes(range(255, -1, -1)), b'\xff'*64, b'\0'*128, b' '*80,
    b'<?xml version="1.0" encoding="UTF-8" standalone="yes"?>',
    b'<?xml version="1.0" encoding="UTF-8"?>',
    b'<html xmlns="http://www.w3.org/1999/xhtml">',
    b'<!DOCTYPE html>\n<html lang="id">\n<head>\n<meta charset="UTF-8">',
    b'xmlns="http://schemas.openxmlformats.org/',
    b'http://schemas.openxmlformats.org/officeDocument/2006/relationships/',
    b'Content-Type: application/json; charset=utf-8',
    b'Content-Type: application/octet-stream',
    b'Content-Disposition: attachment; filename=',
    b'0123456789.,-+eE\r\ntruefalse null',
    b'tanggal,kode_provinsi,provinsi,kabupaten_kota,pasar,komoditas,satuan,harga',
    b'{"status":true,"message":"success","data":[',
    b'\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR',
    b'\xff\xd8\xff\xe0\x00\x10JFIF\x00\x01\x01\x00\x00\x01\x00\x01\x00\x00',
))
MIN_BLOCK, MAX_BLOCK, MAX_LAYERS = 16, 65536, 6
RAW, DICT, BACK, FILL, STEP, REPEAT, GEO, DEFLATE, COMMON, WORD = range(10)
OP_NAMES = ('literal', 'kamus tambahan', 'blok sebelumnya', 'nilai tetap',
            'deret byte', 'motif berulang', 'rumus Base64', 'zlib per blok',
            'kamus bawaan', 'deret bilangan')
LABEL = {b'Z': 'zlib', b'B': 'bzip2', b'L': 'LZMA', b'P': 'program blok'}


def book_id(data):
    return hashlib.sha256(data).digest()[:16]


def units(n):
    # Ukuran 16, 32, ..., 65.536. Ekor boleh lebih pendek.
    return (1 << (n-1).bit_length()) if n else 0


def instruction(op, n, arg=b'', body=b''):
    # Empat bit terbawah untuk kode, sisanya untuk panjang hasil dikurangi 1.
    return varint(((n-1) << 4) | op)+arg, body


def measure(pair):
    return len(pair[0])+len(pair[1])


def join(a,b):
    return a[0]+b[0], a[1]+b[1]


def serialize(pair):
    meta, values = pair
    return varint(len(meta))+meta+values


def index_bytes(source, stride):
    return {source[i:i+16]: i for i in range(0,len(source)-15,stride)}


COMMON_INDEX = index_bytes(BUILTIN, 1)


def line(first, step, n):
    # Deret byte modulo 256 selalu berulang setelah paling banyak 256 langkah.
    k = min(n,256)
    seed = bytes((first+step*j) & 255 for j in range(k))
    return (seed*((n+k-1)//k))[:n]


def word_line(first, step, width, count):
    mask = (1 << (8*width))-1
    return b''.join(((first+step*i) & mask).to_bytes(width,'little')
                    for i in range(count))


def arithmetic(part):
    n = len(part)
    if n < 4:
        return None
    a = part[0]
    b = (part[1]-a) & 255
    if part[2] == (a+2*b) & 255 and part[3] == (a+3*b) & 255:
        if not b and part.count(a) == n:
            return instruction(FILL, n, bytes([a]))
        if b and line(a,b,n) == part:
            return instruction(STEP, n, bytes([a,b]))
    if n >= 16 and n%2 == 0:
        for width in (2,4):
            if n%width:
                continue
            x = int.from_bytes(part[:width], 'little')
            y = int.from_bytes(part[width:2*width], 'little')
            d = (y-x) % (1 << (8*width))
            if not d or part[2*width] != ((x+2*d) & 255):
                continue
            if word_line(x,d,width,n//width) == part:
                return instruction(WORD,n,bytes([width])+part[:width]+d.to_bytes(width,'little'))
    return None


def local_geometry(part):
    # Cari dua baris yang saling berotasi. Setiap dugaan diuji pada seluruh
    # blok dan disertai koreksi saat ada penyimpangan. Lebar global di v2
    # tetap dicoba terpisah, termasuk model vertikal dan indeks linear.
    n = len(part)
    values = digits(part)
    top_w = min(len(values)//3, 128 if n >= 4096 else 40)
    best = None
    checked = set()
    for w in range(2,top_w+1):
        row = values[:w]
        doubled = row+row
        shift = doubled.find(values[w:w*2])
        if shift < 0:
            continue
        p = doubled.find(row,1)
        if p == 1 and w > 2:
            continue
        s = (-shift) % p
        width = w
        if (w+s) % p == 0:
            width, s = p, 0
        rule = ('G',width,s,row[:p])
        if rule in checked:
            continue
        checked.add(rule)
        # Seleksi murah sebelum mencoba data koreksi.
        if any(values[(w*2)+k] != row[(k-2*s)%p] for k in range(min(w,8))):
            continue
        pred = prediction(rule,n)
        if pred != values:
            if n < 512:
                continue
            step = max(1,len(values)//96)
            if sum(u!=v for u,v in zip(pred[::step], values[::step])) > 10:
                continue
        changes,count = corrections(values,pred)
        small = header('G',n,crc32(part)) + rule_bytes(rule) + changes
        pair = instruction(GEO,n,varint(len(small)),small)
        if best is None or measure(pair) < measure(best):
            best = pair
        if count == 0 or len(checked) > 12:
            break
    return best


def split_program(data, book=b'', idx=None, tiny=MIN_BLOCK, deep=True):
    """Dua pilihan tiap simpul. Simpan blok utuh atau gabungkan dua anak.
    Pilihan pertama menunda kompresi umum. Kedua juga menguji zlib lokal.
    Kamus riwayat hanya menunjuk ke byte yang sudah tersedia di penerima."""
    history = {}
    idx = idx or {}
    max_history = 180000

    def solve(i,n,span):
        part = data[i:i+n]
        best = instruction(RAW,n,body=part)
        if n < 4:
            return best, best
        key = part[:16]
        if n >= 16:
            old = history.get(key)
            if old is not None and data[old:old+n] == part:
                best = instruction(BACK,n,varint(i-old))
            if book:
                offset = i if book[i:i+n] == part else idx.get(key)
                if offset is not None and book[offset:offset+n] == part:
                    alt = instruction(DICT,n,varint(offset))
                    if measure(alt) < measure(best):
                        best = alt
            k = COMMON_INDEX.get(key)
            if k is not None and BUILTIN[k:k+n] == part:
                alt = instruction(COMMON,n,varint(k))
                if measure(alt) <= measure(best):
                    best = alt

        def remember():
            if n >= 16:
                if len(history) >= max_history:
                    history.clear()
                history[key] = i

        formula = arithmetic(part)
        if formula and measure(formula) < measure(best):
            best = formula
        if measure(best) <= 8:
            remember()
            return best, best
        if n >= 16:
            p = part.find(part[:8],1,min(264,n//2+8))
            if p > 0 and part[p:] == part[:-p]:
                alt = instruction(REPEAT,n,varint(p),part[:p])
                if measure(alt) < measure(best):
                    best = alt
        if n >= 256 and deep and measure(best) > 18:
            alt = local_geometry(part)
            if alt and measure(alt) < measure(best):
                best = alt
        packed = best
        if span > tiny and n > tiny and measure(best) > 8:
            middle = min(span//2,n)
            if middle == n:
                return solve(i,n,units(n))
            left0,left1 = solve(i,middle,span//2)
            right_n = n-middle
            right0,right1 = solve(i+middle,right_n,units(right_n))
            if measure(left0)+measure(right0) < measure(best):
                best = join(left0,right0)
            if measure(left1)+measure(right1) < measure(packed):
                packed = join(left1,right1)
        else:
            remember()
        if deep and n >= 256 and measure(packed) > 20:
            c = zlib.compress(part,6)
            alt = instruction(DEFLATE,n,varint(len(c)),c)
            if measure(alt) < measure(packed):
                packed = alt
        return best,packed

    metas, vals = [bytearray(),bytearray()], [bytearray(),bytearray()]
    for i in range(0,len(data),MAX_BLOCK):
        n = min(MAX_BLOCK,len(data)-i)
        for j,(m,v) in enumerate(solve(i,n,units(n))):
            metas[j] += m
            vals[j] += v
    return [serialize((bytes(m),bytes(v))) for m,v in zip(metas,vals)]


def match_length(left,a,right,b):
    """Perluas rentang sama persis, termasuk setelah sisipan atau penghapusan."""
    high = min(len(left)-a,len(right)-b)
    lo = 16
    cap = min(64,high)
    while cap < high and left[a+lo:a+cap] == right[b+lo:b+cap]:
        lo,cap = cap,min(high,cap*2)
    hi = cap
    while lo < hi:
        mid = (lo+hi+1)//2
        if left[a+lo:a+mid] == right[b+lo:b+mid]:
            lo = mid
        else:
            hi = mid-1
    return lo


def delta_program(data,book,idx):
    """Salin ruas dari posisi mana saja di kamus. Sisa ruas disimpan literal."""
    meta,body = bytearray(),bytearray()
    i = start = 0
    while i+16 <= len(data):
        offset = idx.get(data[i:i+16])
        if offset is None:
            i += 1
            continue
        if data[i:i+16] == book[i:i+16]:
            offset = i
        n = match_length(data,i,book,offset)
        while i>start and offset>0 and data[i-1] == book[offset-1]:
            i -= 1
            offset -= 1
            n += 1
        if i > start:
            meta += instruction(RAW,i-start)[0]
            body += data[start:i]
        meta += instruction(DICT,n,varint(offset))[0]
        i += n
        start = i
    if start < len(data):
        meta += instruction(RAW,len(data)-start)[0]
        body += data[start:]
    return serialize((bytes(meta),bytes(body)))


def execute(program, target, book=b'', metrics=None):
    """Jalankan kode operasi data yang terbatas. Tidak menjalankan kode dari file."""
    raw = Cursor(program)
    ctrl = Cursor(raw.read(raw.integer()))
    out = bytearray()
    while ctrl.at < len(ctrl.data):
        token = ctrl.integer()
        op, n = token & 15, 1+(token>>4)
        check(op < len(OP_NAMES) and n <= target-len(out))
        if metrics is not None:
            metrics[op] += 1
        if op == RAW:
            part = raw.read(n)
        elif op in (DICT, COMMON):
            source = book if op == DICT else BUILTIN
            at = ctrl.integer()
            check(at+n <= len(source), "Rujukan kamus di luar batas.")
            part = source[at:at+n]
        elif op == BACK:
            distance = ctrl.integer()
            check(0 < distance <= len(out))
            pos = len(out)-distance
            seed = out[pos:pos+min(n,distance)]
            part = (seed*((n+len(seed)-1)//len(seed)))[:n]
        elif op == FILL:
            part = ctrl.read(1)*n
        elif op == STEP:
            x,step = ctrl.read(2)
            part = line(x,step,n)
        elif op == WORD:
            w = ctrl.read(1)[0]
            check(w in (2,4) and n%w == 0 and n<=MAX_BLOCK)
            a = int.from_bytes(ctrl.read(w),'little')
            inc = int.from_bytes(ctrl.read(w),'little')
            part = word_line(a,inc,w,n//w)
        elif op == REPEAT:
            p = ctrl.integer()
            check(0 < p <= min(256,n))
            seed = raw.read(p)
            part = (seed*((n+p-1)//p))[:n]
        elif op == GEO:
            candidate = raw.read(ctrl.integer())
            check(256 <= n <= MAX_BLOCK and candidate[:4] == b'R62G')
            ck = Cursor(candidate)
            ck.read(4)
            check(ck.integer() == n)
            ck.read(4)
            check(ck.integer() <= 128)
            part = unpack_v2(candidate,n)[0]
        else:
            part = inflate(raw.read(ctrl.integer()), n)
        check(len(part) == n)
        out += part
    check(raw.at == len(program) and len(out) == target)
    return bytes(out)

def unchanged_edges(data,book):
    """Satu sisipan atau penggantian. Salin awalan dan akhiran tanpa mengurai
    sisa baru menjadi banyak referensi kecil yang biayanya belum tentu murah."""
    n = min(len(data),len(book))
    head = tail = 0
    if n>=16 and data[:16]==book[:16]:
        head = match_length(data,0,book,0)
    if n-head>=16 and data[-16:]==book[-16:]:
        lo,hi = 16,n-head
        while lo<hi:
            m = (lo+hi+1)//2
            if data[-m:-lo]==book[-m:-lo]:
                lo=m
            else:
                hi=m-1
        tail=lo
    if not (head or tail):
        return None
    ops,body = b'',data[head:len(data)-tail]
    if head:
        ops+=instruction(DICT,head,varint(0))[0]
    if body:
        ops+=instruction(RAW,len(body))[0]
    if tail:
        ops+=instruction(DICT,tail,varint(len(book)-tail))[0]
    return serialize((ops,body))

# Dua tata letak lain untuk lapisan resep. Keduanya hanya mengurutkan byte.
def zip_span(buf, start):
    # Tidak membuka isi, memuat berkas ke disk, atau menafsirkan nama entri.
    if start+30 > len(buf) or buf[start:start+4] != b'PK\x03\x04':
        return None
    flags, = struct.unpack_from('<H',buf,start+6)
    length, = struct.unpack_from('<I',buf,start+18)
    name,extra = struct.unpack_from('<HH',buf,start+26)
    mid = start+30+name+extra
    if flags & 8 or length==0xffffffff or mid>len(buf):
        return None
    return mid,length


def zip_program(data):
    """Gabungkan header lokal dan sisanya lalu semua payload dalam urutan asli."""
    meta,parts = bytearray(),bytearray()
    i = count = 0
    while i < len(data):
        span = zip_span(data,i)
        if not span:
            break
        mid,n = span
        if mid+n > len(data):
            break
        meta += data[i:mid]
        parts += data[mid:mid+n]
        i = mid+n
        count += 1
    if count < 2:
        return None
    meta.extend(data[i:])
    return varint(count)+varint(len(meta))+meta+parts, count


def zip_restore(program,size):
    c=Cursor(program)
    count,nmeta=c.integer(),c.integer()
    check(nmeta<=size and 2<=count<=nmeta//30)
    meta = c.read(nmeta)
    check(len(program)-c.at == size-nmeta)
    out=bytearray()
    i=0
    for _ in range(count):
        loc=zip_span(meta,i)
        check(loc is not None)
        mid,n=loc
        out.extend(meta[i:mid])
        out.extend(c.read(n))
        i=mid
    out.extend(meta[i:])
    check(c.at==len(program) and len(out)==size)
    return bytes(out),count


def sparse_program(data,rule):
    source = digits(data)
    pred = prediction(rule,len(data))
    gaps,changes = bytearray(),bytearray()
    start=0
    for i,(x,y) in enumerate(zip(source,pred)):
        if x!=y:
            gaps.extend(varint(i-start))
            changes.append(x)
            start=i+1
    info=rule[0].encode('ascii')+rule_bytes(rule)
    return varint(len(info))+info+varint(len(changes))+gaps+changes,len(changes)


def sparse_restore(program,size,crc):
    c=Cursor(program)
    info=c.read(c.integer())
    check(info[:1] in (b'G',b'V',b'F') and 2<=len(info)<=4128)
    count=c.integer()
    check(0<count<=(size*8+5)//6 and count*2<=len(program)-c.at)
    split=len(program)-count
    changes=bytearray(b'D')
    for i in range(count):
        gap=c.integer()
        check(c.at<=split)
        changes.extend(varint(gap))
        changes.append(program[split+i])
    check(c.at==split)
    packet=header(chr(info[0]),size,crc)+info[1:]+changes
    result,notes=unpack_v2(packet,size)
    return result,[notes[0],f'Koreksi terpisah untuk {pretty(count)} karakter Base64.']

# ---------------------------------------------------------------------------
# Program blok bersifat data. Setiap lapisan menyimpan kode dan ukuran
# sebelumnya. Bila total tidak berkurang, hentikan sebelum menambah lapisan.
LABEL[b'K'] = 'zlib dengan kamus'


def pack_known(data, book):
    enc = zlib.compressobj(9, zlib.DEFLATED, -15, zdict=book[-32768:])
    return enc.compress(data)+enc.flush()


def decompress_method(tag, body, cap, book=b''):
    if tag == b'Z':
        return inflate(body,cap)
    if tag == b'K':
        check(bool(book), 'Kamus diperlukan untuk lapisan ini.')
        dec = zlib.decompressobj(-15,zdict=book[-32768:])
        plain = dec.decompress(body,cap+1)
    else:
        check(tag in (b'L', b'B'))
        if tag == b'L':
            dec = lzma.LZMADecompressor(format=lzma.FORMAT_XZ, memlimit=128*1024**2)
        else:
            dec = bz2.BZ2Decompressor()
        plain = dec.decompress(body,max_length=cap+1)
    check(dec.eof and not dec.unused_data and len(plain)<=cap)
    return plain


def compressors(data,book=b''):
    yield b'Z',zlib.compress(data,9)
    if book:
        yield b'K',pack_known(data,book)
    if len(data) >= 48:
        yield b'B',bz2.compress(data,9)
        yield b'L',lzma.compress(data,format=lzma.FORMAT_XZ,preset=6)


def wrap(program,depth,book=b''):
    state = b'.'+program
    sizes = [len(state)]
    choices = []
    for layer in range(depth):
        n = len(state)
        if n < 9:
            break
        best = state
        method = None
        for tag,c in compressors(state,book):
            candidate = tag+varint(n)+c
            if len(candidate)<len(best):
                best,method = candidate,tag
        # Penulisan ulang byte resep dengan perintah blok, tanpa dependensi luar.
        if 32 <= n <= 65536 or (n > 65536 and len(best)*8<n):
            p = split_program(state,tiny=16 if n<=65536 else 128,deep=False)[0]
            candidate = b'P'+varint(n)+p
            if len(candidate) < len(best):
                best,method = candidate,b'P'
        if method is None:
            break
        state = best
        choices.append(LABEL[method])
        sizes.append(len(state))
    return state,choices,sizes


def unwrap(stream,cap,book=b''):
    tags = []
    check(len(stream)<=cap)
    while stream[:1] != b'.':
        check(len(tags)<MAX_LAYERS, 'Terlalu banyak lapisan.')
        c = Cursor(stream)
        tag = c.read(1)
        n = c.integer()
        check(tag in LABEL and len(stream)<n<=cap)
        if tag==b'P':
            stream = execute(stream[c.at:],n)
        else:
            stream = decompress_method(tag,stream[c.at:],n,book)
        check(len(stream)==n)
        tags.append(LABEL[tag])
    return stream[1:],list(reversed(tags))


def descriptor(mode, data, book):
    field = book_id(book) if mode in (b'D',b'X') else b''
    return b'R63'+mode+varint(len(data))+struct.pack('>I',crc32(data))+field


def show_ops(ops):
    return ', '.join(f'{pretty(count)} × {OP_NAMES[op]}' for op,count in sorted(ops.items())) or 'kosong'


def unpack(blob,limit=LIMIT,book=b''):
    if blob[:3] in (b'R61',b'R62'):
        return unpack_v2(blob,limit)
    cur = Cursor(blob)
    check(cur.read(3)==b'R63','Versi resep tidak dikenal.')
    mode = cur.read(1)
    check(mode in (b'P',b'D',b'X',b'L',b'B',b'A',b'S'))
    size = cur.integer()
    check(size<=limit,'Ukuran hasil melewati batas --maks-mib.')
    crc = struct.unpack('>I',cur.read(4))[0]
    notes = []
    ext = mode in (b'D',b'X')
    if ext:
        digest = cur.read(16)
        check(bool(book),'Resep ini memerlukan --kamus yang sama dengan milik pengirim.')
        check(book_id(book)==digest,'Kamus berbeda. Berikan salinan kamus yang sama persis.')
        notes.append(f"Kamus cocok ({pretty(len(book))} byte).")
    else:
        book = b''
    body = blob[cur.at:]
    if mode in (b'L',b'B'):
        raw = decompress_method(mode,body,size)
        notes.append('Kompresi utuh '+LABEL[mode]+'.')
    else:
        program,tags = unwrap(body,2*size+4096,book)
        if mode==b'A':
            raw,count=zip_restore(program,size)
            notes.append(f'Tata ulang {pretty(count)} entri ZIP tanpa mengekstraknya.')
        elif mode==b'S':
            raw,more=sparse_restore(program,size,crc)
            notes.extend(more)
        elif mode==b'X':
            check(len(program)==size)
            raw = bytes(difference(program,book[:size].ljust(size,b'\0')))
            notes.append('Selisih XOR terhadap kamus.')
        else:
            ops = Counter()
            raw = execute(program,size,book,ops)
            notes.append('Instruksi ' + show_ops(ops)+'.')
        notes.append('Pengemasan ulang '+(' → '.join(tags) if tags else 'tidak diperlukan')+'.')
    check(len(raw)==size and crc32(raw)==crc,'Ukuran hasil atau CRC32 tidak cocok.')
    return raw,notes


def method_name(blob):
    if blob[:3] == b'R61':
        return 'Permutasi v1'
    return {b'R62Z':'zlib', b'R62R':'Literal', b'R62G':'Geometri Base64',
            b'R62F':'Indeks Base64', b'R62V':'Baris Base64', b'R63L':'LZMA',
            b'R63B':'bzip2', b'R63P':'Blok', b'R63D':'Blok + kamus',
            b'R63X':'XOR + kamus', b'R63A':'Blok ZIP', b'R63S':'Koreksi Base64'}[blob[:4]]


def search(data,max_width=256,fixed=None,book=b'',depth=3,tiny=MIN_BLOCK,
           trace=False):
    """Bandingkan hasil lengkap. Ketergantungan kamus ikut dihitung.
    Set trace=True untuk memeriksa pemulihan semua kandidat tingkat atas."""
    check(0<=depth<=MAX_LAYERS, 'Jumlah lapis valid 0 sampai 6.')
    check(tiny in (16,32,64,128,256,512,1024),'Blok minimum tidak valid.')
    n = len(data)
    sparse = []
    best,_,_ = search_v2(data,max_width,fixed,sparse)
    trials = [('v2 · '+method_name(best),len(best),'pemenang v2')]

    def add(name,blob,note=''):
        nonlocal best
        if trace:
            check(unpack(blob,n,book)[0] == data, 'Kesalahan pada kandidat '+name)
        trials.append((name,len(blob),note))
        if len(blob) < len(best):
            best = blob

    def programs(tag,label,p,external=b'',detail=''):
        if len(p)>2*n+4095:
            return
        prefix = descriptor(tag,data,external)
        stream,steps,sizes = wrap(p,depth,external)
        # Catat ukuran sebelum dan sesudah setiap lapisan, termasuk header.
        flow = ' → '.join(pretty(len(prefix)+m) for m in sizes)
        group = ' → '.join(steps)
        note = f'{flow} byte' + (f' ({group})' if group else '')
        if detail:
            note += ' · '+detail
        if tag in (b'P',b'D'):
            ops = Counter()
            check(execute(p,n,external,ops)==data,'Verifikasi program blok gagal.')
            note += ' · '+show_ops(ops)
        add(label,prefix+stream,note)

    for tag,body in ((b'B',bz2.compress(data,9)),(b'L',lzma.compress(data,preset=6))):
        add(LABEL[tag]+' utuh',descriptor(tag,data,b'')+body)
    if data:
        if sparse:
            rule = min(sparse,key=lambda row:row[0])[1]
            seq,count = sparse_program(data,rule)
            programs(b'S','Koreksi terpisah',seq,detail=f'{pretty(count)} koreksi')
        archive = zip_program(data)
        if archive:
            seq,count = archive
            programs(b'A','Tata ulang ZIP',seq,detail=f'{pretty(count)} entri')
        a,b = split_program(data,tiny=tiny)
        programs(b'P','Blok adaptif',a)
        if a!=b:
            programs(b'P','Blok + zlib lokal',b)
        if book:
            # Kunci 16 byte. Index dibatasi supaya memori pencarian tetap wajar.
            stride = max(16,(len(book)+399999)//400000)
            idx = index_bytes(book,stride)
            d = delta_program(data,book,idx)
            programs(b'D','Salin rentang kamus',d,book)
            edges = unchanged_edges(data,book)
            if edges is not None and edges != d:
                programs(b'D','Awal dan akhir sama',edges,book)
            # Coba rencana blok dan salinan yang sejajar atau bergeser.
            c,e = split_program(data,book=book,idx=idx,tiny=tiny)
            if c!=d:
                programs(b'D','Blok + kamus',c,book)
            if e!=d and e!=c:
                programs(b'D','Blok + zlib + kamus',e,book)
            x = bytes(difference(data,book[:n].ljust(n,b'\0')))
            programs(b'X','XOR + kamus',x,book)
    restored,notes = unpack(best,n,book)
    check(restored==data,'Hasil pemulihan tidak sama dengan file sumber.')
    return best,trials,notes

def percent(raw,packed):
    if raw == 0:
        return 'tidak berlaku'
    x = (raw-packed)*100/raw
    if 99.999995 <= x < 100:
        return '>99,99999%'
    return (f'{x:.5f}'.rstrip('0').rstrip('.').replace('.',',')+'%')


def analyze(label,data,book=b'',verbose=True,**opts):
    print(f'\n{label}  |  {pretty(len(data))} byte',flush=True)
    result,trials,notes = search(data,book=book,**opts)
    if verbose:
        for name,size,detail in trials:
            print(f'  {name:<24} {pretty(size):>12} byte')
            if detail and detail!='pemenang v2':
                print('     '+detail)
    print(f'  Terpilih {method_name(result)}  |  {pretty(len(result))} byte')
    for note in notes:
        print('  '+note)
    if book and result[:4] not in (b'R63D',b'R63X'):
        print('  Resep terpilih dapat dipulihkan tanpa kamus tambahan.')
    print('  Pemulihan identik byte demi byte.')
    if len(result)<len(data):
        print(f'  Hemat {percent(len(data),len(result))} terhadap file asli.')
    else:
        print('  Mengirim file asli sama hematnya atau lebih hemat.')
    return result


def read_limited(path,limit):
    check(path.is_file(),f'Berkas masukan tidak ditemukan atau bukan file biasa. {path}')
    check(path.stat().st_size<=limit, 'Ukuran melebihi batas. Periksa --maks-mib.')
    with path.open('rb') as src:
        data = src.read(limit+1)
    check(len(data)<=limit,'Masukan terlalu besar.')
    return data


def save(path,body):
    # Mode xb mencegah penimpaan masukan atau hasil sebelumnya.
    with path.open('xb') as dest:
        dest.write(body)
    print(f'Tersimpan di {path}  |  {pretty(len(body))} byte')


def make_book(files,limit):
    # Paket berisi salinan byte dari berkas yang dipilih, tanpa nama atau path.
    out = bytearray(b'RKD1'+varint(len(files)))
    for path in files:
        check(len(out)<limit,'Kamus melampaui batas ukuran.')
        src=read_limited(path,limit-len(out))
        out.extend(varint(len(src)))
        out.extend(src)
        check(len(out)<=limit,'Kamus melampaui batas ukuran.')
    return bytes(out)


def demo():
    # Semua data uji di sini bersifat sintetis dan tidak perlu diunduh.
    rng=random.Random(666)
    def specimen(n):
        return bytes(rng.randrange(256) for _ in range(n))

    # Satu pola diagonal, satu deret bilangan, satu blok unik beserta salinannya.
    rows = b''.join(item*4 for item in (b'ABCDE',b'EABCD',b'DEABC',b'CDEAB',b'BCDEA'))
    geo = b64decode(rows*120)[:8192]
    ramp = bytes((11+i*7) % 256 for i in range(8192))
    rnd = specimen(8192)
    mixed = geo+ramp+rnd+rnd
    print('Uji lokal pada data buatan. Tidak ada file yang ditulis.')
    analyze('Bagian dengan pola berbeda',mixed,trace=True)
    old = specimen(32768)
    new = old[:9037]+b'Sisipan baru di tengah'+old[9037:]
    recipe=analyze('Sisipan dengan versi lama sebagai kamus',new,book=old,trace=True)
    check(recipe[:4] in (b'R63D',b'R63X'))
    try:
        unpack(recipe,book=old[::-1])
    except ValueError:
        print('  Kamus yang keliru ditolak.')
    else:
        raise ValueError('Uji penolakan kamus gagal.')
    analyze('Kontrol byte acak sistem operasi',os.urandom(32768),trace=True)


def batch(paths,book,cap,opts):
    before=old=new=0
    for path in paths:
        src=read_limited(path,cap)
        out,trials,notes=search(src,book=book,**opts)
        baseline=trials[0][1]
        before+=len(src)
        old+=baseline
        new+=len(out)
        print(f'{path.name}  |  asli {pretty(len(src))}  |  v2 {pretty(baseline)}  |  '
              f'v3 {pretty(len(out))}  |  {method_name(out)}  |  identik',flush=True)
    print(f'\n{len(paths)} file  |  asli {pretty(before)}  |  v2 {pretty(old)}  |  v3 {pretty(new)} byte')
    print(f'Penghematan terhadap total asli {percent(before,new)}. Terhadap v2 {percent(old,new)}.')
    if book:
        print(f'Kamus {pretty(len(book))} byte dihitung terpisah.')


def main():
    parser=argparse.ArgumentParser(description=__doc__,
                                    formatter_class=argparse.RawDescriptionHelpFormatter)
    sub=parser.add_subparsers(required=True,dest='action')
    sub.add_parser('demo',help='Uji lokal tanpa menulis file.')
    for cmd,desc in (
            ('analisis','Bandingkan ukuran dan tampilkan metode terpilih.'),
            ('buat','Buat resep setelah pemulihan terbukti identik.'),
            ('pulihkan','Pulihkan file dari resep.'),
            ('info','Baca resep dan periksa pemulihan tanpa menyimpan.'),
            ('uji','Bandingkan v2 dan v3 untuk satu atau lebih file.'),
            ('kamus','Gabungkan file yang dipilih sebagai satu kamus bersama.')):
        sp=sub.add_parser(cmd,help=desc)
        if cmd=='kamus':
            sp.add_argument('output',type=Path,help='Kamus baru yang berisi data sumber.')
        if cmd in ('uji','kamus'):
            sp.add_argument('files',nargs='+',type=Path,help='Daftar file.')
        else:
            sp.add_argument('input',type=Path)
        if cmd in ('buat','pulihkan'):
            sp.add_argument('output',type=Path,help='Tujuan baru. File lama tidak ditimpa.')
        sp.add_argument('--maks-mib',type=int,default=64,help='Batas file asli dan kamus dalam MiB.')
        if cmd!='kamus':
            sp.add_argument('--kamus',type=Path,help='File acuan atau paket kamus yang dimiliki kedua komputer.')
        if cmd in ('analisis','buat','uji'):
            widths=sp.add_mutually_exclusive_group()
            widths.add_argument('--lebar',type=int,help='Uji satu lebar pencarian Base64 global.')
            widths.add_argument('--maks-lebar',type=int,default=256,help='Batas pencarian global 1–4096. Bawaan 256.')
            sp.add_argument('--blok-min',type=int,default=16,choices=[16,32,64,128,256,512,1024],
                            help='Ukuran terkecil pada pembagian adaptif. Bawaan 16 byte.')
            sp.add_argument('--lapis',type=int,default=3,choices=range(0,MAX_LAYERS+1),
                            help='Batas pengemasan ulang. Pakai 0 untuk menonaktifkan.')
        if cmd=='buat':
            sp.add_argument('--hanya-hemat',action='store_true',help='Tulis resep hanya saat lebih kecil.')
    a=parser.parse_args()
    try:
        if a.action=='demo':
            return demo()
        cap=a.maks_mib*1024**2
        check(0 < cap < 2**60,'Batas ukuran tidak valid.')
        if a.action=='kamus':
            book=make_book(a.files,cap)
            save(a.output,book)
            print('Kamus berisi salinan data file sumber. Sediakan salinan yang sama di kedua komputer.')
            return
        book=read_limited(a.kamus,cap) if a.kamus else b''
        if a.kamus:
            check(bool(book),'Kamus kosong.')
        if a.action in ('analisis','buat','uji'):
            opts=dict(max_width=a.maks_lebar,fixed=a.lebar,tiny=a.blok_min,depth=a.lapis)
            if a.action=='uji':
                return batch(a.files,book,cap,opts)
            data=read_limited(a.input,cap)
            result=analyze(a.input.name,data,book,**opts)
            if a.action=='analisis':
                return
            if a.hanya_hemat and len(result)>=len(data):
                print('Tidak ada file yang ditulis.')
                return
        else:
            recipe=read_limited(a.input,2*cap+8192)
            result,notes=unpack(recipe,cap,book)
            print(f'{method_name(recipe)}  |  {pretty(len(recipe))} byte menjadi {pretty(len(result))} byte. CRC32 cocok.')
            for note in notes:
                print('  '+note)
            if a.action=='info':
                return
        save(a.output,result)
    except (OSError,EOFError,ValueError,OverflowError,struct.error,zlib.error,lzma.LZMAError) as exc:
        parser.exit(1,f'Gagal. {exc}\n')
    except MemoryError:
        parser.exit(1,'Memori tidak cukup. Coba file atau kamus yang lebih kecil.\n')


if __name__=='__main__':
    main()
