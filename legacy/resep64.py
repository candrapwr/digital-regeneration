#!/usr/bin/env python3
"""Eksperimen kompresi Base64 per baris. Python 3.8+ tanpa pustaka tambahan.

  python3 resep64.py demo
  python3 resep64.py buat asli.bin kirim.r64 --lebar 8
  python3 resep64.py pulihkan kirim.r64 hasil.bin

Kedua komputer memakai skrip yang sama. Hanya isi file yang dipulihkan.
Urutan karakter mengikuti nilai ASCII. Nomor susunan dimulai dari nol.
Lebar baris 4, 8, 12, ... hingga 256. Sisa blok terakhir disimpan mentah.
Skrip tetap membuat resep bila hasilnya membesar, untuk mengukur biayanya.
Proses berjalan di memori. Batas bawaan 64 MiB dapat diubah lewat --maks-mib.
"""
import argparse
from base64 import b64decode, b64encode
from collections import Counter
from functools import lru_cache
from math import factorial
import os
from pathlib import Path
import random
from struct import Struct
from zlib import crc32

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


def report(label, data, recipe, limit):
    check(decode(recipe, limit) == data, "Hasil berbeda dari data asli.")
    mode, width, _, _ = HEADER.unpack_from(recipe)
    print(f"{label} | {len(data)} byte menjadi {len(recipe)} byte | identik")
    if mode != SHORT:
        block = block_size(width)
        n = len(data) // block
        start = HEADER.size + block
        key = b64encode(recipe[HEADER.size:start])
        model = Pattern(key)
        mask_len = (n + 7) // 8 if mode == MIXED else 0
        other = sum(bin(x).count("1") for x in recipe[start:start + mask_len])
        print(f"  Pola {key.decode()} cocok pada {n - other} dari {n} baris.")
        print(f"  {model.total} susunan, {model.bits} bit per baris yang cocok.")
    if len(recipe) >= len(data):
        print("  Mengirim file asli sama hematnya atau lebih hemat.")


def demo():
    rng = random.Random(12345)
    chars = list(b"AAAABBBB")
    text = bytearray()
    for _ in range(1000):
        rng.shuffle(chars)
        text.extend(chars)
    base = b64decode(text)
    for name, data in [("Jumlah tetap, urutan diacak", base),
                       ("Sebagian baris berbeda", base[:5400] + os.urandom(600)),
                       ("Byte acak", os.urandom(6000))]:
        report(name, data, encode(data), len(data))


def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    subs = parser.add_subparsers(dest="action", required=True)
    subs.add_parser("demo", help="Uji tiga sampel tanpa menulis file.")
    for action in ("buat", "pulihkan"):
        sub = subs.add_parser(action)
        sub.add_argument("input", type=Path)
        sub.add_argument("output", type=Path, help="Gunakan nama file baru.")
        sub.add_argument("--maks-mib", type=int, default=64)
        if action == "buat":
            sub.add_argument("--lebar", type=int, default=8)
    args = parser.parse_args()
    if args.action == "demo":
        return demo()
    try:
        limit = args.maks_mib * 1024**2
        check(limit > 0, "Batas ukuran harus positif.")
        cap = limit if args.action == "buat" else limit * 2 + 1024
        check(args.input.stat().st_size <= cap, "File melewati batas --maks-mib.")
        source = args.input.read_bytes()
        if args.action == "buat":
            result = encode(source, args.lebar)
            report("Verifikasi", source, result, limit)
        else:
            result = decode(source, limit)
            print(f"CRC32 cocok. Ukuran hasil {len(result)} byte.")
        with args.output.open("xb") as target:
            target.write(result)
        print(f"Tersimpan di {args.output}")
    except (OSError, ValueError) as exc:
        parser.exit(1, f"Gagal. {exc}\n")


if __name__ == "__main__":
    main()
