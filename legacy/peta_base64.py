#!/usr/bin/env python3
"""Pemetaan Base64 target ke Base64 kamus. Python 3.8+, tanpa dependensi.

  python3 peta_base64.py uji data.csv kamus.bin --blok 4 8
  python3 peta_base64.py buat data.csv kamus.bin kirim.p64 --blok 4 8
  python3 peta_base64.py pulihkan kirim.p64 kamus.bin hasil.csv

Masukkan kedua file dalam bentuk aslinya. Skrip mengubah masing-masing
ke Base64 standar tanpa baris baru. Padding akhir dihitung dari ukuran.
Kamus boleh memakai kamus.bin yang dihasilkan oleh kamus_os.py.
Penerima harus memiliki kamus yang sama persis.

Format eksperimental P64A menyimpan alamat, deret alamat, dan indeks simbol.
Pengukuran tidak memakai kompresor lanjutan. Resep dapat lebih besar.
Gunakan --hanya-hemat pada perintah buat untuk melewatkan hasil yang membesar.
"""
import argparse
import hashlib
import struct
import zlib
from base64 import b64encode, b64decode
from pathlib import Path

ABC = b'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/'
HEADER = struct.Struct('>4sBQ16sI')
MIB = 1024**2


def check(test, why='Resep rusak atau terpotong.'):
    if not test:
        raise ValueError(why)


def size(n):
    return f'{n:,}'.replace(',', '.')


def standardize(raw):
    return b64encode(raw).rstrip(b'=')


def alphabet(d):
    # Setiap kode kecil menunjuk satu simbol menurut urutan kemunculan
    # pertama di kamus. Jika kamus sangat kecil, lengkapi dari alfabet baku.
    first = sorted((i,x) for x in ABC for i in [d.find(bytes([x]))] if i >= 0)
    present = bytes(x for i,x in first)
    return present+bytes(x for x in ABC if x not in present),len(present)


class Writer:
    def __init__(self):
        self.buf = bytearray()
        self.value = self.n = 0

    def put(self, x, k):
        self.value = (self.value << k) | x
        self.n += k
        while self.n >= 8:
            self.n -= 8
            self.buf.append(self.value >> self.n)
            self.value &= (1 << self.n)-1

    def integer(self, n):
        while n >= 128:
            self.put(128 | (n & 127), 8)
            n >>= 7
        self.put(n,8)

    def finish(self):
        if self.n:
            self.put(0,8-self.n)
        return bytes(self.buf)


class Reader:
    def __init__(self, data):
        self.data = data
        self.value = self.n = self.i = 0

    def get(self, k):
        while self.n < k:
            check(self.i < len(self.data))
            self.value = (self.value << 8) | self.data[self.i]
            self.i += 1
            self.n += 8
        self.n -= k
        v = self.value >> self.n
        self.value &= (1 << self.n)-1
        return v

    def integer(self):
        v = 0
        for shift in range(0,63,7):
            part = self.get(8)
            v |= (part & 127) << shift
            if part < 128:
                check(shift == 0 or part > 0)
                return v
        raise ValueError('Bilangan tidak valid.')


def locate(t,d,w):
    """Periksa semua titik awal di kamus, simpan posisi pertama setiap blok."""
    end = len(t)-len(t)%w
    if not end:
        return
    # Batasi memori. Untuk file besar, ulangi penelusuran per kelompok blok.
    step = 400000*w
    for start in range(0,end,step):
        stop = min(end,start+step)
        lookup = {t[i:i+w]:-1 for i in range(start,stop,w)}
        left = len(lookup)
        for j in range(len(d)-w+1):
            key = d[j:j+w]
            if lookup.get(key) == -1:
                lookup[key] = j
                left -= 1
                if left == 0:
                    break
        for i in range(start,stop,w):
            yield lookup[t[i:i+w]]
        del lookup


def pack(raw,book,w):
    from array import array
    check(2 <= w <= 64,'Lebar blok harus 2 sampai 64 karakter.')
    check(book,'Kamus kosong.')
    # Inilah kedua representasi yang digunakan dalam pencocokan.
    t = standardize(raw)
    d = standardize(book)
    symbols,distinct = alphabet(d)
    index = {x:i for i,x in enumerate(symbols)}
    bits = max(1,(len(d)-1).bit_length())
    pos = array('q',locate(t,d,w))
    wtr = Writer()
    i = matched = runs = in_runs = 0
    sample = example = None
    while i < len(pos):
        p = pos[i]
        if p < 0:
            # 0 dan w indeks simbol enam bit.
            wtr.put(0,1)
            for x in t[i*w:i*w+w]:
                wtr.put(index[x],6)
            i += 1
            continue
        if sample is None:
            sample = (i*w,p,t[i*w:i*w+w].decode('ascii'))
        count = 1
        if i+2 < len(pos) and pos[i+1] >= 0:
            delta = pos[i+1]-p
            count = 2
            while i+count < len(pos) and pos[i+count]>=0 and pos[i+count] == p+count*delta:
                count += 1
            signed = 2*delta if delta>=0 else -2*delta-1
            # Hanya pakai rumus jika kode lengkap lebih kecil dari alamat individual.
            extra = (max(1,(signed.bit_length()+6)//7) +
                     max(1,((count-3).bit_length()+6)//7))*8
            if count>=3 and bits+2+extra < (bits+2)*count:
                wtr.put(3,2)   # 11, p, langkah bertanda, jumlah dikurangi tiga.
                wtr.put(p,bits)
                wtr.integer(signed)
                wtr.integer(count-3)
                if example is None or count>example[-1]:
                    example=(i*w,p,delta,count)
                matched += count
                in_runs += count
                runs += 1
                i += count
                continue
        wtr.put(2,2)  # 10 dan satu posisi.
        wtr.put(p,bits)
        i += 1
        matched += 1
    for x in t[len(pos)*w:]:
        wtr.put(index[x],6)
    head = HEADER.pack(b'P64A',w,len(raw),hashlib.sha256(book).digest()[:16],zlib.crc32(raw))
    return head+wtr.finish(),(matched,len(pos),bits,runs,in_runs,sample,example,distinct)


def unpack(blob,book,limit=64*MIB):
    check(len(blob)>=HEADER.size)
    magic,w,n,digest,crc = HEADER.unpack_from(blob)
    check(magic==b'P64A' and 2<=w<=64,'Format resep tidak sesuai.')
    check(n<=limit,'Hasil melewati batas ukuran.')
    check(book and hashlib.sha256(book).digest()[:16]==digest,'Kamus berbeda atau kosong.')
    d=standardize(book)
    bits=max(1,(len(d)-1).bit_length())
    table,_=alphabet(d)
    rd=Reader(memoryview(blob)[HEADER.size:])
    length=(8*n+5)//6
    blocks,tail=divmod(length,w)
    target=bytearray()
    while blocks:
        if rd.get(1)==0:
            for _ in range(w):
                target.append(table[rd.get(6)])
            blocks-=1
            continue
        series=rd.get(1)
        p=rd.get(bits)
        step,count=0,1
        if series:
            h=rd.integer()
            step=h//2 if h%2==0 else -(h//2)-1
            count=rd.integer()+3
        check(count<=blocks)
        last=p+(count-1)*step
        check(0<=min(p,last) and max(p,last)+w<=len(d),'Alamat di luar kamus.')
        for j in range(count):
            start=p+j*step
            target.extend(d[start:start+w])
        blocks-=count
    for _ in range(tail):
        target.append(table[rd.get(6)])
    check(rd.i==len(rd.data) and rd.n<8 and rd.value==0)
    check(len(target)==length)
    data=b64decode(target+b'='*(-length%4),validate=True)
    check(len(data)==n and zlib.crc32(data)==crc and standardize(data)==target,
          'Pemulihan gagal melewati pemeriksaan isi.')
    return data


def read(path,limit):
    check(path.is_file() and path.stat().st_size<=limit,
          f'Periksa file dan batas --maks-mib untuk {path}.')
    data=path.read_bytes()
    check(len(data)<=limit)
    return data


def show(w,packet,stats):
    hits,count,bits,runs,in_runs,sample,example,distinct=stats
    ratio=100*hits/count if count else 0
    print(f'\nBlok {w} karakter · {size(hits)} dari {size(count)} cocok ({ratio:.4f}%).')
    print(f'Kamus memuat {distinct} simbol. Alamat tetap memakai {bits} bit.')
    print(f'{size(runs)} deret alamat mencakup {size(in_runs)} blok.')
    if sample:
        i,p,token=sample
        print(f"Contoh T[{i}:{i+w}] = D[{p}:{p+w}] = {token!r}.")
    if example:
        i,p,s,n=example
        print(f'Deret mulai T[{i}]. Posisi D = {p} + ({s}) × j untuk j dari 0 sampai {n-1}.')
    print(f'Resep {size(len(packet))} byte termasuk header. Hasil identik byte demi byte.')


def main():
    ap=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter)
    sub=ap.add_subparsers(dest='task',required=True)
    for action in ('uji','buat','pulihkan'):
        sp=sub.add_parser(action)
        sp.add_argument('input',type=Path)
        sp.add_argument('kamus',type=Path)
        if action!='uji':
            sp.add_argument('output',type=Path,help='File baru. Tidak menimpa file lama.')
        if action!='pulihkan':
            sp.add_argument('--blok',type=int,nargs='+',default=[4,8])
        if action=='buat':
            sp.add_argument('--hanya-hemat',action='store_true')
        sp.add_argument('--maks-mib',type=int,default=64)
    args=ap.parse_args()
    try:
        limit=args.maks_mib*MIB
        check(0<limit<=2**40,'Batas ukuran tidak valid.')
        book=read(args.kamus,limit)
        if args.task=='pulihkan':
            data=read(args.input,6*limit+128)
            result=unpack(data,book,limit)
            print('Ukuran, kamus, dan CRC32 cocok.')
        else:
            raw=read(args.input,limit)
            print(f'File asli {size(len(raw))} byte. Kamus {size(len(book))} byte.')
            print(f'Base64 tanpa padding · target {size((8*len(raw)+5)//6)} dan kamus {size((8*len(book)+5)//6)} karakter.')
            result=None
            for w in dict.fromkeys(args.blok):
                packet,stats=pack(raw,book,w)
                check(unpack(packet,book,limit)==raw,'Verifikasi gagal.')
                show(w,packet,stats)
                if result is None or len(packet)<len(result):
                    result=packet
            print(f'\nUkuran minimum yang diuji {size(len(result))} byte.')
            if len(result)>=len(raw):
                print('File asli lebih kecil atau sama besar.')
            if args.task=='uji' or (args.hanya_hemat and len(result)>=len(raw)):
                return
        with args.output.open('xb') as f:
            f.write(result)
        print(f'Tersimpan di {args.output}')
    except (OSError,ValueError,OverflowError,MemoryError) as exc:
        ap.exit(1,f'Gagal. {exc}\n')


if __name__=='__main__':
    main()
