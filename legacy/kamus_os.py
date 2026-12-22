#!/usr/bin/env python3
"""Eksperimen memakai file yang sama pada dua komputer. Python 3.8+.

1. Jalankan di A dan B dengan nama indeks berbeda, lalu tukarkan kedua indeks.
   python3 kamus_os.py indeks A.idx
   python3 kamus_os.py indeks B.idx

2. Di A, bangun kamus memakai indeks B. Di B, gunakan indeks A.
   python3 kamus_os.py bangun B.idx kamus.bin
   python3 kamus_os.py bangun A.idx kamus.bin
   Bandingkan ID kamus yang tercetak. Keduanya harus sama.

3. Di A, uji tata letak blok 4 byte dan buat resep jika lebih kecil.
   python3 kamus_os.py uji data.csv kamus.bin --blok 4
   python3 kamus_os.py buat data.csv kamus.bin data.mic --hanya-hemat

4. Jika ada resep, kirim hanya data.mic. Di B jalankan perintah ini.
   python3 kamus_os.py pulihkan data.mic kamus.bin hasil.csv

Secara bawaan program membaca font sistem. Gunakan --sumber berulang untuk
memilih file biasa apa saja atau folder font. Pilih sumber lokal yang sama
pada tahap indeks dan bangun. Hanya digest SHA-256 yang ada di indeks, tanpa
nama file. Indeks dapat menunjukkan bahwa file yang sudah dikenal tersedia.
Pilih berkas publik yang memang boleh dipakai bersama. Tidak ada akses jaringan.

Kamus mentah dapat pula dipakai dengan --kamus pada Resep64 v3. File .mic
khusus untuk percobaan ini. Isi asli dipulihkan byte demi byte tanpa metadata
sistem file. Hasil dapat membesar. Perhatikan juga biaya pertukaran indeks.
"""
import argparse
import hashlib
import os
import struct
import sys
import zlib
from pathlib import Path

MIB = 1024**2
MAX_BOOK = 16*MIB
HEADER = struct.Struct('>4sBQ16sI')
FONTS = {'.ttf', '.otf', '.ttc', '.otc', '.woff', '.woff2'}


def require(test, msg):
    if not test:
        raise ValueError(msg)


def number(n):
    return f'{n:,}'.replace(',', '.')


def save(path, data):
    with path.open('xb') as out:
        out.write(data)
    print(f'Tersimpan di {path} ({number(len(data))} byte).')


def load(path, limit):
    require(path.is_file(), f'File tidak ditemukan. {path}')
    require(path.stat().st_size <= limit, f'File melewati batas ukuran. {path}')
    with path.open('rb') as f:
        content = f.read(limit + 1)
    require(len(content) <= limit, 'File melebihi batas.')
    return content


def locations():
    if sys.platform == 'darwin':
        return [Path('/System/Library/Fonts'), Path('/Library/Fonts')]
    if os.name == 'nt':
        return [Path(os.environ.get('WINDIR', r'C:\Windows')) / 'Fonts']
    return [Path('/usr/share/fonts'), Path('/usr/local/share/fonts')]


def list_sources(selected):
    for root in selected or locations():
        if root.is_symlink():
            if selected:
                raise ValueError(f'Pilih file atau folder asli, bukan tautan. {root}')
            continue
        if root.is_file():
            yield root
        elif root.is_dir():
            for parent, dirs, files in os.walk(root, followlinks=False):
                for name in files:
                    path = Path(parent)/name
                    if path.suffix.lower() in FONTS and not path.is_symlink() and path.is_file():
                        yield path
        elif selected:
            raise ValueError(f'Sumber tidak ditemukan. {root}')


def digest_file(path, output=None):
    h = hashlib.sha256()
    with path.open('rb') as f:
        while True:
            chunk = f.read(MIB)
            if not chunk:
                break
            h.update(chunk)
            if output is not None and len(output) < MAX_BOOK:
                output.extend(chunk[:MAX_BOOK-len(output)])
    return h.digest()


def catalog(selected):
    table = {}
    for path in list_sources(selected):
        try:
            if path.stat().st_size:
                table[digest_file(path)] = path
        except OSError as err:
            if selected:
                raise
            print(f'Sumber dilewati. {err}', file=sys.stderr)
    require(table, 'Tidak ada sumber yang dapat dibaca. Pilih --sumber.')
    return table


def make_book(table, remote):
    require(remote[:4] == b'KID1' and len(remote)%32 == 4, 'Format indeks salah.')
    keys = set(remote[i:i+32] for i in range(4,len(remote),32))
    matches = sorted(keys.intersection(table))
    require(matches, 'Tidak ditemukan file identik dengan indeks komputer lain.')
    book = bytearray()
    count = 0
    for key in matches:
        require(key == digest_file(table[key], book), 'File berubah. Buat ulang indeks.')
        count += 1
        if len(book) == MAX_BOOK:
            break
    print(f'{len(matches)} file identik. Memakai byte dari {count} file.')
    print('ID kamus', hashlib.sha256(book).hexdigest())
    return bytes(book)


def address_size(book):
    require(0 < len(book) <= MAX_BOOK,'Kamus harus berisi 1 byte sampai 16 MiB.')
    return max(1, ((len(book)-1).bit_length()+7)//8)


def pack(data, book, width):
    """Uji setiap posisi awal dalam kamus. Blok target tidak tumpang tindih."""
    size = address_size(book)
    require(2 <= width <= 64,'Lebar blok valid dari 2 hingga 64.')
    count = len(data)//width
    mask = bytearray((count+7)//8)
    body = bytearray()
    found = 0
    # Batasi jumlah potongan yang disimpan bersamaan pada file besar.
    for left in range(0,count,400000):
        right = min(count,left+400000)
        positions = {data[j*width:(j+1)*width]: None for j in range(left,right)}
        remaining = len(positions)
        for i in range(len(book)-width+1):
            piece = book[i:i+width]
            if positions.get(piece,-1) is None:
                positions[piece] = i
                remaining -= 1
                if remaining == 0:
                    break
        for j in range(left,right):
            piece = data[j*width:(j+1)*width]
            ref = positions[piece]
            if ref is None:
                body.extend(piece)
            else:
                mask[j//8] |= 1 << (j%8)
                body.extend(ref.to_bytes(size,'big'))
                found += 1
        del positions
    body.extend(data[count*width:])
    header = HEADER.pack(b'MIC1',width,len(data),hashlib.sha256(book).digest()[:16],
                         zlib.crc32(data))
    return b''.join((header,mask,body)),found,count,len(mask)


def unpack(packet, book, limit):
    size = address_size(book)
    require(len(packet) >= HEADER.size, 'Resep terpotong.')
    magic,width,n,h,crc = HEADER.unpack_from(packet)
    require(magic == b'MIC1' and 2 <= width <= 64, 'Format resep salah.')
    require(n <= limit, 'Hasil melampaui batas --maks-mib.')
    require(h == hashlib.sha256(book).digest()[:16], 'Kamus berbeda.')
    count,tail = divmod(n,width)
    offset = HEADER.size + (count+7)//8
    require(offset+tail <= len(packet), 'Resep terpotong.')
    if count%8:
        require(packet[offset-1] < (1 << (count%8)), 'Bit penanda tidak sah.')
    out = bytearray()
    for j in range(count):
        ref = packet[HEADER.size+j//8] & (1 << (j%8))
        length = size if ref else width
        require(offset+length <= len(packet), 'Data blok terpotong.')
        piece = packet[offset:offset+length]
        offset += length
        if ref:
            p = int.from_bytes(piece,'big')
            require(p+width <= len(book),'Posisi kamus di luar batas.')
            piece = book[p:p+width]
        out.extend(piece)
    require(len(packet)-offset == tail, 'Ukuran sisa tidak sesuai.')
    out.extend(packet[offset:])
    require(len(out) == n and zlib.crc32(out) == crc, 'Pemeriksaan hasil gagal.')
    return bytes(out)


def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    subs = parser.add_subparsers(dest='task',required=True)
    for name in ('indeks','bangun','uji','buat','pulihkan'):
        sub = subs.add_parser(name)
        if name == 'bangun':
            sub.add_argument('remote',type=Path,help='Indeks dari komputer lain.')
        if name in ('indeks','bangun'):
            sub.add_argument('--sumber',action='append',type=Path,
                             help='File pilihan atau folder font. Dapat diulang.')
        else:
            sub.add_argument('input',type=Path)
            sub.add_argument('book',type=Path)
            sub.add_argument('--maks-mib',type=int,default=64)
        if name in ('buat','uji'):
            sub.add_argument('--blok',type=int,default=4,help='Lebar blok 2 hingga 64 byte.')
        if name == 'buat':
            sub.add_argument('--hanya-hemat',action='store_true')
        if name != 'uji':
            sub.add_argument('output',type=Path,help='Nama file baru.')
    a = parser.parse_args()
    try:
        if a.task in ('indeks','bangun'):
            table = catalog(a.sumber)
            if a.task == 'indeks':
                print(f'{len(table)} file unik.')
                return save(a.output,b'KID1'+b''.join(sorted(table)))
            return save(a.output,make_book(table,load(a.remote,MAX_BOOK)))
        limit = a.maks_mib*MIB
        require(0 < limit < 2**60,'Batas ukuran tidak valid.')
        book = load(a.book,MAX_BOOK)
        if a.task == 'pulihkan':
            return save(a.output,unpack(load(a.input,2*limit+HEADER.size),book,limit))
        data = load(a.input,limit)
        packet,hits,count,flags = pack(data,book,a.blok)
        require(unpack(packet,book,limit) == data, 'Verifikasi byte demi byte gagal.')
        ratio = 100*hits/count if count else 0
        print(f'Cocok {number(hits)} dari {number(count)} blok ({ratio:.3f}%).')
        print(f'Alamat {address_size(book)} byte per blok cocok. Penanda {number(flags)} byte. '
              f'Header {HEADER.size} byte.')
        print(f'Asli {number(len(data))} byte. Resep {number(len(packet))} byte. '
              'Pulih identik.')
        if len(packet) < len(data):
            print(f'Hemat {number(len(data)-len(packet))} byte sebelum biaya pertukaran indeks.')
        else:
            print('Mengirim data asli lebih kecil atau sama besar.')
        if a.task == 'buat' and (not a.hanya_hemat or len(packet)<len(data)):
            save(a.output,packet)
    except (OSError, ValueError, OverflowError, MemoryError) as exc:
        parser.exit(1,f'Gagal. {exc}\n')


if __name__ == '__main__':
    main()
