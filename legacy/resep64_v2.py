#!/usr/bin/env python3
"""Resep Base64 v2. Pencarian rumus posisi dan uji pemulihan file.
Python 3.8+ tanpa dependensi tambahan. Kedua komputer memakai skrip ini.

  python3 resep64_v2.py demo
  python3 resep64_v2.py analisis contoh.bin
  python3 resep64_v2.py buat contoh.bin kirim.r64
  python3 resep64_v2.py info kirim.r64
  python3 resep64_v2.py pulihkan kirim.r64 pulih.bin

Gunakan --lebar 20 untuk menguji satu lebar, atau --maks-lebar 512
untuk memperluas pencarian otomatis. Lebar dihitung dalam karakter Base64.
Pencarian memakai sampel. Hasil pemenang selalu diuji terhadap semua byte.
Program melaporkan ukuran total di berkas, termasuk koreksi dan CRC32.
Hanya isi biner yang dipulihkan. Nama, waktu, dan izin file tidak disimpan.
Perintah buat menulis hasil eksperimen meski file asli lebih hemat.
File diproses di memori. Batas bawaan 64 MiB bisa diatur lewat --maks-mib.

Model G   i = r*w + c, karakter = P[(c - s*r) % p], p = panjang P
Model V   i = r*w + c, karakter = P[r % p]
Model F   i = r*w + c, indeks = (a*r + b*c + d) % 64
Urutan indeks mengikuti alfabet Base64 standar. r dan c mulai dari nol.
V1 memakai nomor permutasi. Z memakai zlib. R menyimpan byte asli.
"""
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


def unpack(blob, limit=LIMIT):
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


def search(data, max_width=256, fixed=None):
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
        consider('Rumus', prefix + patch, describe(rule) + f". Koreksi {count}.")
    consider('zlib', header('Z', size, crc) + zlib.compress(data, 9))
    # Uji v1 bila pola hitungan berulang dan masih mungkin mengalahkan pemenang.
    score, w, bits = enum_width(txt, fixed)
    if score > 0:
        min_bits = min(bits, 6*w)
        if (len(txt)//w*min_bits)//8 + HEADER.size < len(best):
            consider('Nomor susunan v1', encode(data, w), f"Lebar {w}.")
    consider('Asli dibungkus', header('R', size, crc) + data)
    restored, notes = unpack(best, max(size,1))
    check(restored == data, "Pemeriksaan byte demi byte gagal.")
    return best, trials, notes

def pretty(n):
    return f"{n:,}".replace(",", ".")


def analyze(title, data, maximum=256, fixed=None, verbose=True):
    print(f"\n{title}  |  {pretty(len(data))} byte")
    best, trials, notes = search(data, maximum, fixed)
    if verbose:
        for name, size, note in trials:
            print(f"  {name:<18} {pretty(size):>12} byte  {note}".rstrip())
        if not any(t[0] == 'Rumus' for t in trials):
            print("  Tidak ada pola posisi yang lolos seleksi sampel.")
    print(f"  Hasil {pretty(len(best))} byte. Pemulihan identik byte demi byte.")
    for line in notes:
        print("  " + line)
    if len(data) > len(best):
        saved = len(data)-len(best)
        rate = f"{100*saved/len(data):.5f}".rstrip("0").rstrip(".").replace(".", ",")
        if rate == "100":
            rate = ">99,99999"
        print(f"  Hemat {pretty(saved)} byte ({rate}%).")
    else:
        print("  File asli lebih hemat atau sama besar. Tidak perlu mengirim resep.")
    return best


def demo():
    # Buat data uji secara terpisah. Fungsi search hanya menerima byte hasilnya.
    n = 1024**2
    lines = [b'ABCDE', b'EABCD', b'DEABC', b'CDEAB', b'BCDEA']
    seq = b''.join(row*4 for row in lines)
    pure = b64decode(seq*(n//75+1))[:n]
    analyze("Uji 1. Diagonal teratur", pure, verbose=False)
    text = bytearray(b64encode(pure))
    m = len(text.rstrip(b'='))
    rng = random.Random(12345)
    for pos in rng.sample(range(m-1), m//100):
        text[pos] = ABC[rng.randrange(5, 64)]
    analyze("Uji 2. Sekitar 1% simbol Base64 diganti acak", b64decode(text), verbose=False)
    analyze("Uji 3. Byte acak dari sistem operasi", os.urandom(n), verbose=False)
    analyze("Uji 4. Berkas skrip ini", Path(__file__).read_bytes(), verbose=False)


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    subs = ap.add_subparsers(dest='action', required=True)
    subs.add_parser('demo', help='Jalankan uji lokal tanpa membuat file.')
    for action, helptext in (
        ('analisis', 'Cari rumus dan ukur hasil tanpa membuat file.'),
        ('buat', 'Cari rumus, verifikasi, lalu simpan resep terkecil yang diuji.'),
        ('info', 'Periksa isi resep dan verifikasi CRC32 tanpa menyimpan hasilnya.'),
        ('pulihkan', 'Bangun file dari resep tanpa file asal.')):
        sp = subs.add_parser(action, help=helptext)
        sp.add_argument('input', type=Path, help='File masukan.')
        if action in ('buat', 'pulihkan'):
            sp.add_argument('output', type=Path, help='Nama file baru. File lama tidak ditimpa.')
        sp.add_argument('--maks-mib', type=int, default=64, help='Batas ukuran file asli dalam MiB.')
        if action in ('buat', 'analisis'):
            width = sp.add_mutually_exclusive_group()
            width.add_argument('--lebar', type=int, help='Uji satu lebar baris dari 1 sampai 4096.')
            width.add_argument('--maks-lebar', type=int, default=256,
                               help='Lebar maksimum pencarian otomatis. Bawaan 256, maksimum 4096.')
        if action == 'buat':
            sp.add_argument('--hanya-hemat', action='store_true',
                            help='Lewati penulisan ketika ukuran resep tidak lebih kecil.')
    args = ap.parse_args()
    try:
        if args.action == 'demo':
            return demo()
        limit = args.maks_mib * 1024**2
        check(0 < limit <= 2**62, "Batas ukuran tidak valid.")
        packing = args.action in ('buat','analisis')
        cap = limit if packing else 2*limit+4096
        check(args.input.stat().st_size <= cap, "Masukan terlalu besar. Periksa --maks-mib.")
        source = args.input.read_bytes()
        check(len(source) <= cap, "Masukan melebihi batas.")
        if packing:
            result = analyze(args.input.name, source, args.maks_lebar, args.lebar)
            if args.action == 'analisis':
                return
            if args.hanya_hemat and len(result) >= len(source):
                print("Tidak ada file yang ditulis.")
                return
        else:
            result, notes = unpack(source, limit)
            print(f"Resep {pretty(len(source))} byte. Hasil {pretty(len(result))} byte. CRC32 cocok.")
            for line in notes:
                print("  "+line)
            if args.action == 'info':
                return
        with args.output.open('xb') as out:
            out.write(result)
        print(f"Tersimpan di {args.output}")
    except (ValueError, OSError, zlib.error, OverflowError, struct.error) as exc:
        ap.exit(1, f"Gagal. {exc}\n")
    except MemoryError:
        ap.exit(1, "Memori tidak cukup untuk memproses file ini.\n")


if __name__ == '__main__':
    main()
