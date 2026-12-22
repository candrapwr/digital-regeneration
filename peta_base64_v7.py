#!/usr/bin/env python3
"""Peta Base64 v7 · resep bertingkat, kamus bersama, dan model isi file.
Python 3.8+ dengan pustaka standar. NumPy opsional untuk pemindaian v6.

  python3 peta_base64_v7.py demo
  python3 peta_base64_v7.py uji data.csv kamus.bin --banding
  python3 peta_base64_v7.py buat data.csv kamus.bin kirim.p64 --hanya-hemat
  python3 peta_base64_v7.py pulihkan kirim.p64 kamus.bin hasil.csv

Kirim hanya paket .p64 jika kedua komputer sudah memiliki program dan
kamus identik. Versi OS sama belum menjamin isi kamus sama. Header 33 byte
memuat format, metode, panjang hasil, 16 byte sidik kamus dan CRC32 hasil.
Tiap cabang berhenti saat pilihan berikutnya tidak lagi menghemat byte
atau mencapai batas 32 lapisan. Semua ukuran mencakup parameter, tabel dan header.

Gunakan --peta untuk membatasi pencarian ke pemetaan kamus dan
--tahap-v6 untuk melihat pengaruh lapisan berikutnya pada v6 saja.
Bawaan mencoba blok 4, 8 dan 48 karakter Base64 hingga tahap terakhir.
--lanjut lama.p64 memakai kembali resep P64B–F setelah verifikasi terhadap
target dan kamus. --cepat melewatkan pencarian virtual v6 yang mahal.
Mode bawaan juga menguji pengodean langsung dan model khusus untuk
angka desimal dan JPEG tertentu. Periksa kolom metode sebelum menyimpulkan
manfaat kamus. Setiap pemenang dipulihkan dan dibandingkan dengan masukan.
Pencarian bersifat terbatas. Tidak ada jaminan minimum global.

Gunakan data tepercaya. Pemulihan memeriksa kesalahan yang tidak disengaja.
Program membaca data ke memori. --maks-mib membatasi ukuran berkas,
sedangkan pemakaian RAM untuk indeks bisa jauh lebih besar.
"""
from array import array
from functools import lru_cache
from math import comb
from collections import Counter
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


def unpack_a(blob,book,limit=64*MIB):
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


def occurrences(texts, d, w, k):
    """Indeks semua titik awal yang relevan. Simpan awal dan sampel posisi alternatif."""
    wanted = {}
    for t in texts:
        for i in range(0, len(t)-w+1, w):
            wanted[t[i:i+w]] = None
    n = len(d)
    # K=1 hanya melihat kecocokan pertama.
    # Simpan separuh awal, sisanya tersebar di bagian kamus yang berbeda.
    fixed = max(1, (k+1)//2)
    bins = k-fixed
    step = max(1,(n+bins-1)//bins) if bins else 1
    get = wanted.get
    for j in range(n-w+1):
        s = d[j:j+w]
        row = get(s, False)
        if row is False:
            continue
        if row is None:
            wanted[s] = [j]
        elif len(row) < k:
            row.append(j)
        elif bins:
            # Isi slot belakang dengan alternatif yang tersebar. Posisi
            # pertama selalu disimpan walaupun ada banyak kemunculan.
            if row[-1]//step == j//step:
                row[-1] = j
            else:
                row.pop(fixed)
                row.append(j)
    return {s:tuple(v) for s,v in wanted.items() if v}


# Pembatas memori per halaman. Batas ini bagian dari format P64B dan P64C.
PAGE = 400000
MAX_RUN = 2049
MAX_TABLE = 12
LITERAL, PLAIN, DIRECT, SERIES, SHORT = range(5)


def zigzag(n):
    return n*2 if n >= 0 else -2*n-1


def signed(n):
    return -(n//2)-1 if n%2 else n//2


def delta_type(value, bits):
    if bits>6 and -32<=value<32:
        return 0
    if bits>12 and -2048<=value<2048:
        return 1
    if bits>18 and -131072<=value<131072:
        return 2
    return 3


def choose_table(tokens, choices, bits):
    """Jalur termurah untuk satu urutan entri tabel, termasuk ukuran selisih."""
    if not tokens:
        return [],0
    costs = [bits]*len(choices[tokens[0]])
    back = []
    lens = (6,12,18,bits)
    for a,b in zip(tokens,tokens[1:]):
        prev,cur = choices[a],choices[b]
        first = min(range(len(costs)),key=costs.__getitem__)
        new,parents = [],[]
        for p in cur:
            low = costs[first] + bits + 2
            arg = first
            for j,q in enumerate(prev):
                v = costs[j]+2+lens[delta_type(p-q,bits)]
                if v<low:
                    arg,low = j,v
            new.append(low)
            parents.append(arg)
        costs = new
        back.append(parents)
    j = min(range(len(costs)),key=costs.__getitem__)
    price = costs[j]
    route = [choices[tokens[-1]][j]]
    for t,parents in zip(reversed(tokens[:-1]),reversed(back)):
        j=parents[j]
        route.append(choices[t][j])
    return route[::-1],price


# Urutkan alamat kiri. Setiap kelompok 32 entri memilih parameter
# Exp-Golomb yang termurah, termasuk 5 bit parameter per kelompok.
def grouped_entries(entries):
    last=0
    for i in range(0,len(entries),32):
        chunk=[]
        for p,code in entries[i:i+32]:
            check(p>=last)
            chunk.append((p-last,code))
            last=p
        def cost(k):
            return sum(2*((gap>>k)+1).bit_length()-1+k for gap,_ in chunk)
        max_k=min(31,max(gap.bit_length() for gap,_ in chunk))
        k=min(range(max_k+1),key=cost)
        yield k,chunk


def extra_table_cost(entries):
    return sum(5+sum(2*((gap>>k)+1).bit_length()-1+k+view_bits(code)
                     for gap,code in chunk)
               for k,chunk in grouped_entries(entries))


def put_table(writer,q,positions,bits,entries=()):
    if entries:
        writer.put(15,4)
    writer.put(q,4)
    if not q:
        return
    writer.put(len(positions)+len(entries)-1,q)
    if entries:
        writer.put(len(entries)-1,q)
    if positions:
        writer.put(positions[0],bits)
    for before,now in zip(positions,positions[1:]):
        tag=delta_type(now-before,bits)
        writer.put(tag,2)
        if tag==3:
            writer.put(now,bits)
        else:
            writer.put(zigzag(now-before),6*(tag+1))
    for k,chunk in grouped_entries(entries):
        writer.put(k,5)
        for gap,code in chunk:
            high=(gap>>k)+1
            writer.put(high,2*high.bit_length()-1)
            writer.put(gap&((1<<k)-1),k)
            put_view(writer,code)


def get_table(reader,bits,d,w,allow_virtual=False):
    q=reader.get(4)
    extra=q==15
    if extra:
        check(allow_virtual)
        q=reader.get(4)
        check(q>0)
    check(q<=MAX_TABLE)
    if not q:
        return 0,[]
    total=1+reader.get(q)
    m=1+reader.get(q) if extra else 0
    check(m<=total)
    amount=total-m
    offsets=[reader.get(bits)] if amount else []
    for _ in range(1,amount):
        tag=reader.get(2)
        p=reader.get(bits) if tag==3 else offsets[-1]+signed(reader.get(6*(tag+1)))
        offsets.append(p)
    check(all(0<=p<=len(d)-w for p in offsets),'Alamat tabel di luar kamus.')
    table=[d[p:p+w] for p in offsets]
    p=0
    for i in range(m):
        if i%32==0:
            k=reader.get(5)
            check(k<=bits)
        zeros=0
        while not reader.get(1):
            zeros+=1
            check(zeros<=bits)
        p+=(((1<<zeros)+reader.get(zeros)-1)<<k)+reader.get(k)
        code=get_view(reader)
        pos=len(d)-p-w if code>=8*384 else p
        table.append(virtual_slice(d,code,pos,w))
    return q,table


def step_type(delta,w):
    if delta==0:
        return 0
    if delta==w:
        return 1
    if -32<=delta<32:
        return 2
    return 3


# P64C memakai biaya linear yang sama dengan P64B. Untuk langkah besar,
# P64B menyimpan selisih bertanda dalam bits+1 bit. P64C memakai satu bit
# pemilih dan alamat berikutnya selebar bits, atau menyimpan rumus baru.
QUAD, MOD, GEO, FIB, GRID = range(5)
NAMES = ('kuadrat', 'modular', 'geometris', 'rekursif', 'kisi 2D')
MIN_LEN = (4, 4, 3, 3, 4)
MAX_COLS = 128


def param_fields(x,w,bits):
    """Parameter bertanda. Nol dan lebar blok sangat umum sebagai langkah."""
    tag=step_type(x,w)
    yield tag,2
    if tag==2:
        yield zigzag(x),6
    elif tag==3:
        z=zigzag(x)
        # Selisih kedua dan modulus dapat melebihi ukuran kamus.
        widths=(12,18,24,bits+3)
        selector=min((i for i,k in enumerate(widths) if z < (1<<k)),
                     key=widths.__getitem__)
        yield selector,2
        yield z,widths[selector]


def read_param(rd,w,bits):
    tag=rd.get(2)
    if tag<2:
        return (0,w)[tag]
    width=6 if tag==2 else (12,18,24,bits+3)[rd.get(2)]
    return signed(rd.get(width))


def model_fields(desc,w,bits):
    # Kode 5 dan 6 mempersingkat dua bentuk kisi yang sering ditemui.
    kind,*args=desc
    if kind==GRID:
        cols,dy,dx=args
        if cols==2 and dx in (0,w):
            yield (5 if dx==w else 6),3
            args=[dy]
        else:
            yield GRID,3
            yield min(3,cols-2),2
            if cols>=5:
                yield cols-5,7
            args=[dy,dx]
    else:
        yield kind,3
    for x in args:
        yield from param_fields(x,w,bits)


def read_model(rd,w,bits,kind):
    def param():
        return read_param(rd,w,bits)
    if kind==QUAD:
        d,h=param(),param()
        check(h!=0)
        return QUAD,d,h
    if kind==MOD:
        d,m=param(),param()
        check(0<abs(d)<m)
        return MOD,d,m
    if kind==GEO:
        b=param()
        check(b>=2)
        return GEO,b
    if kind==FIB:
        q=param()
        check(q>=0)
        return FIB,q
    if kind in (5,6):
        return GRID,2,param(),w if kind==5 else 0
    check(kind==GRID)
    cols=rd.get(2)+2
    if cols==5:
        cols+=rd.get(7)
    check(cols<=MAX_COLS)
    return GRID,cols,param(),param()


def positions(p,desc,count):
    """Bangkitkan alamat satu per satu agar pembaca bisa mengecek batas."""
    if isinstance(desc,int):
        for j in range(count):
            yield p+j*desc
    elif desc[0]==QUAD:
        _,step,second=desc
        for _ in range(count):
            yield p
            p+=step
            step+=second
    elif desc[0]==MOD:
        _,step,m=desc
        check(0<=p<m)
        for _ in range(count):
            yield p
            p=(p+step)%m
    elif desc[0]==GEO:
        for _ in range(count):
            yield p
            p*=desc[1]
    elif desc[0]==FIB:
        q=desc[1]
        for _ in range(count):
            yield p
            p,q=q,p+q
    else:
        _,cols,dy,dx=desc
        for j in range(count):
            row,col=divmod(j,cols)
            yield p+dy*row+dx*col


def formula(p,desc):
    if isinstance(desc,int):
        return f'{p} + ({desc}) × j'
    if desc[0]==QUAD:
        return f'{p} + ({desc[1]}) × j + ({desc[2]}) × j × (j−1) / 2'
    if desc[0]==MOD:
        return f'({p} + ({desc[1]}) × j) mod {desc[2]}'
    if desc[0]==GEO:
        return f'{p} × {desc[1]}^j'
    if desc[0]==FIB:
        return f'P[0]={p}, P[1]={desc[1]}, P[j]=P[j−1]+P[j−2] untuk j ≥ 2'
    _,cols,dy,dx=desc
    return f'{p} + ({dy}) × (j // {cols}) + ({dx}) × (j mod {cols})'


def put_series(out,p,desc,length,w,bits,extended):
    if isinstance(desc,int):
        tag=step_type(desc,w)
        out.put(tag,2)
        if tag==2:
            out.put(zigzag(desc),6)
        elif tag==3:
            if extended:
                out.put(0,1)
                out.put(p+desc,bits)
            else:
                out.put(zigzag(desc),bits+1)
    else:
        check(extended)
        out.put(7,3)
        for value,width in model_fields(desc,w,bits):
            out.put(value,width)
    out.put(int(length>9),1)
    out.put(length-2,11 if length>9 else 3)


def get_series(rd,p,w,bits,extended,allow_patch=False,allow_affine=False,allow_virtual=False):
    tag=rd.get(2)
    if tag<2:
        desc=(0,w)[tag]
    elif tag==2:
        desc=signed(rd.get(6))
        if desc==w and allow_virtual:
            return get_virtual_series(rd)
        if desc==0:
            check(allow_affine,'Penanda transformasi tidak sah.')
            has_fix=rd.get(1)
            params=rd.get(6),rd.get(6),rd.get(6)
            model,length=get_series(rd,p,w,bits,True)
            check(not has_fix or length>=3)
            return (AFFINE,model,params,has_fix),length
    elif not extended:
        desc=signed(rd.get(bits+1))
    elif not rd.get(1):
        desc=rd.get(bits)-p
        if desc==0 and allow_virtual and w>=32:
            return get_virtual_series(rd)
    else:
        kind=rd.get(3)
        if kind==7 and allow_patch:
            # Satu lapis koreksi saja. Pelolosan kedua akan ditolak.
            desc,length=get_series(rd,p,w,bits,True)
            check(length>=3)
            return (PATCH,desc),length
        desc=read_model(rd,w,bits,kind)
    large=rd.get(1)
    length=2+rd.get(11 if large else 3)
    check(not large or length>9)
    if isinstance(desc,tuple):
        check(length>=MIN_LEN[desc[0]])
        if desc[0]==GRID:
            check(length>=desc[1]+2)
    return desc,length


def arithmetic_paths(rows,w,bits):
    """Hitung panjang deret untuk semua pasangan posisi yang disimpan.
    Panjang dari p dengan langkah s = 1 + panjang dari p+s pada baris berikut.
    Untuk kelas biaya sama cukup simpan deret terpanjang, semua awalan sah.
    """
    n=len(rows)
    options=[None]*n
    previous={}
    for i in range(n-2,-1,-1):
        starts,following=rows[i],rows[i+1]
        if not starts or not following:
            previous={}
            continue
        # Jika semua blok di sini sama, satu langkah nol bisa sangat murah.
        # Tetap uji langkah lain agar bisa melanjutkan ke blok berbeda.
        current={}
        winners={}
        for p in starts:
            for nxt in following:
                delta=nxt-p
                length=min(MAX_RUN,1+previous.get((nxt,delta),1))
                current[p,delta]=length
                kind=step_type(delta,w)
                stepbits=(0,0,6,bits+1)[kind]
                old=winners.get(stepbits)
                if old is None or old[0]<length:
                    winners[stepbits]=(length,p,delta)
        previous=current
        paths=[]
        longest=1
        for stepbits,(length,p,delta) in sorted(winners.items()):
            if length<=longest:
                continue
            # Rasio biaya langkah sama untuk panjang 2..9 atau 10..2049.
            # Simpan ujung terpanjang tiap kelas. solve dapat memilih awalan yang lebih pendek.
            if longest<9:
                paths.append((min(length,9),p,delta,stepbits+6))
            if length>9:
                paths.append((length,p,delta,stepbits+14))
            longest=length
        options[i]=paths
    return options


def guesses(rows,i):
    """Cari kandidat dengan mempertemukan selisih dua pasang alamat.

    Untuk empat posisi p,q,r,s, pola kuadrat memenuhi (s-p)/3 = r-q.
    Kisi dua kolom memenuhi s-r = q-p. Pada pola modular, dua langkah
    yang berbeda harus berlawanan tanda dan berjarak m.
    """
    a,b,c=rows[i],rows[i+1],rows[i+2]
    stop=min(MAX_RUN,len(rows)-i)
    fourth=rows[i+3] if stop>=4 else ()
    last=set(fourth)
    third=set(c)
    # Gunakan dua indeks sementara. Kombinasi tiga calon hanya diperiksa
    # bila selisihnya sudah cocok dengan pasangan dari sisi lain.
    diagonal={}
    across={}
    for s in fourth:
        for p in a:
            distance=s-p
            if distance%3==0:
                diagonal.setdefault(distance//3,[]).append(p)
        for r in c:
            across.setdefault(s-r,[]).append(r)
    for q in b:
        repeated=[]
        for r in c:
            diff=r-q
            for p in diagonal.get(diff,()):
                second=diff-(q-p)
                if second:
                    yield p,(QUAD,q-p,second)
            if diff and r+diff in last:
                repeated.append(r)
        for p in a:
            step=q-p
            if p+q in third and p+q:
                yield p,(FIB,q)
            if p and q>p and q%p==0 and q*(q//p) in third:
                yield p,(GEO,q//p)
            if not fourth:
                continue
            nextpos=q+step
            # Setelah dua langkah berbeda, langkah ketiga harus sama
            # dengan salah satu dari keduanya.
            for r in across.get(step,()):
                if r!=nextpos:
                    yield p,(GRID,2,r-p,step)
                diff=r-q
                m=abs(step-diff)
                if m>max(p,q,r):
                    yield p,(MOD,min((step,diff),key=abs),m)
            if step:
                for r in repeated:
                    diff=r-q
                    m=abs(step-diff)
                    if m>max(p,q,r) and r+step not in last:
                        yield p,(MOD,min((step,diff),key=abs),m)
            if nextpos not in third:
                continue
            # Kisi dapat memiliki lebih dari dua kolom.
            # Periksa juga bila batas modulus baru dilewati setelah beberapa blok.
            # Batasi panjang awal yang diuji agar biaya pencarian terkendali.
            for j in range(3,min(MAX_COLS,stop-2)+1):
                expected=p+j*step
                prev=expected-step
                after=rows[i+j+1]
                if not after:
                    break
                for r in rows[i+j]:
                    if r==expected:
                        continue
                    if r+step in after:
                        yield p,(GRID,j,r-p,step)
                    if step:
                        m=abs(r-expected)
                        if m>max(p,prev,r) and (r+step)%m in after:
                            small=min((step,step%m,step%m-m),key=abs)
                            yield p,(MOD,small,m)
                if expected not in rows[i+j]:
                    break


def min_length(desc):
    if isinstance(desc,int):
        return 2
    return desc[1]+2 if desc[0]==GRID else MIN_LEN[desc[0]]


def pair_grid(a,b,w,bits):
    """Pilih dua alamat hemat untuk pasangan blok yang berulang panjang."""
    best=None
    for p in a:
        for q in b:
            desc=(GRID,2,0,q-p)
            price=3+sum(k for _,k in model_fields(desc,w,bits))
            if best is None or price<best[0]:
                best=price,p,desc
            if q-p==w:
                return best
    return best


def add_models(rows,paths,w,bits):
    """Tambahkan deret sah ke daftar pilihan. Semua alamat wajib cocok."""
    n=len(rows)
    repeats=2
    pair_cache={}
    for i in range(n-3,-1,-1):
        a,b,c=rows[i],rows[i+1],rows[i+2]
        # Satu tuple posisi dipakai bersama oleh semua blok yang isinya sama.
        repeats=min(MAX_RUN,repeats+1) if a is c else 2
        if not (a and b and c):
            continue
        cap=min(MAX_RUN,n-i)
        # Bila deret linear murah sudah mencakup seluruh jangkauan,
        # rumus lain tidak bisa memperbaiki biaya awalan di sini.
        if any(k==cap and extra<=(12 if k<=9 else 20)
               for k,_,_,extra in paths[i]):
            continue
        winners={}
        if repeats>=4 and a is b:
            # Blok identik sudah punya langkah nol. Cek juga awal baris
            # yang dapat membentuk kisi dengan langkah kolom nol.
            if repeats>MAX_COLS or (i>0 and rows[i-1] is a):
                continue
        elif repeats>=12:
            # Jalan pintas untuk ABAB panjang. Coba kisi dua kolom
            # yang mengulang baris sama, lalu cari lagi dekat ujung.
            key=id(a),id(b)
            if key not in pair_cache:
                if len(pair_cache)>=1024:
                    pair_cache.clear()
                pair_cache[key]=pair_grid(a,b,w,bits)
            price,p,desc=pair_cache[key]
            winners[4,price]=repeats,p,desc
        if not winners:
            for p,desc in guesses(rows,i):
                length=0
                for pos in positions(p,desc,cap):
                    if pos not in rows[i+length]:
                        break
                    length+=1
                low=min_length(desc)
                if length<low:
                    continue
                # Biaya setelah alamat awal, sebelum bit panjang.
                price=3+sum(k for _,k in model_fields(desc,w,bits))
                key=low,price
                if key not in winners or winners[key][0]<length:
                    winners[key]=(length,p,desc)
        if not winners:
            continue
        choices=paths[i]
        for (low,price),(length,p,desc) in sorted(winners.items()):
            for limit,extra in ((min(9,length),price+4),(length,price+12)):
                if limit<low or (extra==price+12 and limit<=9):
                    continue
                # Setiap pilihan bisa dipotong di sepanjang kelas panjangnya.
                start=max(low,10 if limit>9 else 2)
                if any(k>=limit and (k>9)==(limit>9) and cost<=extra and
                       min_length(model)<=start for k,_,model,cost in choices):
                    continue
                choices.append((limit,p,desc,extra))


# P64D. Prefiks 111111 sesudah alamat awal belum pernah dipakai di P64C.
# Prefiks ini diikuti resep deret P64C biasa, lalu daftar koreksi.
PATCH=5
CHAR, BLOCK, REF, FLIP=range(4)
FIX_NAMES=('karakter','blok utuh','alamat pengganti','bit')
MAX_FIX=512
SIX={ch:i for i,ch in enumerate(ABC)}
ONES=tuple(bin(i).count('1') for i in range(64))


@lru_cache(maxsize=16384)
def rank_bits(n,m):
    """Lebar untuk satu nomor di antara C(n,m) kemungkinan himpunan posisi."""
    return (comb(n,m)-1).bit_length()


def put_locations(out,n,where):
    m=len(where)
    check(1<=m<=min(n,MAX_FIX))
    # Kode Elias gamma untuk banyak koreksi. Posisi diurutkan mulai dari nol.
    out.put(m,2*m.bit_length()-1)
    rank=sum(comb(pos,j) for j,pos in enumerate(where,1))
    check(0<=rank<comb(n,m))
    out.put(rank,rank_bits(n,m))


def get_locations(rd,n):
    zeros=0
    while rd.get(1)==0:
        zeros+=1
        check(zeros<MAX_FIX.bit_length())
    m=(1<<zeros)+rd.get(zeros)
    check(m<=min(n,MAX_FIX),'Jumlah koreksi di luar batas.')
    rank=rd.get(rank_bits(n,m))
    check(rank<comb(n,m),'Nomor kombinasi posisi tidak valid.')
    result=[0]*m
    stop=n
    for j in range(m,0,-1):
        lo,hi=j-1,stop
        while lo+1<hi:
            middle=(lo+hi)//2
            if comb(middle,j)<=rank:
                lo=middle
            else:
                hi=middle
        result[j-1]=lo
        rank-=comb(lo,j)
        stop=lo
    check(rank==0)
    return result


def correction_price(length,w,bits,bad,chars,flips,all_refs):
    """Blok pertama dan terakhir selalu cocok. Hanya bagian tengah dikoreksi."""
    blocks=length-2
    # Dua bit jenis, jumlah, posisi, lalu isi yang perlu dikirim.
    def cost(n,m,unit):
        return 2+2*m.bit_length()-1+rank_bits(n,m)+m*unit
    if all_refs and bits<6*w:
        best=(cost(blocks,bad,bits),REF)
    else:
        best=(cost(blocks,bad,6*w),BLOCK)
    if chars<=MAX_FIX and chars*6<best[0]:
        best=min(best,(cost(blocks*w,chars,6),CHAR))
    if flips<=MAX_FIX:
        best=min(best,(cost(blocks*w*6,flips,0),FLIP))
    return best


def put_fixes(out,kind,tokens,rows,i,length,p,desc,d,w,bits,indices,stats,base,params=None):
    """Tulis hanya informasi yang diperlukan untuk memperbaiki prediksi."""
    where=[]
    values=[]
    wrong=[]
    first_diff=None
    for j,pos in enumerate(positions(p,desc,length)):
        actual=tokens[i+j]
        predicted=prediction(d,pos,w,params,j*w)
        if actual==predicted:
            continue
        check(0<j<length-1)
        if not wrong:
            first_diff=(predicted,actual)
        wrong.append(j)
        if kind==REF:
            where.append(j-1)
            values.append(rows[i+j][0])
        elif kind==BLOCK:
            where.append(j-1)
            values.extend(indices[c] for c in actual)
        else:
            for k,(a,b) in enumerate(zip(predicted,actual)):
                if a==b:
                    continue
                offset=(j-1)*w+k
                if kind==CHAR:
                    where.append(offset)
                    values.append(indices[b])
                else:
                    xor=SIX[a]^SIX[b]
                    where.extend(offset*6+h for h in range(6) if xor&(1<<h))
    out.put(kind,2)
    put_locations(out,(length-2)*(w,1,1,6*w)[kind],where)
    for value in values:
        out.put(value,bits if kind==REF else 6)
    stats['patched']+=1
    stats['covered']+=length
    stats['wrong']+=len(wrong)
    stats[FIX_NAMES[kind]]+=1
    largest=stats.get('patch_example')
    if largest is None or largest[0]<length:
        stats['patch_example']=(length,base+i*w,p,desc,len(wrong),wrong[:8],kind)
        stats['first_diff']=first_diff


def apply_fixes(rd,out,begin,length,d,w,bits,symbols):
    check(3<=length<=MAX_RUN)
    kind=rd.get(2)
    where=get_locations(rd,(length-2)*(w,1,1,6*w)[kind])
    first=begin+w
    for pos in where:
        if kind==CHAR:
            out[first+pos]=symbols[rd.get(6)]
        elif kind==FLIP:
            off,bit=divmod(pos,6)
            out[first+off]=ABC[SIX[out[first+off]]^(1<<bit)]
        else:
            start=first+pos*w
            if kind==REF:
                addr=rd.get(bits)
                check(addr<=len(d)-w,'Alamat koreksi di luar kamus.')
                out[start:start+w]=d[addr:addr+w]
            else:
                for j in range(w):
                    out[start+j]=symbols[rd.get(6)]


def seeds(i,tokens,rows,paths,d,w):
    """Dapatkan dugaan dari bagian yang cocok, termasuk celah di awal."""
    candidates=set()
    for length,p,desc,_ in paths[i] or ():
        if length>=3:
            candidates.add((p,desc))
    a,b,c=rows[i],rows[i+1],rows[i+2]
    # Untuk langkah nol dan salin berurutan, uji prediksi langsung di kamus.
    # Alamat yang sudah diprediksi tidak harus masuk sampel pencarian.
    if tokens[i] in tokens[i+1:i+4]:
        candidates.add((a[0],0))
    for p in a:
        if (d[p+w:p+2*w]==tokens[i+1] or d[p+2*w:p+3*w]==tokens[i+2]
            or (i+3<len(rows) and d[p+3*w:p+4*w]==tokens[i+3])):
            candidates.add((p,w))
    # Dua blok awal dapat diikuti satu kesalahan. Sebaliknya, jika blok
    # kedua salah, coba simpulkan langkah dari blok pertama dan ketiga.
    if i+3<len(rows) and rows[i+3]:
        fourth=set(rows[i+3])
        for p in a:
            for q in b:
                step=q-p
                if step not in (0,w) and q+2*step in fourth:
                    candidates.add((p,step))
            for r in c:
                gap=r-p
                if gap%2==0 and gap//2 not in (0,w) and r+gap//2 in fourth:
                    candidates.add((p,gap//2))
    # Urutan tetap saat biayanya sama.
    return sorted(candidates,key=lambda item:(item[0],isinstance(item[1],tuple),item[1]))


def scan_seed(i,p,desc,tokens,rows,d,w,bits,tolerance,best,params=None):
    """Uji semua prediksi dalam batas pencarian dan simpan ujung yang murah."""
    limit=min(MAX_RUN,len(tokens)-i)
    low=max(3 if params is None else 2,min_length(desc))
    if isinstance(desc,int):
        model_cost=2+(0,0,6,bits+1)[step_type(desc,w)]
    else:
        model_cost=3+sum(k for _,k in model_fields(desc,w,bits))
    bad=chars=flips=0
    all_refs=True
    last=0
    complete=0

    def offer(length):
        if length<low or bad*100>tolerance*length:
            return
        if bad:
            price,kind=correction_price(length,w,bits,bad,chars,flips,all_refs)
        elif params is not None:
            price,kind=0,None
        else:
            return
        if isinstance(params,int):
            # Biaya nomor variasi, penanda dan satu bit untuk koreksi.
            prefix=(8 if w<=31 else 3+bits)+view_bits(params)+1
        else:
            prefix=(TRANSFORM_COST if params is not None else 6)+model_cost
        extra=prefix+(4 if length<=9 else 12)+price
        # Jika sudah lebih mahal daripada satu kelompok literal, abaikan.
        if params is not None and bits+extra>=6*w*length+len(tokens).bit_length():
            return
        if length not in best or extra<best[length][2]:
            best[length]=(p,desc,extra,kind,params)

    for j,pos in enumerate(positions(p,desc,limit)):
        if pos<0 or pos>len(d)-w:
            break
        target=tokens[i+j]
        predicted=prediction(d,pos,w,params,j*w)
        if target==predicted:
            last=j+1
            complete=last
            if last==9:
                offer(last)
            continue
        if last:
            offer(last)
            last=0
        bad+=1
        # Beri ruang untuk melewati beberapa kesalahan di awal.
        if bad>MAX_FIX or 100*bad>tolerance*min(limit,j+5):
            break
        all_refs=all_refs and bool(rows[i+j])
        for a,b in zip(predicted,target):
            if a!=b:
                chars+=1
                flips+=ONES[SIX[a]^SIX[b]]
    if last:
        offer(last)
    return complete


def patch_options(tokens,rows,paths,d,w,bits,tolerance):
    """Daftar calon tambahan. Semua pilihan tepat v3 tetap tersedia."""
    found={}
    covered={}
    n=len(tokens)
    for i in range(n-2):
        if not rows[i]:
            continue
        limit=min(MAX_RUN,n-i)
        if any(k==limit and price<=(12 if k<=9 else 20)
               for k,_,_,price in paths[i] or ()):
            continue
        best={}
        for p,desc in seeds(i,tokens,rows,paths,d,w):
            if isinstance(desc,int):
                line=(p-i*desc,desc)
                if i<covered.get(line,0):
                    continue
            length=scan_seed(i,p,desc,tokens,rows,d,w,bits,tolerance,best)
            # Batasi pemindaian ulang deret panjang yang saling tumpang tindih.
            if length>=32 and isinstance(desc,int):
                covered[line]=i+length//2
        if best:
            found[i]=[(length,)+values for length,values in sorted(best.items())]
    return found


# Semua angka di sini adalah indeks alfabet Base64 standar, mulai dari nol.
# T[i] = (a * D[P(i)] + b*i + c) mod 64, dengan i lokal per deret.
TO_NUM=bytes.maketrans(ABC,bytes(range(64)))
TO_LETTER=bytes.maketrans(bytes(range(64)),ABC)
MASK=int.from_bytes(b'?'*6,'little')
# Enam selisih kedua dari delapan karakter. Komponen pertama dengan
# faktor dua terkecil menjadi acuan. Angka nol diprioritaskan terakhir.
POW2=tuple((x & -x) if x else 64 for x in range(64))
UNIT=tuple(x//POW2[x] for x in range(64))
INVERSE=tuple(next((j for j in range(1,64,2) if (j*u)%64==1),1) for u in UNIT)
SCALES=tuple(bytes((i*m)%64 for i in range(256)) for m in INVERSE)


def second_diffs(numbers):
    # Penambahan 128 mencegah pinjaman antarbyte. Hasil sebelum mask 2..254.
    out=bytearray()
    for start in range(0,len(numbers)-2,65536):
        part=numbers[start:start+65538]
        n=len(part)-2
        x=int.from_bytes(part[:-2],'little')+int.from_bytes(part[2:],'little')
        x+=int.from_bytes(b'\x80'*n,'little')-2*int.from_bytes(part[1:-1],'little')
        out.extend((x&int.from_bytes(b'?'*n,'little')).to_bytes(n,'little'))
    return bytes(out)


def signature(six):
    anchor=min(six,key=POW2.__getitem__)
    return int.from_bytes(six.translate(SCALES[anchor]),'little')


def layers(key):
    # Pengali ganjil tidak mengubah bentuk normal. Pengali genap dapat
    # menambah satu sampai lima faktor dua, masing-masing diuji terpisah.
    level=0
    while key:
        yield level,key
        key=(key<<1)&MASK
        level+=1


def index_plain(diff,needed,k):
    """Jalur Python standar. Selalu pertahankan k alamat pertama."""
    active=set(needed)
    found={}
    for p in range(len(diff)-5):
        key=signature(diff[p:p+6])
        for _,val in layers(key):
            if val in active:
                dest=found.setdefault(val,[])
                dest.append(p)
                if len(dest)==k:
                    active.remove(val)
        if not active:
            break
    return found


def index_vector(diff,needed,k,np):
    """NumPy opsional. Saringan cepat, setiap kunci tetap diperiksa utuh."""
    # Tabel penanda kecil hanya menyaring kegagalan. Tabrakan indeks
    # diperiksa menggunakan kunci lengkap sebelum alamat diterima.
    shift=64-min(23,max(15,len(needed).bit_length()+4))
    multiplier=0x9e3779b97f4a7c15
    mask=(1<<64)-1
    def slot(value):
        return ((value*multiplier)&mask)>>shift
    table=np.zeros(1<<(64-shift),dtype=np.int32)
    for key in needed:
        table[slot(key)]+=1
    rank=np.asarray(POW2,dtype=np.uint8)
    inv=np.asarray(INVERSE,dtype=np.uint8)
    found={}
    active=len(needed)
    raw=np.frombuffer(diff,dtype=np.uint8)
    for start in range(0,len(diff)-5,131072):
        if not active:
            break
        n=min(131072,len(diff)-5-start)
        parts=[raw[start+j:start+j+n] for j in range(6)]
        pivot=parts[0]
        for x in parts[1:]:
            pivot=np.where(rank[x]<rank[pivot],x,pivot)
        scales=inv[pivot]
        code=np.zeros(n,dtype=np.uint64)
        for j,x in enumerate(parts):
            code|=((x*scales)&63).astype(np.uint64)<<(8*j)
        matches=[]
        for level in range(6):
            hashes=(code*np.uint64(multiplier))>>shift
            indices=np.flatnonzero((code!=0)&(table[hashes]>0))
            if len(indices):
                matches.extend(zip(indices.tolist(),code[indices].tolist()))
            code=(code<<1)&MASK
            if not code.any():
                break
        # Kelompokkan hasil menurut posisi agar identik dengan jalur biasa.
        matches.sort()
        for off,key in matches:
            if key not in needed:
                continue
            bucket=found.setdefault(key,[])
            if len(bucket)<k:
                bucket.append(start+off)
                if len(bucket)==k:
                    table[slot(key)]-=1
                    active-=1
    return found


def transform_index(target,d,stride,k):
    """Bangun indeks untuk jendela 8 karakter yang dibutuhkan target."""
    nums=target.translate(TO_NUM)
    dd=second_diffs(nums)
    needed={signature(dd[i:i+6]) for i in range(0,len(dd)-5,stride)}
    needed.discard(0)
    source=d.translate(TO_NUM)
    if not needed or len(source)<8:
        return source,{}
    diffs=second_diffs(source)
    try:
        import numpy as np
    except ImportError:
        np=None
    if np is not None and len(diffs)>=65536:
        return source,index_vector(diffs,needed,k,np)
    return source,index_plain(diffs,needed,k)


def fit8(x,y):
    """Semua pengali sah untuk satu pasangan delapan karakter numerik."""
    # Dengan selisih kedua, suku b*i+c hilang. Bila ada beberapa
    # pengali yang cocok, pertahankan semua untuk pemeriksaan lanjutan.
    u=second_diffs(x)
    j=min(range(6),key=lambda t:POW2[u[t]])
    g=POW2[u[j]]
    v=(y[j+2]-2*y[j+1]+y[j])%64
    if g==64 or v%g:
        return
    period=64//g
    first=((v//g)*INVERSE[u[j]])%period
    for a in range(first,64,period):
        c=(y[0]-a*x[0])%64
        b=(y[1]-a*x[1]-c)%64
        if (a,b,c)==(1,0,0):
            continue
        if all((a*x[t]+b*t+c)%64==y[t] for t in range(2,8)):
            yield a,b,c


def transformed(block,params,offset):
    if params is None:
        return block
    a,b,c=params
    base=b*offset+c
    return bytes(ABC[(a*SIX[x]+b*j+base)&63] for j,x in enumerate(block))


# Penanda delapan bit 10 000000. Langkah nol biasa ditulis sebagai 00.
AFFINE=6
TRANSFORM_COST=8+1+3*6


def transformed_hits(tokens,d,source,index,w):
    """Temukan blok awal beserta kelompok parameter yang sama sepanjang file."""
    target=b''.join(tokens).translate(TO_NUM)
    diff=second_diffs(target)
    hits={}
    memo={}
    for pos in range(0,len(target)-max(w,8)+1,w):
        pattern=target[pos:pos+max(8,w)]
        local=memo.get(pattern)
        if local is None:
            local={}
            key=signature(diff[pos:pos+6])
            if key==0 and len(d)>=w:
                # a=0 adalah deret angka mandiri. Tandai secara terpisah.
                params=0,(pattern[1]-pattern[0])%64,pattern[0]
                if transformed(d[:w],params,0)==tokens[pos//w]:
                    local[params]=[0]
            else:
                for addr in index.get(key,()):
                    if addr+w>len(d):
                        continue
                    for params in fit8(source[addr:addr+8],pattern[:8]):
                        if w>8 and transformed(d[addr:addr+w],params,0)!=tokens[pos//w]:
                            continue
                        local.setdefault(params,[]).append(addr)
            if len(memo)<32768:
                memo[pattern]=local
        if local:
            hits[pos//w]=local
    return hits


def model_starts(hits,i,w,params,addresses,n):
    """Coba posisi berurutan atau berjarak dan rumus v3 jika cukup bukti."""
    a,b,c=params
    if a==0:
        yield 0,0
        return
    for p in addresses:
        yield p,w
    # Untuk lebar kecil, jendela awal melintasi batas blok. Gunakan hanya
    # salinan berurutan sehingga delapan karakter awal benar-benar cocok.
    if w<8:
        return
    def aligned(j):
        return hits.get(i+j,{}).get((a,b,(c+j*w*b)%64),())
    second=aligned(1)
    third=aligned(2)
    if not second and not third:
        return
    starts=set()
    for p in addresses:
        for q in second:
            if q-p!=w:
                starts.add((p,q-p))
        if not second:
            for r in third:
                if (r-p)%2==0:
                    starts.add((p,(r-p)//2))
    if second and third:
        matched=[addresses,second,third]
        for j in range(3,min(MAX_COLS+2,n-i)):
            more=aligned(j)
            if not more:
                break
            matched.append(more)
        # Hindari membangun ulang ribuan dugaan ekuivalen untuk blok sama.
        if not (addresses==second==third):
            for pos,model in guesses(matched,0):
                starts.add((pos,model))
                if len(starts)>=512:
                    break
    yield from sorted(starts,key=lambda x:(x[0],isinstance(x[1],tuple),x[1]))


def extend_options(tokens,rows,paths,d,w,bits,tolerance,previous,search):
    """Tambahkan pilihan transformasi tanpa membuang pilihan v4 yang murah."""
    source,index=search
    hits=transformed_hits(tokens,d,source,index,w)
    result=previous.copy()
    covered={}
    n=len(tokens)
    for i,group in hits.items():
        if i+1>=n:
            continue
        limit=min(MAX_RUN,n-i)
        if any(k==limit and price<=(12 if k<=9 else 20)
               for k,_,_,price in paths[i] or ()):
            continue
        best={length:(p,desc,extra,kind,params)
              for length,p,desc,extra,kind,params in previous.get(i,())}
        for params,addresses in group.items():
            a,b,c=params
            for p,desc in model_starts(hits,i,w,params,addresses,n):
                if isinstance(desc,int):
                    line=p-i*desc,desc,a,b,(c-i*w*b)%64
                    if i<covered.get(line,0):
                        continue
                length=scan_seed(i,p,desc,tokens,rows,d,w,bits,tolerance,best,params)
                if length>=32 and isinstance(desc,int):
                    covered[line]=i+length//2
        if best:
            result[i]=[(length,)+entry for length,entry in sorted(best.items())]
    return result


# 16 urutan × 6 rotasi × 64 pergeseran, termasuk identitas bernomor 0.
VIRTUAL=7
N_VIEWS=16*6*64
LAYOUTS=('normal','geser aliran 2 bit','geser aliran 4 bit','diagonal 8×8',
         'selang-seling dua bagian','permutasi 16','campuran dua bagian','diagonal 16×16')


def rotate6(x,r):
    return ((x<<r)|(x>>(6-r)))&63


ROT=tuple(bytes(rotate6(x&63,r) for x in range(256)) for r in range(6))


def view_name(code):
    layout,rem=divmod(code,384)
    r,s=divmod(rem,64)
    name=LAYOUTS[layout%8]+(' terbalik' if layout>=8 else '')
    return f'#{code} ({name}, rotasi {r} bit, geser alfabet {s})'


def view_bits(code):
    return 5 if code%384==0 else 14


def put_view(out,code):
    check(0<code<N_VIEWS)
    layout,rem=divmod(code,384)
    out.put(layout,4)
    out.put(int(bool(rem)),1)
    if rem:
        out.put(rem,9)


def get_view(rd):
    layout=rd.get(4)
    rem=0
    if rd.get(1):
        rem=rd.get(9)
        check(0<rem<384,'Parameter variasi tidak sah.')
    check(layout or rem,'Variasi identitas tidak perlu disimpan.')
    return layout*384+rem


def order_for(layout):
    if layout==5:
        return tuple((5*i+3)%16 for i in range(16))
    side=8 if layout==3 else 16
    # Satu diagonal per kolom awal. Baris berganti di setiap karakter.
    return tuple(r*side+(col+r)%side for col in range(side) for r in range(side))


PERM={layout:order_for(layout) for layout in (3,5,7)}


def layout_number(d,layout,j):
    """Baca satu karakter tanpa membangun salinan kamus pada penerima."""
    n=len(d)
    if layout==0:
        return SIX[d[j]]
    if layout in (1,2):
        r=2*layout
        return ((SIX[d[j]]<<r)|(SIX[d[(j+1)%n]]>>(6-r)))&63
    if layout==4:
        return SIX[d[j//2+(j%2)*((n+1)//2)]]
    if layout==6:
        return (SIX[d[j]]+3*SIX[d[(j+n//2)%n]])&63
    order=PERM[layout]
    start=j-j%len(order)
    idx=start+order[j-start] if start+len(order)<=n else j
    return SIX[d[idx]]


def virtual_slice(d,code,p,w):
    check(0<=p<=len(d)-w,'Alamat virtual di luar kamus.')
    layout,rem=divmod(code,384)
    rot,shift=divmod(rem,64)
    if layout>=8:
        seq=range(len(d)-1-p,len(d)-1-p-w,-1)
        layout-=8
    else:
        seq=range(p,p+w)
    table=ROT[rot]
    return bytes(ABC[table[(layout_number(d,layout,j)+shift)&63]] for j in seq)


def prediction(d,pos,w,params,offset):
    if isinstance(params,int):
        return virtual_slice(d,params,pos,w)
    return transformed(d[pos:pos+w],params,offset)


def layout_stream(source,layout,np):
    """Satu susunan dasar sementara, berisi angka 0..63."""
    if layout==0:
        return source
    if layout==4:
        half=(len(source)+1)//2
        out=bytearray(len(source))
        out[0::2]=source[:half]
        out[1::2]=source[half:]
        return bytes(out)
    if layout in PERM:
        order=PERM[layout]
        step=len(order)
        stop=len(source)-len(source)%step
        out=bytearray(source)
        for new,old in enumerate(order):
            out[new:stop:step]=source[old:stop:step]
        return bytes(out)
    r=layout*2
    jump=len(source)//2 if layout==6 else 1
    if np is not None:
        x=np.frombuffer(source,dtype=np.uint8)
        y=np.roll(x,-jump)
        if layout==6:
            return ((x+3*y)&63).tobytes()
        return (((x<<r)|(y>>(6-r)))&63).tobytes()
    y=source[jump:]+source[:jump]
    if layout==6:
        return bytes((a+3*b)&63 for a,b in zip(source,y))
    return bytes(((a<<r)|(b>>(6-r)))&63 for a,b in zip(source,y))


def first_diff(nums):
    # Nilai byte 65..191 sebelum mask. Pinjaman tidak melintasi byte.
    out=bytearray()
    for start in range(0,len(nums)-1,65536):
        chunk=nums[start:start+65537]
        n=len(chunk)-1
        v=int.from_bytes(chunk[1:],'little')+int.from_bytes(b'\x80'*n,'little')
        v-=int.from_bytes(chunk[:-1],'little')
        out.extend((v&int.from_bytes(b'?'*n,'little')).to_bytes(n,'little'))
    return bytes(out)


def orientations(nums):
    # Balik rotasi target. Selisih berurutan menghapus geser alfabet.
    for rot in range(6):
        t=nums.translate(ROT[-rot])
        for reverse,r in ((0,t),(8,t[::-1])):
            yield reverse,rot,r,first_diff(r)


def short_key(diff):
    return diff[0]+(diff[1]<<6)+(diff[2]<<12)


def view_queries(target,stride):
    needed=set()
    for rev,_,_,diff in orientations(target.translate(TO_NUM)):
        # Untuk orientasi terbalik, posisi dihitung dari akhir target.
        first=(len(target)-8)%stride if rev else 0
        needed.update(int.from_bytes(diff[i:i+7],'little')
                      for i in range(first,len(diff)-6,stride))
    return needed


def short_queries(tokens):
    wanted={}
    for token in tokens:
        for rev,r,nums,diff in orientations(token.translate(TO_NUM)):
            wanted.setdefault(short_key(diff),[]).append((token,rev,r,nums[0]))
    return wanted


def save_short(dest,wanted,layout,stream,first):
    for key,queries in wanted.items():
        j=int(first[key])
        if j>=len(stream):
            continue
        for token,rev,r,anchor in queries:
            code=(layout+rev)*384+64*r+((anchor-stream[j])&63)
            if not code:
                continue
            # Simpan alamat kiri sebelum pembalikan. Bobot perkiraan
            # memilih alamat dekat awal dan nomor variasi pendek.
            score=3*(j+1).bit_length()+2*view_bits(code)
            option=(score,j,code)
            if token not in dest or option<dest[token]:
                dest[token]=option


def plain_view_scan(stream,needed,k,want_short):
    diff=first_diff(stream)
    first=None
    if want_short:
        first=array('Q',[len(stream)])*(1<<18)
        for j in range(len(diff)-2):
            key=diff[j]+(diff[j+1]<<6)+(diff[j+2]<<12)
            if first[key]==len(stream):
                first[key]=j
    found={}
    for j in range(len(diff)-6):
        key=int.from_bytes(diff[j:j+7],'little')
        if key in needed:
            row=found.setdefault(key,[])
            if len(row)<k:
                row.append(j)
    return found,first


def view_filter(needed,np):
    # Penanda ini hanya menyaring. Kunci lengkap diperiksa sebelum dipakai.
    shift=64-min(26,max(18,len(needed).bit_length()+5))
    keys=np.fromiter(needed,dtype=np.uint64,count=len(needed))
    slots=(keys*np.uint64(0x9e3779b97f4a7c15))>>shift
    counts=np.zeros(1<<(64-shift),dtype=np.int32)
    np.add.at(counts,slots,1)
    return counts,shift


def vector_view_scan(stream,needed,k,want_short,np,filters):
    x=np.frombuffer(stream,dtype=np.uint8)
    diff=(x[1:]-x[:-1])&63
    first=None
    if want_short:
        first=np.full(1<<18,len(stream),dtype=np.int64)
        for start in range(0,len(diff)-2,524288):
            n=min(524288,len(diff)-start-2)
            key=diff[start:start+n].astype(np.uint32)
            for j in (1,2):
                key|=diff[start+j:start+j+n].astype(np.uint32)<<(6*j)
            np.minimum.at(first,key,np.arange(start,start+n,dtype=np.int64))
    found={}
    counts,shift=filters
    muted=[]
    mult=0x9e3779b97f4a7c15
    # Ada satu byte ekstra karena pembacaan uint64 memakai delapan byte.
    raw=diff.tobytes()+b'\0'
    for start in range(0,len(diff)-6,262144):
        n=min(262144,len(diff)-6-start)
        words=np.ndarray((n,),dtype='<u8',buffer=raw,offset=start,strides=(1,))
        codes=words&0xffffffffffffff
        slots=(codes*np.uint64(mult))>>shift
        ids=np.flatnonzero(counts[slots]>0)
        for j,key in zip(ids.tolist(),codes[ids].tolist()):
            if key not in needed:
                continue
            row=found.setdefault(key,[])
            if len(row)<k:
                row.append(start+j)
                if len(row)==k:
                    bucket=((key*mult)&((1<<64)-1))>>shift
                    counts[bucket]-=1
                    muted.append(bucket)
    for bucket in muted:
        counts[bucket]+=1
    return found,first


def virtual_index(target,d,stride,k,with_short=True):
    """Delapan lintasan untuk 6.144 kombinasi arah, tata letak, rotasi, dan geser."""
    if len(d)<4 or len(target)<4:
        return {},{}
    source=d.translate(TO_NUM)
    needed=view_queries(target,stride)
    short={}
    if with_short:
        counts=Counter(target[j:j+4] for j in range(0,len(target)-3,4))
        short=short_queries(t for t,n in counts.items() if n>=2)
    if not needed and not short:
        return {},{}
    np=None
    if len(source)>=65536:
        try:
            import numpy as np
        except ImportError:
            pass
    filters=view_filter(needed,np) if np is not None else None
    long_hits={}
    small={}
    for layout in range(8):
        stream=layout_stream(source,layout,np)
        if np is None:
            found,first=plain_view_scan(stream,needed,k,bool(short))
        else:
            found,first=vector_view_scan(stream,needed,k,bool(short),np,filters)
        if short:
            save_short(small,short,layout,stream,first)
        for key,offsets in found.items():
            long_hits.setdefault(key,[]).extend((layout,p,stream[p]) for p in offsets)
        del stream,found,first
    return long_hits,small


def virtual_matches(page,w,d,hits):
    """Cari variasi yang menyamai 8 karakter awal di setiap batas blok."""
    found={}
    if not hits:
        return found
    for rev,r,nums,diff in orientations(page.translate(TO_NUM)):
        first=(len(page)-8)%w if rev else 0
        for j in range(first,len(diff)-6,w):
            key=int.from_bytes(diff[j:j+7],'little')
            rows=hits.get(key)
            if rows:
                start=len(page)-8-j if rev else j
                found.setdefault(start//w,[]).append((rev,r,nums[j],rows))
    return found


def virtual_options(tokens,paths,rows,options,d,w,bits,tolerance,previous,catalog):
    """Uji deret virtual dan kumpulkan blok berulang untuk tabel alamat."""
    long_hits,short=catalog
    if w==4:
        extra={t:option for t,option in short.items() if t not in options}
    else:
        extra={}
    result=previous.copy()
    n=len(tokens)
    freq=Counter(tokens)
    covered={}
    matches=virtual_matches(b''.join(tokens),w,d,long_hits)
    for i in sorted(matches):
        queries=matches[i]
        token=tokens[i]
        for_table=w>=8 and freq[token]>=2 and token not in options
        limit=min(MAX_RUN,n-i)
        skip=limit<2 or any(k==limit and price<=(12 if k<=9 else 20)
                            for k,_,_,price in paths[i] or ())
        if skip and not for_table:
            continue
        best={length:(p,desc,extra_bits,kind,params)
              for length,p,desc,extra_bits,kind,params in previous.get(i,())}
        for rev,r,anchor,addresses in queries:
            for layout,left,base_value in addresses:
                p=len(d)-8-left if rev else left
                code=(layout+rev)*384+64*r+((anchor-base_value)&63)
                if not code or p+w>len(d):
                    continue
                if w>8 and virtual_slice(d,code,p,w)!=token:
                    continue
                if for_table:
                    address=len(d)-p-w if rev else p
                    candidate=(3*(address+1).bit_length()+2*view_bits(code),address,code)
                    if token not in extra or candidate<extra[token]:
                        extra[token]=candidate
                if skip:
                    continue
                line=(code,p-i*w)
                if i<covered.get(line,0):
                    continue
                length=scan_seed(i,p,w,tokens,rows,d,w,bits,tolerance,best,code)
                if length>=32:
                    covered[line]=i+length//2
        if best:
            result[i]=[(length,)+entry for length,entry in sorted(best.items())]
    return result,extra


def virtual_tables(freq,choices,w,bits,extra):
    """Coba tabel campuran. Satu rujukan virtual dapat dipakai berkali-kali."""
    if not extra:
        return
    ranked=[(t,n) for t,n in freq.most_common() if n>=2 and (t in choices or t in extra)]
    for q in range(1,MAX_TABLE+1):
        # Perkiraan hanya untuk memilih kandidat. Biaya yang ditagih oleh
        # solve dan penulis selalu memakai jumlah bit tabel yang sebenarnya.
        benefit=min(6*w,bits+2)-q-1
        if benefit<=0:
            break
        normal=[]
        virtual=[]
        for t,n in ranked:
            if t in extra:
                _,p,code=extra[t]
                if n*(6*w-q-1)>=view_bits(code)+5:
                    virtual.append((p,code,t))
            elif n*benefit>=min(bits,14):
                normal.append(t)
            if len(normal)+len(virtual)>=1<<q:
                break
        if virtual:
            normal.sort(key=lambda t:choices[t][0])
            addresses,price=choose_table(normal,choices,bits)
            virtual.sort()
            entries=[(p,code) for p,code,t in virtual]
            tokens=normal+[t for p,code,t in virtual]
            yield q,tokens,addresses,4+2*q+price+extra_table_cost(entries),entries
        if len(normal)+len(virtual)<1<<q:
            break


def table_options(freq,options,w,bits,extra):
    for trial in tables(freq,options,w,bits):
        yield (*trial,())
    yield from virtual_tables(freq,options,w,bits,extra)


def put_virtual_series(out,p,code,length,w,bits,patched):
    # Kode cadangan yang tak dipakai v5. Langkah w selalu punya kode 01.
    if w<=31:
        out.put(2,2)
        out.put(zigzag(w),6)
    else:
        # Alamat berikut sama dengan alamat awal biasanya memakai langkah 0.
        out.put(6,3)
        out.put(p,bits)
    put_view(out,code)
    out.put(int(patched),1)
    out.put(int(length>9),1)
    out.put(length-2,11 if length>9 else 3)


def get_virtual_series(rd):
    code=get_view(rd)
    patched=rd.get(1)
    large=rd.get(1)
    length=2+rd.get(11 if large else 3)
    check(not large or length>9)
    check(not patched or length>=3)
    return (VIRTUAL,code,patched),length


def tables(freq,choices,w,bits):
    """Usulkan tabel dari blok yang cukup sering muncul untuk membayar alamat."""
    yield 0,[],[],0
    ranked=[(token,num) for token,num in freq.most_common()
            if num>=2 and token in choices]
    used=0
    for q in range(1,MAX_TABLE+1):
        benefit=min(6*w,bits+2)-q-1
        if benefit<=0:
            break
        tokens=[]
        for t,n in ranked:
            if n*benefit < min(bits,14):
                break
            tokens.append(t)
            if len(tokens)==1<<q:
                break
        if len(tokens)<=used:
            break
        used=len(tokens)
        tokens.sort(key=lambda t:choices[t][0])
        offsets,price=choose_table(tokens,choices,bits)
        yield q,tokens,offsets,q+price
        if used<1<<q:
            break


def solve(tokens,rows,paths,w,bits,q,lookup,patches=None):
    """Biaya bit minimum untuk tiap sisa halaman dengan satu tabel tetap."""
    n=len(tokens)
    modebits=2+int(q>0)
    countbits=n.bit_length()
    span=6*w
    cost=array('Q',[0])*(n+1)
    actions=bytearray(n)
    lengths=array('I',[1])*n
    # Minimum C[j] + span*j untuk rentang indeks biasa sepanjang j-i.
    literal_best=span*n
    literal_end=n
    first_rise=n
    for i in range(n-1,-1,-1):
        tail=cost[i+1]
        price=modebits+span+tail
        op,arg=LITERAL,1
        if q and tokens[i] in lookup:
            price,op=1+q+tail,SHORT
            if modebits+span+tail<price:
                price,op=modebits+span+tail,LITERAL
        if rows[i] and modebits+bits+tail<price:
            price,op=modebits+bits+tail,DIRECT
        group=modebits+countbits+literal_best-i*span
        if group<price:
            price,op,arg=group,PLAIN,literal_end-i
        if paths[i]:
            for index,(length,p,delta,extra) in enumerate(paths[i]):
                # Deret non-linear bisa membuat bagian yang lebih pendek
                # lebih mahal. Cari titik potong bila biaya sisa sempat naik.
                end=i+length
                if first_rise<end:
                    low=max(10 if length>9 else 2,min_length(delta))
                    end=min(range(i+low,end+1),key=cost.__getitem__)
                total=modebits+bits+extra+cost[end]
                if total<price:
                    price,op,arg=total,SERIES,(index<<12)|(end-i)
        if patches and i in patches:
            for index,(length,p,desc,extra,kind,params) in enumerate(patches[i]):
                total=modebits+bits+extra+cost[i+length]
                if total<price:
                    price,op,arg=total,PATCH,index
        if price<tail:
            first_rise=i
        cost[i]=price
        actions[i]=op
        lengths[i]=arg
        if price+i*span<literal_best:
            literal_best=price+i*span
            literal_end=i
    return cost[0],actions,lengths


def put_page(out,tokens,options,rows,paths,w,bits,indices,detail,base,extended,d,patches,extra):
    n=len(tokens)
    freq=Counter(tokens)
    best=plain=None
    for q,table,addresses,overhead,entries in table_options(freq,options,w,bits,extra):
        lookup={token:j for j,token in enumerate(table)}
        price,ops,args=solve(tokens,rows,paths,w,bits,q,lookup,patches)
        total=4+overhead+price
        if not entries and (plain is None or total<plain):
            plain=total
        if best is None or total<best[0]:
            best=(total,ops,args,q,table,addresses,lookup,entries)
    total,ops,args,q,table,addresses,lookup,entries=best
    detail['without_virtual_table']+=plain
    detail['literal_table_bits']+=total+len(entries)*6*w-extra_table_cost(entries)
    start_bit=8*len(out.buf)+out.n
    put_table(out,q,addresses,bits,entries)
    if entries:
        detail['virtual_entries']+=len(entries)
        detail['virtual_table_bits']+=extra_table_cost(entries)+4+q
        detail['virtual_id_bits']+=sum(view_bits(code) for p,code in entries)
        if not detail.get('table_example'):
            left,code=entries[0]
            pos=len(d)-left-w if code>=8*384 else left
            detail['table_example']=(table[len(addresses)],pos,code)
    detail['table']+=len(table)
    detail['alt_table']+=sum(options[t][0]!=p for t,p in zip(table,addresses))
    detail['matches']+=sum(bool(r) for r in rows)
    detail['multiple']+=sum(len(r)>1 for r in rows)
    i=0
    while i<n:
        op=ops[i]
        if op==SHORT:
            out.put(0,1)
            out.put(lookup[tokens[i]],q)
            detail['short']+=1
            if lookup[tokens[i]]>=len(addresses):
                detail['virtual_short']+=1
            i+=1
            continue
        if q:
            out.put(1,1)
        out.put(SERIES if op==PATCH else op,2)
        length=1
        if op in (LITERAL,PLAIN):
            if op==PLAIN:
                length=args[i]
                out.put(length,n.bit_length())
            for j in range(i,i+length):
                for x in tokens[j]:
                    out.put(indices[x],6)
            detail['symbols']+=length
        elif op==DIRECT:
            out.put(rows[i][0],bits)
            detail['direct']+=1
        elif op==PATCH:
            length,p,desc,_,kind,params=patches[i][args[i]]
            out.put(p,bits)
            if isinstance(params,int):
                put_virtual_series(out,p,params,length,w,bits,kind is not None)
                detail['virtual_runs']+=1
                detail['virtual_blocks']+=length
                detail['virtual_id_bits']+=view_bits(params)
                ex=detail.get('virtual_example')
                if ex is None or ex[0]<length:
                    detail['virtual_example']=(length,base+i*w,p,params,kind)
            elif params is None:
                out.put(63,6)
            else:
                out.put(128,8)
                out.put(int(kind is not None),1)
                for coeff in params:
                    out.put(coeff,6)
                detail['transforms']+=1
                detail['affine_blocks']+=length
                detail['independent']+=int(params[0]==0)
                ex=detail.get('affine_example')
                if ex is None or ex[0]<length:
                    detail['affine_example']=(length,base+i*w,p,desc,params,kind)
            if not isinstance(params,int):
                put_series(out,p,desc,length,w,bits,True)
            if kind is not None:
                put_fixes(out,kind,tokens,rows,i,length,p,desc,d,w,bits,indices,detail,base,params)
            detail['runs']+=1
            detail['run_blocks']+=length
            key='virtual' if isinstance(params,int) else ('linear' if isinstance(desc,int) else NAMES[desc[0]])
            detail[key]+=1
        else:
            index,length=divmod(args[i],4096)
            _,p,desc,_=paths[i][index]
            out.put(p,bits)
            put_series(out,p,desc,length,w,bits,extended)
            detail['runs']+=1
            detail['run_blocks']+=length
            nonlinear=isinstance(desc,tuple)
            key=NAMES[desc[0]] if nonlinear else 'linear'
            detail[key]+=1
            if nonlinear:
                detail['new_runs']+=1
                detail['new_blocks']+=length
            changed=sum(rows[i+j][0]!=pos
                        for j,pos in enumerate(positions(p,desc,length)))
            detail['alt_run']+=changed
            if changed or nonlinear:
                example_key='model' if nonlinear else 'example'
                ex=detail.get(example_key)
                if ex is None or ex[3]<length:
                    detail[example_key]=(base+i*w,p,desc,length,
                         [rows[i+j][0] for j in range(min(length,6))],
                         tokens[i:i+min(length,6)])
        i+=length
    check(total==8*len(out.buf)+out.n-start_bit,'Biaya bit dan hasil enkode tidak sama.')


def read_page(rd,n,w,bits,d,symbols,out,extended,allow_patch,allow_affine,allow_virtual):
    q,table=get_table(rd,bits,d,w,allow_virtual)
    if hasattr(rd,"mapping"):
        rd.mapping(table)
    remaining=n
    while remaining:
        if q and rd.get(1)==0:
            rank=rd.rank(q) if hasattr(rd,"rank") else rd.get(q)
            check(rank<len(table))
            out.extend(table[rank])
            remaining-=1
            continue
        op=rd.get(2)
        if op in (LITERAL,PLAIN):
            length=1 if op==LITERAL else rd.get(n.bit_length())
            check(0<length<=remaining)
            for _ in range(w*length):
                out.append(symbols[rd.literal() if hasattr(rd,'literal') else rd.get(6)])
        else:
            p=rd.get(bits)
            desc,length=get_series(rd,p,w,bits,extended,allow_patch,allow_affine,allow_virtual) if op==SERIES else (0,1)
            check(length<=remaining)
            params=None
            patched=isinstance(desc,tuple) and desc[0]==PATCH
            if patched:
                desc=desc[1]
            elif isinstance(desc,tuple) and desc[0]==AFFINE:
                _,desc,params,patched=desc
            elif isinstance(desc,tuple) and desc[0]==VIRTUAL:
                _,params,patched=desc
                desc=w
            begin=len(out)
            for j,pos in enumerate(positions(p,desc,length)):
                check(0<=pos<=len(d)-w,'Rujukan deret di luar kamus.')
                out.extend(prediction(d,pos,w,params,j*w))
            if patched:
                apply_fixes(rd,out,begin,length,d,w,bits,symbols)
        remaining-=length


def pack_many(raw,book,w=4,k=16,compare=False,linear=False,tolerance=35,
              search=None,legacy=False,catalog=None,v5=False):
    check(1<=w<=64,'Lebar harus 1 sampai 64 karakter.')
    check(1<=k<=128,'Kandidat harus 1 sampai 128.')
    check(book,'Kamus tidak boleh kosong.')
    t=standardize(raw)
    d=standardize(book)
    bits=max(1,(len(d)-1).bit_length())
    symbols,_=alphabet(d)
    codes={x:i for i,x in enumerate(symbols)}
    check(0<=tolerance<=95,'Toleransi harus 0 sampai 95 persen.')
    modes=[5,6] if compare else [2 if linear else 4 if legacy else 5 if v5 else 6]
    writers={m:Writer() for m in modes}
    stats={m:Counter() for m in modes}
    end=len(t)-len(t)%w
    for start in range(0,end,PAGE*w):
        page=t[start:min(end,start+PAGE*w)]
        tokens=[page[i:i+w] for i in range(0,len(page),w)]
        options=occurrences([page],d,w,k)
        rows=[options.get(t,()) for t in tokens]
        paths=arithmetic_paths(rows,w,bits)
        if not linear:
            add_models(rows,paths,w,bits)
        patches=patch_options(tokens,rows,paths,d,w,bits,tolerance) if not linear and tolerance else {}
        if max(modes)>=5:
            prepared=search if search is not None else transform_index(page,d,w,k)
            patches=extend_options(tokens,rows,paths,d,w,bits,tolerance,patches,prepared)
            del prepared
        for m in modes:
            extra={}
            if m==6:
                cat=catalog if catalog is not None else virtual_index(page,d,w,k,w==4)
                patches,extra=virtual_options(tokens,paths,rows,options,d,w,bits,tolerance,patches,cat)
                del cat
            put_page(writers[m],tokens,options,rows,paths,w,bits,codes,stats[m],start,m>=3,d,patches,extra)
        del options,tokens,paths,rows,patches,extra
    result=[]
    digest=hashlib.sha256(book).digest()[:16]
    for m in modes:
        magic=b'P64D' if stats[m]['patched'] else (b'P64C' if m>=3 else b'P64B')
        if stats[m]['transforms']:
            magic=b'P64E'
        if stats[m]['virtual_runs'] or stats[m]['virtual_entries']:
            magic=b'P64F'
        stats[m]['literal_bytes']=HEADER.size+(stats[m]['literal_table_bits']+6*(len(t)-end)+7)//8
        stats[m]['run_only_bytes']=HEADER.size+(stats[m]['without_virtual_table']+6*(len(t)-end)+7)//8
        head=HEADER.pack(magic,w,len(raw),digest,zlib.crc32(raw))
        for x in t[end:]:
            writers[m].put(codes[x],6)
        stats[m]['total']=end//w
        stats[m]['addr_bits']=bits
        result.append((m,head+writers[m].finish(),stats[m]))
    return result


def unpack6(blob,book,limit=64*MIB,channel=None):
    if blob[:4]==b'P64A':
        return unpack_a(blob,book,limit)
    check(len(blob)>=HEADER.size)
    magic,w,n,ref,crc=HEADER.unpack_from(blob)
    check(magic in (b'P64B',b'P64C',b'P64D',b'P64E',b'P64F') and 1<=w<=64,'Format resep tidak sesuai.')
    check(n<=limit,'Hasil melampaui batas ukuran.')
    check(book and hashlib.sha256(book).digest()[:16]==ref,'Kamus berbeda atau kosong.')
    d=standardize(book)
    bits=max(1,(len(d)-1).bit_length())
    symbols,_=alphabet(d)
    rd=channel if channel is not None else Reader(memoryview(blob)[HEADER.size:])
    count,tail=divmod((n*8+5)//6,w)
    output=bytearray()
    for start in range(0,count,PAGE):
        read_page(rd,min(PAGE,count-start),w,bits,d,symbols,output,
                  magic!=b'P64B',magic in (b'P64D',b'P64E',b'P64F'),
                  magic in (b'P64E',b'P64F'),magic==b'P64F')
    for _ in range(tail):
        output.append(symbols[rd.literal() if hasattr(rd,'literal') else rd.get(6)])
    if channel is not None:
        channel.finish()
    else:
        check(rd.i==len(rd.data) and rd.n<8 and rd.value==0)
    result=b64decode(output+b'='*(-len(output)%4),validate=True)
    check(len(result)==n and zlib.crc32(result)==crc and standardize(result)==output,
          'Pemulihan gagal melewati pemeriksaan isi.')
    return result



# Format G. Satu node adalah satu byte jenis dan muatannya. Jenis terluar
# menempati kolom lebar di header lama sehingga beban tetap 33 byte.
import bz2
import lzma
import re
import datetime
import math

RAW, ADDRESS, BASE64_IDS, V6_RECORD, V6_FIELDS, NUMERIC, JPEG_SCAN, WORDS = range(8)
L_ZLIB=32
L_BZIP=33
L_LZMA=34
L_PPM=35
L_PAIR=36
L_NAMES={RAW:'byte asli',ADDRESS:'alamat byte',BASE64_IDS:'alamat Base64',
         V6_RECORD:'paket v6',V6_FIELDS:'kanal alamat v6',NUMERIC:'angka per kolom',
         JPEG_SCAN:'simbol JPEG',WORDS:'alamat teks',
         L_ZLIB:'DEFLATE',L_BZIP:'BZip2',L_LZMA:'LZMA',L_PPM:'PPM',
         L_PAIR:'pasangan berulang'}


def vint(n):
    check(n>=0)
    b=bytearray()
    while n>=128:
        b.append(128|(n&127))
        n>>=7
    b.append(n)
    return bytes(b)


class Cursor:
    def __init__(self,data):
        self.data=data
        self.i=0

    def take(self,n):
        check(0<=n<=len(self.data)-self.i)
        self.i+=n
        return self.data[self.i-n:self.i]

    def byte(self):
        check(self.i<len(self.data))
        self.i+=1
        return self.data[self.i-1]

    def number(self):
        v=0
        for j in range(0,63,7):
            x=self.byte()
            v|=(x&127)<<j
            if x<128:
                check(j==0 or x>0)
                return v
        raise ValueError('Bilangan terlalu besar.')

    def part(self):
        return self.take(self.number())

    def remainder(self):
        return self.take(len(self.data)-self.i)

    def done(self):
        check(self.i==len(self.data))


def prefixed(b):
    return vint(len(b))+b


class Arithmetic:
    """Pengode aritmetika dengan 32 bit keadaan dan normalisasi saat rentang menyempit."""
    def __init__(self,packed=None):
        self.lo=0
        self.hi=0xffffffff
        self.under=0
        self.decode=packed is not None
        if self.decode:
            self.rd=Reader(packed)
            self.x=self.rd.get(32)
        else:
            self.wr=Writer()

    def code(self,total):
        return ((self.x-self.lo+1)*total-1)//(self.hi-self.lo+1)

    def send(self,bit):
        self.wr.put(bit,1)
        while self.under:
            self.wr.put(1-bit,1)
            self.under-=1

    def update(self,cum,weight,total):
        lo,hi=self.lo,self.hi
        width=hi-lo+1
        hi=lo+width*(cum+weight)//total-1
        lo+=width*cum//total
        check(lo<=hi)
        while True:
            if hi<0x80000000:
                offset=0
            elif lo>=0x80000000:
                offset=0x80000000
            elif lo>=0x40000000 and hi<0xc0000000:
                offset=0x40000000
            else:
                break
            if self.decode:
                self.x=((self.x-offset)<<1)|self.rd.get(1)
            elif offset==0x40000000:
                self.under+=1
            else:
                self.send(int(offset!=0))
            lo=(lo-offset)<<1
            hi=((hi-offset)<<1)|1
        self.lo,self.hi=lo,hi

    def finish(self):
        if self.decode:
            check(self.rd.i==len(self.rd.data) and self.rd.value==0)
            return
        self.under+=1
        self.send(int(self.lo>=0x40000000))
        self.wr.put(0,30)
        return self.wr.finish()


def ppm(data,order,tune=0,expected=None,prime=b''):
    """Prediksi alamat dari konteks terpanjang yang pernah terlihat.
    Lolos ke konteks lebih pendek bila simbol baru. Kedua sisi memperbarui
    hitungan dari riwayat yang sama. Tak ada tabel frekuensi yang dikirim.
    """
    check(1<=order<=16 and 0<=tune<=6)
    decode=expected is not None
    n=expected if decode else len(data)
    ac=Arithmetic(data if decode else None)
    history=bytearray()
    tables={}
    root={}
    escape={}

    def predict(k,normal,esc,distinct,mx,ex,miss):
        # Frekuensi lolos berdasarkan riwayat konteks sejenis.
        bucket=(min(k,4) if tune==3 else (k==order,k==0),
                min(distinct,5),min(7,mx.bit_length()), bool(ex))
        if tune==5:
            bucket+=(min(6,normal.bit_length()),)
        if tune==6:
            bucket=(min(distinct,9),min(9,mx.bit_length()),bool(ex),k==0)
        passed,failed=escape.get(bucket,(0,0))
        # Gabungkan dengan prediksi awal dari frekuensi konteks.
        add=5 if tune==3 else 2
        a=normal+esc
        yes=a*passed+add*normal
        no=a*failed+add*esc
        if yes+no>1000000:
            yes=max(1,yes//1024)
            no=max(1,no//1024)
        if decode:
            miss=ac.code(yes+no)>=yes
        if miss:
            ac.update(yes,no,yes+no)
            failed+=1
        else:
            ac.update(0,yes,yes+no)
            passed+=1
        if passed+failed>512:
            passed=(passed+1)//2
            failed=(failed+1)//2
        escape[bucket]=passed,failed
        return miss
    # Pembaruan parsial membatasi ukuran model dan mengurangi bobot
    # kejadian yang sudah diprediksi dengan baik oleh konteks panjang.
    for i in range(-len(prime),n):
        learn=i<0
        value=prime[i] if learn else (None if decode else data[i])
        if len(tables)>180000:
            tables.clear()
        excluded=set()
        keys=[]
        for k in range(min(len(history),order),-1,-1):
            key=bytes(history[-k:]) if k else b''
            counts=tables.get(key) if k else root
            keys.append(key)
            if not counts:
                continue
            if learn:
                if value in counts:
                    break
                continue
            if len(counts)==1:
                sym,freq=next(iter(counts.items()))
                if sym in excluded:
                    continue
                if tune>=3:
                    if predict(k,2*freq-1,1,1,freq,excluded,sym!=value):
                        excluded.add(sym)
                        continue
                    value=sym
                    break
                weight=(2*freq-1 if tune==0 else (3*freq if tune==1 else freq))
                total=weight+1
                if (ac.code(total)<weight if decode else sym==value):
                    value=sym
                    ac.update(0,weight,total)
                    break
                ac.update(weight,1,total)
                excluded.add(sym)
                continue
            active=[(sym,num) for sym,num in counts.items() if sym not in excluded]
            if not active:
                continue
            weights=[num*2-1 for sym,num in active]
            esc=len(active)
            if tune==1:
                esc=max(1,sum(num==1 for sym,num in active))
            elif tune==2:
                esc=max(1,len(active)//2)
            normal=sum(weights)
            if tune>=3:
                mx=max(num for sym,num in active)
                if predict(k,normal,esc,len(active),mx,excluded,value not in counts):
                    excluded.update(counts)
                    continue
                esc=0
            total=normal+esc
            code=ac.code(total) if decode else -1
            if (code>=normal if decode else value not in counts):
                ac.update(normal,esc,total)
                excluded.update(counts)
                continue
            lo=0
            for (sym,_),amount in zip(active,weights):
                if (code<lo+amount if decode else sym==value):
                    value=sym
                    ac.update(lo,amount,total)
                    break
                lo+=amount
            break
        else:
            if not learn:
                total=256-len(excluded)
                check(total>0)
                if decode:
                    code=ac.code(total)
                    value=code
                    for sym in sorted(excluded):
                        if sym>value:
                            break
                        value+=1
                else:
                    code=value-sum(s<value for s in excluded)
                ac.update(code,1,total)
        for key in keys:
            sub=tables.setdefault(key,{}) if key else root
            sub[value]=sub.get(value,0)+1
            if sub[value]>=8192:
                for s,f in sub.items():
                    sub[s]=(f+1)//2
        history.append(value)
        if len(history)>2*order:
            del history[:-order]
        if decode and not learn:
            if i==0:
                result=bytearray()
            result.append(value)
    blob=ac.finish()
    return (bytes(result) if n else b'') if decode else blob





def end_bits(reader):
    check(reader.i==len(reader.data) and reader.n<8 and reader.value==0)


def ids(text,alphabet_bytes):
    return text.translate(bytes.maketrans(alphabet_bytes,bytes(range(len(alphabet_bytes)))))


def byte_alphabet(d):
    """Urutkan menurut alamat jendela 8 bit (6+2) pertama dalam kamus Base64."""
    windows={}
    # Batas pencarian tetap agar kedua mesin membangun tabel yang sama.
    block=d[:65537].translate(TO_NUM)
    for i in range(len(block)-1):
        windows[(block[i]<<2)|(block[i+1]>>4)]=None
        if len(windows)==256:
            break
    return bytes(windows)+bytes(i for i in range(256) if i not in windows)


class FieldTape:
    """Baca urutan instruksi P64F sambil memisahkan alamat dari parameternya.

    Kanal 1..8 menyimpan satu nilai per byte untuk tiap lebar bit.
    Kanal 9 dan 10 memuat byte rendah dan tinggi untuk indeks blok.
    Nilai lain tetap dikemas sesuai jumlah bit asli. Urutan baca instruksi
    memandu penggabungan, sehingga tidak diperlukan daftar posisi tambahan.
    """
    def __init__(self,source=None,packed=None,symbols=ABC):
        self.symbols=symbols
        self.last=0
        self.inverse=[]
        self.forward=[]
        self.decode=packed is not None
        if self.decode:
            cur=Cursor(packed)
            self.style=cur.byte()
            check(0<=self.style<6)
            if self.style>=4:
                length=cur.number()
                packed_symbols=cur.take(((length+3)//4)*3)
                chars=b64encode(packed_symbols)
                check(chars[length:]==b'A'*(len(chars)-length))
                self.literals=Cursor(ids(chars[:length],self.symbols))
            self.parts=[None]+[Cursor(cur.part()) for _ in range(10)]
            self.tail=Reader(cur.remainder())
        else:
            self.source=Reader(source)
            self.parts=[bytearray() for _ in range(11)]
            self.tail=Writer()
            self.literals=bytearray()
            self.other6=bytearray()
            self.ranks=array('H')
            self.sorted_ranks=array('H')

    def mapping(self,table):
        self.forward=sorted(range(len(table)),key=lambda i: table[i].translate(TO_NUM))
        self.inverse=[0]*len(table)
        for i,j in enumerate(self.forward):
            self.inverse[j]=i

    def rank(self,q):
        if self.decode:
            rank=self.parts[9].byte()+(self.parts[10].byte()<<8)
            if self.style&2:
                rank=(self.last+signed(rank))&4095
            self.last=rank
            check(rank<len(self.forward))
            return self.forward[rank] if self.style&1 else rank
        rank=self.source.get(q)
        check(rank<len(self.inverse))
        self.ranks.append(rank)
        self.sorted_ranks.append(self.inverse[rank])
        return rank

    def literal(self):
        if self.decode:
            return self.literals.byte() if self.style>=4 else self.get(6)
        value=self.source.get(6)
        self.parts[6].append(value)
        self.literals.append(value)
        return value

    def get(self,k):
        if k==0:
            return 0
        if self.decode:
            if k>8:
                return self.tail.get(k)
            v=self.parts[k].byte()
            check(v<(1<<k))
            return v
        value=self.source.get(k)
        if k==6:
            self.other6.append(value)
        if k<=8:
            self.parts[k].append(value)
        else:
            self.tail.put(value,k)
        return value

    def finish(self):
        if self.decode:
            for cur in self.parts[1:]:
                cur.done()
            end_bits(self.tail)
            if self.style>=4:
                self.literals.done()
        else:
            end_bits(self.source)


    def split(self,style):
        ranks=self.sorted_ranks if style&1 else self.ranks
        if style&2:
            delta=array('H')
            prev=0
            for r in ranks:
                delta.append(zigzag(((r-prev+2048)&4095)-2048))
                prev=r
            ranks=delta
        self.parts[9]=bytes(v&255 for v in ranks)
        self.parts[10]=bytes(v>>8 for v in ranks)
        parts=self.parts[:]
        extra=b''
        if style>=4:
            # Kemas ulang empat karakter literal menjadi tiga byte termasuk kelompok terakhir.
            alphabet_map=bytes.maketrans(bytes(range(64)),self.symbols)
            chars=bytes(self.literals).translate(alphabet_map)
            extra=vint(len(chars))+b64decode(chars+b'A'*(-len(chars)%4))
            parts[6]=self.other6
        return bytes([style])+extra+b''.join(prefixed(bytes(x)) for x in parts[1:])+self.tail.finish()


def field_nodes(packet,book,raw):
    check(packet[:3]==b'P64' and packet[3:4] in (b'B',b'C',b'D',b'E',b'F'),'Perlu format P64B sampai P64F.')
    tape=FieldTape(source=memoryview(packet)[HEADER.size:],symbols=alphabet(standardize(book))[0])
    check(unpack6(packet,book,len(raw),tape)==raw,'Resep v6 mengacu pada masukan lain.')
    yield bytes([V6_RECORD,packet[3],packet[4]])+packet[HEADER.size:]
    styles=list(range(4 if tape.ranks else 1))
    if len(tape.literals)>24:
        styles.extend([4,5] if tape.ranks else [4])
    for style in styles:
        yield bytes([V6_FIELDS,packet[3],packet[4]])+tape.split(style)

def text_shape(data,style):
    if style&1:
        data=re.sub(rb'[A-Z]{2,}',lambda m:b'\1'+m[0].lower()+b'\2',data)
        data=re.sub(rb'[A-Z]',lambda m:b'\3'+m[0].lower(),data)
    if style&2:
        data=re.sub(rb'\n( {0,27})',lambda m:b' '+bytes([4+len(m[1])]),data)
    if style&4:
        data=re.sub(rb'\b[a-zA-Z]{3,}\b',lambda m:m[0][::-1],data)
    return data


def restore_text(data,style,n):
    check(0<style<=7)
    if style&4:
        data=re.sub(rb'\b[a-zA-Z]{3,}\b',lambda m:m[0][::-1],data)
    if style&2:
        extra=sum(m[1][0]-5 for m in re.finditer(rb' ([\x04-\x1f])',data))
        check(len(data)+extra<=3*n)
        data=re.sub(rb' ([\x04-\x1f])',lambda m:b'\n'+b' '*(m[1][0]-4),data)
    if style&1:
        data=re.sub(rb"\x01([a-z]+)\x02",lambda m:m[1].upper(),data)
        data=re.sub(rb'\x03([a-z])',lambda m:m[1].upper(),data)
    return data


def address_stream(target,table):
    # Jendela target melangkah 8 bit. Empat simbol Base64 menjadi tiga
    # jendela. b64decode melakukan penyambungan bit ini dalam pustaka standar.
    return ids(b64decode(target+b'='*(-len(target)%4),validate=True),table)



def ascii_sample(book):
    """Ambil potongan teks yang tersedia di kedua komputer, dalam urutan tetap."""
    runs={}
    total=0
    for m in re.finditer(rb'[\t\n\r -~]{32,}',book):
        line=m[0][:65536]
        if line.count(b' ')>=4 and line not in runs:
            runs[line]=None
            total+=len(line)+1
            if total>=65536:
                break
    return b'\n'.join(runs)[:65536]


def training(sample,alphabet_bytes,mode):
    if not mode:
        return b''
    style,amount=divmod(mode,8)
    check(1<=amount<=7 and 0<=style<=7)
    part=sample[:(1024<<(amount-1))]
    if style:
        part=text_shape(part,style)
    return ids(part,alphabet_bytes)


def raw_zip(data):
    obj=zlib.compressobj(9,zlib.DEFLATED,-15)
    return obj.compress(data)+obj.flush()


def inflate(data,n):
    obj=zlib.decompressobj(-15)
    out=obj.decompress(data,n+1)
    check(obj.eof and not obj.unused_data and len(out)==n)
    return out


def filters(i):
    lc,lp,pb=[(3,0,2),(3,0,0),(0,0,0),(4,0,0),(1,0,1),(2,2,0),(2,0,0)][i]
    return [dict(id=lzma.FILTER_LZMA1,dict_size=2*MIB,lc=lc,lp=lp,pb=pb,nice_len=192)]


def pair_grammar(data):
    """Ganti pasangan yang sering muncul dengan simbol yang belum dipakai."""
    unused=sorted(set(range(256))-set(data),reverse=True)
    if not unused or len(data)<32:
        return None
    rules=bytearray()
    best=data
    chosen=0
    for _ in range(min(144,len(unused))):
        pairs=Counter(zip(data,data[1:]))
        if not pairs:
            break
        pair,count=max(pairs.items(),key=lambda x:x[1])
        if count<=4:
            break
        token=unused.pop()
        code=bytes(pair)
        reduced=data.replace(code,bytes([token]))
        if len(reduced)+3>=len(data):
            break
        rules.extend((token,*pair))
        data=reduced
        if len(data)+len(rules)+1<len(best)+chosen:
            best=data
            chosen=len(rules)
    if chosen:
        return bytes([chosen//3])+rules[:chosen]+best
    return None


def undo_pairs(cur,n):
    rules=[cur.take(3) for _ in range(cur.byte())]
    data=cur.remainder()
    for x in reversed(rules):
        data=data.replace(x[:1],x[1:])
        check(len(data)<=n)
    check(len(data)==n)
    return data


def codec_layers(data,many=False):
    """Satu langkah dengan biaya lengkap, termasuk panjang node sebelumnya."""
    meta=vint(len(data))
    yield 'DEFLATE',bytes([L_ZLIB])+meta+raw_zip(data)
    if len(data)>50:
        yield 'BZip2',bytes([L_BZIP])+meta+bz2.compress(data,9)
    for i in (range(7) if many else (1,2)):
        blob=lzma.compress(data,format=lzma.FORMAT_RAW,filters=filters(i))
        yield 'LZMA/'+str(i),bytes([L_LZMA])+meta+bytes([i])+blob


def peel(node,book,max_inner):
    """Buka satu lapisan dan tolak data sisa maupun panjang tidak sah."""
    cur=Cursor(node)
    kind=cur.byte()
    n=cur.number()
    check(0<n<=max_inner,'Panjang perantara melampaui batas.')
    if kind==L_ZLIB:
        data=inflate(cur.remainder(),n)
    elif kind==L_BZIP:
        dec=bz2.BZ2Decompressor()
        data=dec.decompress(cur.remainder(),max_length=n+1)
        check(dec.eof and not dec.unused_data)
    elif kind==L_LZMA:
        param=cur.byte()
        check(param<7)
        dec=lzma.LZMADecompressor(format=lzma.FORMAT_RAW,filters=filters(param))
        data=dec.decompress(cur.remainder(),max_length=n+1)
        check(dec.eof and not dec.unused_data)
    elif kind==L_PAIR:
        data=undo_pairs(cur,n)
    elif kind==L_PPM:
        order,tune,mode=cur.take(3)
        prime=b''
        if mode:
            prime=training(ascii_sample(book),byte_alphabet(standardize(book)),mode)
        data=ppm(cur.remainder(),order,tune,n,prime)
    else:
        raise ValueError('Lapisan tidak dikenal.')
    check(len(data)==n)
    return data


def small_blob(raw):
    """Untuk subbagian terpisah, misalnya struktur CSV dan header JPEG."""
    return min([bytes([RAW])+raw]+[b for _,b in codec_layers(raw,True)],key=len)


def small_open(blob,limit):
    check(blob)
    if blob[0]==RAW:
        check(len(blob)<=limit+1)
        return blob[1:]
    check(blob[0] in (L_ZLIB,L_LZMA,L_BZIP))
    return peel(blob,b'',limit)



# Kolom angka. Hanya teks yang bisa direproduksi karakter demi karakter
# yang boleh diganti. Spasi, pemisah, format lain, dll. tetap di kerangka.
F32=struct.Struct('>f')
W32=struct.Struct('>I')
NUMBER_SCALES=(0,1,10,100,1000,10000,100000,1000000,10000000,100000000,
        8,16,32,64,128,256)
SPANS=(8,16,24,32,48,64,96,128)
DATE_TOKEN=re.compile(rb'\d{4}-\d\d-\d\d')
NUM_TOKEN=re.compile(rb'-?\d+\.\d+(?:e[+-]\d+)?')


def f32(x):
    return F32.unpack(F32.pack(x))[0]


def numword(x,scale):
    return round(x*scale) if scale else W32.unpack(F32.pack(x))[0]


def numval(x,scale):
    if scale:
        check(abs(x)<=2**70)
        return f32(x/scale)
    check(0<=x<2**32)
    return F32.unpack(W32.pack(x))[0]


def rice_size(x,k):
    q=x>>k
    return k+q+1 if q<15 else k+14+2*(q-14).bit_length()


def rice_write(b,x,k):
    q=x>>k
    if q<15:
        b.put(1,q+1)
    else:
        b.put(0,15)
        b.put(q-14,2*(q-14).bit_length()-1)
    b.put(x&((1<<k)-1),k)


def rice_read(b,k):
    q=0
    while q<15 and b.get(1)==0:
        q+=1
    if q==15:
        h=0
        while not b.get(1):
            h+=1
            check(h<=72)
        q=14+(1<<h)+b.get(h)
    return (q<<k)+b.get(k)


def pack_column(wr,values):
    """Program dinamis. Pilih segmen, skala desimal atau pola bit, dan k."""
    n=len(values)
    costs=[10**15]*n+[0]
    path=[None]*n
    candidates=[]
    for mode,scale in enumerate(NUMBER_SCALES):
        words=[numword(v,scale) for v in values]
        valid=[n]*(n+1)
        for i in range(n-1,-1,-1):
            v=values[i]
            usable=not scale or (v!=0 or math.copysign(1,v)>0) and numval(words[i],scale)==v
            valid[i]=valid[i+1] if usable else i
        zs=[zigzag(a-b) for a,b in zip(words,[0]+words)]
        if any(valid[i]>=min(n,i+8) for i in range(0,n,8)):
            candidates.append((mode,zs,valid))
    for i in range((n-1)//8*8,-1,-8):
        for mode,zs,valid in candidates:
            for b,span in enumerate(SPANS):
                j=min(n,i+span)
                if j>valid[i]:
                    break
                seq=zs[i:j]
                mid=(sum(seq)//len(seq)).bit_length()-1
                for k in range(max(0,min(31,mid)-3),min(32,mid+3)):
                    cost=costs[j]+12+sum(rice_size(x,k) for x in seq)
                    if cost<costs[i]:
                        costs[i]=cost
                        path[i]=(b,mode,k,j,seq)
                if j==n:
                    break
    i=0
    while i<n:
        b,mode,k,j,seq=path[i]
        wr.put(b,3)
        wr.put(mode,4)
        wr.put(k,5)
        for z in seq:
            rice_write(wr,z,k)
        i=j


def read_column(rd,n):
    done=0
    last=0.0
    while done<n:
        span=SPANS[rd.get(3)]
        scale=NUMBER_SCALES[rd.get(4)]
        k=rd.get(5)
        prev=numword(last,scale)
        for _ in range(min(span,n-done)):
            prev+=signed(rice_read(rd,k))
            last=numval(prev,scale)
            check(math.isfinite(last) and abs(last)<=1e12)
            done+=1
            yield repr(last).encode('ascii')


def number_node(raw):
    if len(raw)>4*MIB or b'\0' in raw or b'\1' in raw or raw.count(b',')<8:
        return
    # Setiap koma disimpan apa adanya, termasuk yang berada di dalam kutipan.
    if len(re.findall(rb'\d+\.\d{5,}',raw[:65536]))<8:
        return
    lines=[]
    columns={}
    dates=bytearray()
    previous=0
    for line in raw.split(b'\n'):
        parts=line.split(b',')
        for i,a in enumerate(parts):
            if i>255:
                break
            t=a[:-1] if a.endswith(b'\r') else a
            if len(t)>36:
                continue
            rest=a[len(t):]
            if DATE_TOKEN.fullmatch(t):
                try:
                    stamp=datetime.date.fromisoformat(t.decode('ascii')).toordinal()
                except ValueError:
                    continue
                dates.extend(vint(zigzag(stamp-previous)))
                previous=stamp
                parts[i]=b'\1'+rest
            elif NUM_TOKEN.fullmatch(t):
                v=float(t)
                if abs(v)<=1e12 and repr(f32(v)).encode('ascii')==t:
                    parts[i]=b'\0'+rest
                    columns.setdefault(i,[]).append(v)
        lines.append(b','.join(parts))
    total=sum(map(len,columns.values()))
    if not 8<=total<=60000:
        return
    frame=b'\n'.join(lines)
    writer=Writer()
    for key in sorted(columns):
        pack_column(writer,columns[key])
    shape=small_blob(prefixed(frame)+dates)
    return bytes([NUMERIC])+prefixed(shape)+writer.finish()


def read_numbers(body,n):
    cur=Cursor(body)
    schema=Cursor(small_open(cur.part(),n+16))
    frame=schema.part()
    check(len(frame)<=n and frame.count(b'\0')<=60000)
    counts=Counter()
    for line in frame.split(b'\n'):
        for j,t in enumerate(line.split(b',')):
            if t in (b'\0',b'\0\r'):
                check(j<=255)
                counts[j]+=1
    reader=Reader(cur.remainder())
    cols={j:iter(list(read_column(reader,counts[j]))) for j in sorted(counts)}
    end_bits(reader)
    previous=0
    output=bytearray()
    for b,line in enumerate(frame.split(b'\n')):
        if b:
            output.append(10)
        for j,t in enumerate(line.split(b',')):
            if j:
                output.append(44)
            if t in (b'\0',b'\0\r'):
                output.extend(next(cols[j])+t[1:])
            elif t in (b'\1',b'\1\r'):
                previous+=signed(schema.number())
                check(1<=previous<=datetime.date.max.toordinal())
                output.extend(datetime.date.fromordinal(previous).isoformat().encode('ascii')+t[1:])
            else:
                output.extend(t)
            check(len(output)<=n)
    schema.done()
    return bytes(output)



# Pengodean ulang simbol Huffman JPEG baseline tanpa mengubah koefisien.
# Pertahankan penanda, kode dan bit pengisi asli.
class Huffman:
    def __init__(self,cur):
        self.symbols={}
        self.codes={}
        code=0
        for width,count in enumerate(cur.take(16),1):
            for _ in range(count):
                symbol=cur.byte()
                check(code<1<<width and symbol not in self.codes)
                self.symbols[width,code]=symbol
                self.codes[symbol]=(code,width)
                code+=1
            code*=2

    def get(self,rd):
        code=0
        for width in range(1,17):
            code=(code<<1)+rd.get(1)
            sym=self.symbols.get((width,code))
            if sym is not None:
                return sym
        raise ValueError('Kode JPEG tidak terdaftar.')

    def put(self,wr,symbol):
        check(symbol in self.codes)
        wr.put(*self.codes[symbol])


def jpeg_info(data,limit):
    cur=Cursor(data)
    check(cur.take(2)==b'\xff\xd8')
    frames={}
    codes={}
    while cur.i<len(data):
        check(cur.byte()==255)
        kind=cur.byte()
        src=Cursor(cur.take(int.from_bytes(cur.take(2),'big')-2))
        if kind==192:
            check(not frames and src.byte()==8)
            height,width=struct.unpack('>HH',src.take(4))
            count=src.byte()
            check(width and height and count in (1,3))
            for _ in range(count):
                idnum,factor,qt=src.take(3)
                h,v=divmod(factor,16)
                check(1<=h<=4 and 1<=v<=4 and idnum not in frames)
                frames[idnum]=(h,v)
            src.done()
        elif kind==196:
            while src.i<len(src.data):
                idx=src.byte()
                codes[idx]=Huffman(src)
        elif kind==218:
            check(frames and src.byte()==len(frames))
            maxh=max(h for h,v in frames.values())
            maxv=max(v for h,v in frames.values())
            across=(width+8*maxh-1)//(8*maxh)
            down=(height+8*maxv-1)//(8*maxv)
            plan=[]
            seen=set()
            for ci in range(len(frames)):
                ident,pair=src.take(2)
                dc,ac=pair>>4,16+(pair&15)
                check(ident in frames and ident not in seen and dc in codes and ac in codes)
                seen.add(ident)
                h,v=frames[ident]
                check(len(frames)>1 or h*v==1)
                plan.append((h,v,codes[dc],codes[ac]))
            check(src.remainder()==b'\0?\0')
            blocks=across*down*sum(h*v for h,v in frames.values())
            check(0<blocks<=min(200000,4*limit))
            return cur.i,across,down,plan
        else:
            check(kind in (219,254) or 224<=kind<=239)
    raise ValueError('Header JPEG tidak lengkap.')


def jpeg_order(info):
    _,across,down,plan=info
    for y in range(down):
        for x in range(across):
            for c,(h,v,dc,ac) in enumerate(plan):
                for j in range(v):
                    for i in range(h):
                        yield c,x*h+i,y*v+j,dc,ac


def read_amplitude(rd,k):
    if not k:
        return 0
    value=rd.get(k)
    return value if value>>(k-1) else value-(1<<k)+1


def jpeg_blocks(scan,info):
    data=scan.replace(b'\xff\x00',b'\xff')
    check(data.replace(b'\xff',b'\xff\x00')==scan)
    rd=Reader(data)
    blocks=[]
    for _,_,_,dc,ac in jpeg_order(info):
        vals=array('h',[0])*64
        k=dc.get(rd)
        check(0<=k<=11)
        vals[0]=read_amplitude(rd,k)
        i=1
        pending=False
        while i<64:
            symbol=ac.get(rd)
            if not symbol:
                check(not pending)
                break
            if symbol==240:
                i+=16
                check(i<64)
                pending=True
                continue
            run,k=divmod(symbol,16)
            i+=run
            check(i<64 and 1<=k<=10)
            vals[i]=read_amplitude(rd,k)
            i+=1
            pending=False
        blocks.append(vals)
    check(rd.i==len(rd.data) and rd.n<8)
    return blocks,(1<<rd.n)|rd.value


def jpeg_write(wr,vals,dc,ac):
    z=0
    for j,val in enumerate(vals):
        if j and val==0:
            z+=1
            continue
        k=val.bit_length()
        if not j:
            dc.put(wr,k)
        else:
            while z>=16:
                ac.put(wr,240)
                z-=16
            ac.put(wr,z*16+k)
        z=0
        wr.put(val if val>=0 else (1<<k)-1+val,k)
    if z:
        ac.put(wr,0)


class BinaryModel:
    def __init__(self,packed=None):
        self.ac=Arithmetic(packed)
        self.stats={}

    def bit(self,key,value):
        a,b=self.stats.get(key,(1,1))
        total=a+b
        if self.ac.decode:
            value=self.ac.code(total)>=a
        if value:
            self.ac.update(a,b,total)
            b+=2
        else:
            self.ac.update(0,a,total)
            a+=2
        if total>2048:
            a,b=(a+1)//2,(b+1)//2
        self.stats[key]=a,b
        return int(value)

    def fixed(self,n,value):
        if not n:
            return 0
        if self.ac.decode:
            value=self.ac.code(1<<n)
        self.ac.update(value,1,1<<n)
        return value


def jpeg_model(info,mode,blocks=None,packed=None,pad=1):
    """Model magnitudo dan tanda dari blok kiri, atas dan komponen sebelumnya."""
    check(0<=mode<=3 and 1<=pad<=255)
    model=BinaryModel(packed)
    decode=blocks is None
    wr=Writer()
    top={}
    zero=[0]*64
    bit=model.bit
    for bi,(c,x,y,dc,ac) in enumerate(jpeg_order(info)):
        left=top.get((c,x-1),zero) if x else zero
        up=top.get((c,x),zero)
        chroma=top.get((1,x),zero) if c==2 else zero
        other=top.get((0,x),zero) if c else zero
        vals=[0]*64 if decode else blocks[bi]
        ctx=min(c,1)*16
        history=0
        if mode==3:
            neighbors=[a.bit_length()+b.bit_length() for a,b in zip(left,up)]
            wide=[sum(neighbors[max(1,i-3):i+4])//max(1,min(64,i+4)-max(1,i-3)) for i in range(64)]
        for i in range(64):
            v=vals[i]
            a=left[i].bit_length()
            b=up[i].bit_length()
            q=chroma[i].bit_length()
            ref=other[i].bit_length()
            if mode==1:
                band=0 if not i else 1+(i//8)
                expected=a+b+history//4+q+(ref//2 if c else 0)
                group=min(14,(expected+1)//2)
            elif mode==0:
                band=0 if not i else i.bit_length()
                expected=a+b+history//4+q
                group=min(10,expected//2)
            elif mode==2:
                band=(0 if not i else (1 if i<=2 else (2 if i<=5 else 3+i//16)))
                vote=a+b+history//2
                if c==2:
                    vote+=2*q
                group=min(18,(vote+1)//3)
            if mode==3:
                band=0 if not i else (1 if i<=2 else (2 if i<=5 else 3+i//16))
                prior=a+b+2*wide[i]+history
                if c==2:
                    prior+=6*q
                if i==0:
                    prior=a+b+q
                group=min(23,(prior+2)//5)
            code=((ctx+band)*32+group)*16
            k=0
            while k<(10 if i else 11) and bit(code+k,k<v.bit_length()):
                k+=1
            if k:
                sc=0 if not chroma[i] else (1 if chroma[i]<0 else 2)
                if i<3 and left[i]>0:
                    sc+=3
                sign=bit(50000+(ctx+band)*9+sc,v<0)
                mag=1<<(k-1)
                rest=k-1
                if rest>=1:
                    rest-=1
                    flag=bit(60000+(ctx+band)*128+min(7,group//2)*16+k,(abs(v)>>rest)&1)
                    mag|=flag<<rest
                mag|=model.fixed(rest,abs(v)&((1<<rest)-1))
                if decode:
                    vals[i]=-mag if sign else mag
            if i==1:
                history=k*8
            elif i:
                history=(history*5+4)//8+3*k
        top[c,x]=vals
        if decode:
            jpeg_write(wr,vals,dc,ac)
    body=model.ac.finish()
    if decode:
        n=pad.bit_length()-1
        wr.put(pad-(1<<n),n)
        check(wr.n==0)
        return wr.finish().replace(b'\xff',b'\xff\x00')
    return body


def jpeg_nodes(raw,modes=range(4)):
    if not (raw.startswith(b'\xff\xd8') and raw.endswith(b'\xff\xd9')):
        return
    try:
        info=jpeg_info(raw,len(raw))
        pos=info[0]
        header=small_blob(raw[:pos])
        scan=raw[pos:-2]
        blocks,pad=jpeg_blocks(scan,info)
        for mode in modes:
            coded=jpeg_model(info,mode,blocks=blocks)
            yield bytes([JPEG_SCAN,mode,pad])+prefixed(header)+coded
    except (ValueError,OverflowError,struct.error):
        return


def read_jpeg(body,n):
    cur=Cursor(body)
    mode,pad=cur.take(2)
    header=small_open(cur.part(),n)
    info=jpeg_info(header,n)
    check(info[0]==len(header))
    scan=jpeg_model(info,mode,packed=cur.remainder(),pad=pad)
    return header+scan+b'\xff\xd9'



SLICE,REPEAT,BOOK_REPEAT=8,9,10
L_NAMES.update({SLICE:'potongan kamus',REPEAT:'ulangi pola',BOOK_REPEAT:'ulangi potongan kamus'})
MAGIC=b'P64G'


def envelope(node,common):
    return MAGIC+node[:1]+common+node[1:]


def unpack(blob,book,limit=64*MIB):
    if blob[:4]!=MAGIC:
        return unpack6(blob,book,limit)
    check(len(blob)>=HEADER.size)
    _,kind,n,ref,crc=HEADER.unpack_from(blob)
    check(n<=limit,'Hasil melampaui batas ukuran.')
    check(book and hashlib.sha256(book).digest()[:16]==ref,'Kamus berbeda atau kosong.')
    node=bytes([kind])+blob[HEADER.size:]
    budget=8*n+65536
    depth=0
    while node[0]>=32:
        depth+=1
        check(depth<=32,'Resep terlalu dalam.')
        child=peel(node,book,budget)
        check(len(child)>len(node),'Ukuran lapisan tidak sah.')
        node=child
    kind,payload=node[0],node[1:]
    if kind==RAW:
        raw=payload
    elif kind==BASE64_IDS:
        ab=alphabet(standardize(book))[0]
        check(len(payload)==(8*n+5)//6 and max(payload,default=0)<64)
        t=payload.translate(bytes.maketrans(bytes(range(64)),ab))
        raw=b64decode(t+b'='*(-len(t)%4),validate=True)
        check(standardize(raw)==t)
    elif kind in (WORDS,ADDRESS):
        check(kind!=WORDS or len(payload)>=1)
        ab=byte_alphabet(standardize(book))
        if kind==WORDS:
            raw=restore_text(payload[1:].translate(ab),payload[0],n)
        else:
            raw=payload.translate(ab)
    elif kind in (V6_FIELDS,V6_RECORD):
        check(len(payload)>=2 and payload[0] in b'BCDEF')
        old=b'P64'+payload[:2]+blob[5:HEADER.size]
        if kind==V6_RECORD:
            raw=unpack6(old+payload[2:],book,limit)
        else:
            raw=unpack6(old,book,limit,FieldTape(packed=payload[2:],symbols=alphabet(standardize(book))[0]))
    elif kind==NUMERIC:
        raw=read_numbers(payload,n)
    elif kind==JPEG_SCAN:
        raw=read_jpeg(payload,n)
    elif kind in (SLICE,BOOK_REPEAT,REPEAT):
        if kind==REPEAT:
            part=payload
        else:
            cur=Cursor(payload)
            pos=cur.number()
            length=n if kind==SLICE else cur.number()
            cur.done()
            check(pos+length<=len(book))
            part=book[pos:pos+length]
        check(0<len(part)<=n)
        raw=(part*((n+len(part)-1)//len(part)))[:n]
    else:
        raise ValueError('Jenis resep tidak dikenal.')
    check(len(raw)==n and zlib.crc32(raw)==crc,'Ukuran atau CRC32 hasil tidak cocok.')
    return raw


def v6_candidates(raw,book,widths,k,tolerance):
    widths=list(dict.fromkeys(widths))
    check(widths and all(1<=w<=64 for w in widths),'Lebar harus 1 sampai 64 karakter.')
    check(1<=k<=128 and 0<=tolerance<=95,'Periksa --kandidat dan --toleransi.')
    step=min(widths)
    search=catalog=None
    if len(widths)>1 and all(w%step==0 for w in widths) and (8*len(raw)+5)//6<=PAGE*step:
        t=standardize(raw)
        d=standardize(book)
        catalog=virtual_index(t,d,step,k,4 in widths)
        search=transform_index(t,d,step,k)
        del t,d
    for w in widths:
        _,packet,_=pack_many(raw,book,w,k,tolerance=tolerance,search=search,catalog=catalog)[0]
        yield packet


def simple_nodes(raw,book,mapped):
    if not raw:
        return
    offset=book.find(raw)
    if offset>=0:
        yield bytes([SLICE])+vint(offset)
    if len(raw)>=2:
        p=raw.find(raw[:len(raw)//2],1)
        if 0<p<=len(raw)//2 and raw[p:]==raw[:-p]:
            idx=book.find(raw[:p])
            if idx>=0:
                yield bytes([BOOK_REPEAT])+vint(idx)+vint(p)
            if not mapped:
                yield bytes([REPEAT])+raw[:p]


class Search:
    """Cari beberapa cabang, uji efek setiap lapisan dan verifikasi pemenang."""
    def __init__(self,raw,book,fast,verbose):
        check(book,'Kamus tidak boleh kosong.')
        self.raw=raw
        self.book=book
        self.fast=fast
        self.verbose=verbose
        self.common=struct.pack('>Q16sI',len(raw),hashlib.sha256(book).digest()[:16],zlib.crc32(raw))
        self.d=standardize(book)
        self.ab=byte_alphabet(self.d)
        self.sample=None
        self.winner=None
        self.best={}
        self.stopped=0

    def record(self,group,packet,path):
        if group not in self.best or len(packet)<self.best[group][0]:
            self.best[group]=len(packet),path
        if (self.winner is None or len(packet)<len(self.winner[0]) or
                (len(packet)==len(self.winner[0]) and packet[:5]==MAGIC+bytes([RAW]))):
            self.winner=packet,group,path

    def ppm_options(self,data,kind,style):
        # Batasi waktu pemodelan Python pada data yang sulit diprediksi.
        if not (64<=len(data)<=160000 and kind in (ADDRESS,BASE64_IDS,V6_FIELDS,WORDS,RAW)):
            return
        block=data[:8192]
        if len(raw_zip(block))>len(block)*0.94:
            return
        orders=[5] if self.fast else ([3,5] if kind==V6_FIELDS and data[3]==4 else [3] if kind==V6_FIELDS else [4,5,6])
        if kind==RAW or kind==ADDRESS:
            orders=[5] if self.fast else [4,5,6,8]
        for order in orders:
            configs=[0]
            if kind in (ADDRESS,WORDS) and not self.fast:
                if self.sample is None:
                    self.sample=ascii_sample(self.book)
                if self.sample:
                    configs+=[3+8*style]
                    if order==5 and style in (0,7):
                        configs+=[2+8*style,4+8*style]
            for mode in configs:
                prime=training(self.sample,self.ab,mode) if mode else b''
                comp=ppm(data,order,5,prime=prime)
                label=f'PPM orde {order}'
                if mode:
                    label+=f', contoh kamus {size(min(1024<<((mode&7)-1),len(self.sample)))} B'
                yield label,bytes([L_PPM])+vint(len(data))+bytes([order,5,mode])+comp,mode

    def recurse(self,group,node,path,depth=0,allow_ppm=False,style=0):
        # Tabel dan parameter disertakan lagi pada lapisan berikutnya.
        # Pilih berdasarkan jumlah byte tersimpan, bukan jumlah kecocokan.
        self.record(group,envelope(node,self.common),path)
        if depth>=32:
            return
        best=node
        bestpath=path
        expanded=(not depth and not self.fast and len(node)<=160000)
        for label,trial in codec_layers(node,expanded):
            if len(trial)<len(best):
                best=trial
                bestpath=path+[label]
        if allow_ppm:
            for label,trial,mode in self.ppm_options(node,node[0],style):
                if node[0]==WORDS and not mode and len(trial)<len(node):
                    self.record('Alamat teks tanpa contoh',envelope(trial,self.common),path+[label])
                if len(trial)<len(best):
                    best=trial
                    bestpath=path+[label]
        if len(node)<=120000 and not self.fast and len(set(node))<256:
            pairs=pair_grammar(node)
            if pairs:
                step=bytes([L_PAIR])+vint(len(node))+pairs
                if len(step)<len(node):
                    # Lanjutkan pemampatan daftar aturan pada cabang tersendiri.
                    title='Tabel pasangan bertingkat' if not depth else group
                    self.recurse(title,step,path+['tabel pasangan'],depth+1)
                    if len(step)<len(best):
                        return
        if len(best)<len(node):
            self.recurse(group,best,bestpath,depth+1)
        else:
            self.stopped+=1

    def run(self,widths=(4,8,48),k=16,tolerance=35,previous=None,mapped=False,chain=False):
        raw,book=self.raw,self.book
        check(not (chain and self.fast),'--cepat tidak menjalankan pencarian v6.')
        check(not (previous is not None and self.fast),'Pilih --cepat atau --lanjut.')
        if not self.fast:
            if self.verbose:
                print('Memeriksa resep lama…' if previous is not None else
                      'Menguji tabel dan deret virtual v6…',flush=True)
            records=[previous] if previous is not None else v6_candidates(raw,book,widths,k,tolerance)
            for packet in records:
                w=packet[4] if len(packet)>4 else 0
                check(len(packet)>=HEADER.size and unpack6(packet,book,len(raw))==raw,
                      'Resep v6 mengacu pada masukan lain.')
                self.record('V6',packet,[f'v6 blok {w}'])
                for node in field_nodes(packet,book,raw):
                    if len(node)>8*len(raw)+65536:
                        continue
                    if node[0]==V6_RECORD:
                        self.recurse('V6 utuh',node,[f'v6 blok {w} utuh'])
                    else:
                        self.recurse('V6 kanal terpisah',node,[f'v6 blok {w}, kanal {node[3]}'],
                                     allow_ppm=node[3] in (0,1,4))
        if not chain:
            if self.verbose:
                print('Memetakan alamat dan menguji lapisan lanjutan…',flush=True)
            for node in simple_nodes(raw,book,mapped):
                self.recurse('Rumus ringkas',node,[L_NAMES[node[0]]])
            target=standardize(raw)
            six=bytes([BASE64_IDS])+ids(target,alphabet(self.d)[0])
            self.recurse('Alamat 6 bit',six,['indeks simbol Base64'],allow_ppm=True)
            eight=bytes([ADDRESS])+address_stream(target,self.ab)
            self.recurse('Alamat 8 bit',eight,['indeks jendela 6+2 bit'],allow_ppm=True)
            if len(raw)<=130000 and re.search(rb'[a-zA-Z]{3,}',raw) and not re.search(rb'[\x00-\x09\x0b-\x1f]',raw):
                for style in ([7] if self.fast else [1,3,5,7]):
                    shaped=text_shape(raw,style)
                    if shaped==raw:
                        continue
                    node=bytes([WORDS,style])+ids(shaped,self.ab)
                    self.recurse('Alamat teks',node,[f'teks {style}, indeks jendela 6+2 bit'],
                                 allow_ppm=True,style=style)
            if not mapped:
                if self.verbose:
                    print('Menguji sumber langsung dan struktur isi file…',flush=True)
                self.recurse('Langsung',bytes([RAW])+raw,['byte asli'],allow_ppm=True)
                numeric=number_node(raw)
                if numeric:
                    self.recurse('Angka per kolom',numeric,['angka per kolom + selisih'])
                for node in jpeg_nodes(raw,[3] if self.fast else range(4)):
                    self.recurse('JPEG',node,[f'simbol JPEG model {node[1]}'])
        packet,group,path=self.winner
        check(unpack(packet,book,len(raw))==raw,'Pemulihan tidak identik.')
        return packet

    def report(self,details=False):
        packet,group,path=self.winner
        print(f'Asli {size(len(self.raw))} byte. Kamus {size(len(self.book))} byte.')
        if details:
            print('Ukuran sudah mencakup header dan seluruh parameter.')
            for family,(n,route) in self.best.items():
                print(f'  {family:<26} {size(n):>12}  {" → ".join(route)}')
            print(f'{size(self.stopped)} cabang berhenti karena lapisan berikutnya tidak lebih kecil.')
        print(f'Metode terpilih menghasilkan {size(len(packet))} byte ({" → ".join(path)}).')
        if len(packet)<len(self.raw):
            saved=len(self.raw)-len(packet)
            pct=f'{100*saved/len(self.raw):.2f}'.replace('.',',')
            print(f'Hemat {size(saved)} byte ({pct}%).')
        else:
            print('Lebih hemat atau sama besar jika langsung mengirim file asli.')
        print('Pemulihan identik byte demi byte.')



def demo():
    import random
    rng=random.Random(12345)
    book=bytes(rng.randrange(256) for _ in range(12288))
    print('Kamus demonstrasi 12.288 byte. Data buatan, ukuran mencakup header.')
    cases=[('Potongan kamus',book[374:4470]),
           ('Pola terpotong',(b'Pasar A,35,2026-12-21\n'*300)[:4096]),
           ('Teks berpola',b''.join(f'Pasar {j%11}, beras {j%9}, hari {j}.\n'.encode() for j in range(126))),
           ('Acak independen',bytes(rng.randrange(256) for _ in range(4096)))]
    for label,raw in cases:
        s=Search(raw,book,False,False)
        p=s.run(widths=(4,))
        print(f'  {label:<18} {size(len(raw)):>6} → {size(len(p)):>6} byte. '
              f'{" → ".join(s.winner[2])}.',flush=True)
    print('Semua pulih identik. Kirim file asli saat resep lebih besar.')


def main():
    parser=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter)
    sub=parser.add_subparsers(dest='task',required=True)
    sub.add_parser('demo',help='Contoh mandiri dengan kamus buatan.')
    for action in ('uji','buat','pulihkan'):
        cmd=sub.add_parser(action)
        cmd.add_argument('input',type=Path)
        cmd.add_argument('kamus',type=Path)
        if action!='uji':
            cmd.add_argument('output',type=Path,help='File baru. Program tidak menimpa file yang ada.')
        if action!='pulihkan':
            cmd.add_argument('--blok',type=int,nargs='+',default=[4,8,48],help='Lebar blok v6. Bawaan 4, 8 dan 48.')
            cmd.add_argument('--kandidat',type=int,default=16,help='Kandidat alamat per kunci v6 (1–128).')
            cmd.add_argument('--toleransi',type=int,default=35,help='Persentase blok v6 yang boleh dikoreksi (0–95).')
            cmd.add_argument('--banding',action='store_true',help='Tampilkan hasil terbaik setiap keluarga metode.')
            src=cmd.add_mutually_exclusive_group()
            src.add_argument('--cepat',action='store_true',help='Lewati v6 dan kurangi variasi.')
            src.add_argument('--lanjut',type=Path,metavar='V6.p64',help='Gunakan resep lama P64B–F yang isinya sama.')
            mode=cmd.add_mutually_exclusive_group()
            mode.add_argument('--peta',action='store_true',help='Batasi ke resep berbasis kamus.')
            mode.add_argument('--tahap-v6',action='store_true',help='Batasi ke v6 dan pemampatan ulang instruksinya.')
        if action=='buat':
            cmd.add_argument('--hanya-hemat',action='store_true',help='Lewati penulisan jika hasil tidak lebih kecil.')
        cmd.add_argument('--maks-mib',type=int,default=64,help='Batas ukuran per file asli dan kamus dalam MiB. Bawaan 64.')
    args=parser.parse_args()
    try:
        if args.task=='demo':
            return demo()
        limit=args.maks_mib*MIB
        check(0<limit<=2**40,'Batas ukuran tidak valid.')
        if args.task!='uji':
            check(not args.output.exists(),'File tujuan sudah ada. Gunakan nama lain.')
        book=read(args.kamus,limit)
        if args.task=='pulihkan':
            blob=read(args.input,8*limit+65536)
            result=unpack(blob,book,limit)
            print(f'Kamus, ukuran hasil ({size(len(result))} byte), dan CRC32 cocok.')
        else:
            raw=read(args.input,limit)
            previous=read(args.lanjut,8*limit+65536) if args.lanjut else None
            search=Search(raw,book,args.cepat,True)
            result=search.run(args.blok,args.kandidat,args.toleransi,previous,args.peta,args.tahap_v6)
            search.report(args.banding)
            if args.task=='uji':
                return
            if args.hanya_hemat and len(result)>=len(raw):
                print('Resep dilewati karena opsi --hanya-hemat.')
                return
        with args.output.open('xb') as f:
            f.write(result)
        print(f'Tersimpan di {args.output}')
    except (OSError,ValueError,OverflowError,MemoryError,struct.error,zlib.error,lzma.LZMAError) as exc:
        parser.exit(1,f'Gagal. {exc}\n')


if __name__=='__main__':
    main()

