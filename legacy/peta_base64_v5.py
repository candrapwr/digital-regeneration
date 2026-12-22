#!/usr/bin/env python3
"""Peta Base64 v5 · rumus alamat, transformasi karakter, dan koreksi.
Python 3.8+. NumPy opsional mempercepat pencarian di kamus besar.

  python3 peta_base64_v5.py demo
  python3 peta_base64_v5.py uji data.csv kamus.bin --banding
  python3 peta_base64_v5.py buat data.csv kamus.bin kirim.p64 --hanya-hemat
  python3 peta_base64_v5.py pulihkan kirim.p64 kamus.bin hasil.csv

Kedua file masukan berupa byte asli. Gunakan kamus yang isinya sama persis
di kedua mesin. Base64 standar tanpa tanda = digunakan di kedua sisi.
Semua posisi dihitung dari nol. Untuk blok ke-j dengan lebar w, baca
karakter ke-r di alamat P(j)+r. Ambil indeks x dalam alfabet A–Z, a–z,
0–9, +, /. Indeks di target adalah (a*x + b*i + c) mod 64 dengan i=j*w+r.
Indeks i dimulai lagi dari nol untuk setiap deret. Jika a=0, rumus
menghasilkan pola mandiri. Koreksi diterapkan sesudah transformasi.

V5 memakai jendela awal delapan karakter. Lebar di bawah 8 menguji
transformasi pada alamat berurutan. Mulai lebar 8, pencari juga mencoba
langkah lain serta pola kuadrat, modular, geometris, rekursif dan kisi.
Untuk jendela dengan semua selisih kedua nol, hanya pola mandiri yang
diusulkan oleh pencari baru. Seluruh pilihan v4 tetap tersedia.

Pencarian ini terbatas. Bawaan lebar 4 dan 8, hingga 16 kandidat per kunci,
maksimal 2.049 blok per deret dan 512 posisi koreksi. Toleransi 35 berarti
hingga 35% blok dalam deret boleh perlu perbaikan. Blok awal dan akhir
harus cocok. Semua hasil diverifikasi utuh hingga byte terakhir.

--banding mengukur v4 dan v5 pada kandidat yang sama. --v4 menonaktifkan
transformasi. --linear memakai v2. Pembaca menerima format P64A–P64E.
Ukuran meliputi header 33 byte, tabel, rumus, koreksi dan pengisi bit.
Kamus dan program diasumsikan sudah ada di kedua sisi. Tanpa kompresor
tambahan. zlib hanya digunakan untuk CRC32. Resep bisa lebih besar dari
file asli. Gunakan --hanya-hemat agar file seperti itu tidak ditulis.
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


def put_table(writer,q,positions,bits):
    writer.put(q,4)
    if not q:
        return
    writer.put(len(positions)-1,q)
    writer.put(positions[0],bits)
    for before,now in zip(positions,positions[1:]):
        tag=delta_type(now-before,bits)
        writer.put(tag,2)
        if tag==3:
            writer.put(now,bits)
        else:
            writer.put(zigzag(now-before),6*(tag+1))


def get_table(reader,bits,d,w):
    q=reader.get(4)
    check(q<=MAX_TABLE)
    if q==0:
        return 0,[]
    amount=1+reader.get(q)
    offsets=[reader.get(bits)]
    for _ in range(1,amount):
        tag=reader.get(2)
        p=reader.get(bits) if tag==3 else offsets[-1]+signed(reader.get(6*(tag+1)))
        offsets.append(p)
    check(all(0<=p<=len(d)-w for p in offsets),'Alamat tabel di luar kamus.')
    return q,[d[p:p+w] for p in offsets]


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


def get_series(rd,p,w,bits,extended,allow_patch=False,allow_affine=False):
    tag=rd.get(2)
    if tag<2:
        desc=(0,w)[tag]
    elif tag==2:
        desc=signed(rd.get(6))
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
        predicted=transformed(d[pos:pos+w],params,j*w)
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
        overhead=TRANSFORM_COST if params is not None else 6
        extra=overhead+model_cost+(4 if length<=9 else 12)+price
        # Jika sudah lebih mahal daripada satu kelompok literal, abaikan.
        if params is not None and bits+extra>=6*w*length+len(tokens).bit_length():
            return
        if length not in best or extra<best[length][2]:
            best[length]=(p,desc,extra,kind,params)

    for j,pos in enumerate(positions(p,desc,limit)):
        if pos<0 or pos>len(d)-w:
            break
        target=tokens[i+j]
        predicted=transformed(d[pos:pos+w],params,j*w)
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


def put_page(out,tokens,options,rows,paths,w,bits,indices,detail,base,extended,d,patches):
    n=len(tokens)
    freq=Counter(tokens)
    best=None
    for q,table,addresses,overhead in tables(freq,options,w,bits):
        lookup={token:j for j,token in enumerate(table)}
        price,ops,args=solve(tokens,rows,paths,w,bits,q,lookup,patches)
        total=4+overhead+price
        if best is None or total<best[0]:
            best=(total,ops,args,q,table,addresses,lookup)
    total,ops,args,q,table,addresses,lookup=best
    start_bit=8*len(out.buf)+out.n
    put_table(out,q,addresses,bits)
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
            if params is None:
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
            put_series(out,p,desc,length,w,bits,True)
            if kind is not None:
                put_fixes(out,kind,tokens,rows,i,length,p,desc,d,w,bits,indices,detail,base,params)
            detail['runs']+=1
            detail['run_blocks']+=length
            detail['linear' if isinstance(desc,int) else NAMES[desc[0]]]+=1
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


def read_page(rd,n,w,bits,d,symbols,out,extended,allow_patch,allow_affine):
    q,table=get_table(rd,bits,d,w)
    remaining=n
    while remaining:
        if q and rd.get(1)==0:
            rank=rd.get(q)
            check(rank<len(table))
            out.extend(table[rank])
            remaining-=1
            continue
        op=rd.get(2)
        if op in (LITERAL,PLAIN):
            length=1 if op==LITERAL else rd.get(n.bit_length())
            check(0<length<=remaining)
            for _ in range(w*length):
                out.append(symbols[rd.get(6)])
        else:
            p=rd.get(bits)
            desc,length=get_series(rd,p,w,bits,extended,allow_patch,allow_affine) if op==SERIES else (0,1)
            check(length<=remaining)
            params=None
            patched=isinstance(desc,tuple) and desc[0]==PATCH
            if patched:
                desc=desc[1]
            elif isinstance(desc,tuple) and desc[0]==AFFINE:
                _,desc,params,patched=desc
            begin=len(out)
            for j,pos in enumerate(positions(p,desc,length)):
                check(0<=pos<=len(d)-w,'Rujukan deret di luar kamus.')
                out.extend(transformed(d[pos:pos+w],params,j*w))
            if patched:
                apply_fixes(rd,out,begin,length,d,w,bits,symbols)
        remaining-=length


def pack_many(raw,book,w=4,k=16,compare=False,linear=False,tolerance=35,search=None,legacy=False):
    check(1<=w<=64,'Lebar harus 1 sampai 64 karakter.')
    check(1<=k<=128,'Kandidat harus 1 sampai 128.')
    check(book,'Kamus tidak boleh kosong.')
    t=standardize(raw)
    d=standardize(book)
    bits=max(1,(len(d)-1).bit_length())
    symbols,_=alphabet(d)
    codes={x:i for i,x in enumerate(symbols)}
    check(0<=tolerance<=95,'Toleransi harus 0 sampai 95 persen.')
    modes=[2] if linear else ([4] if legacy else ([4,5] if compare else [5]))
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
        for m in modes:
            if m==5:
                prepared=search if search is not None else transform_index(page,d,w,k)
                patches=extend_options(tokens,rows,paths,d,w,bits,tolerance,patches,prepared)
                del prepared
            put_page(writers[m],tokens,options,rows,paths,w,bits,codes,stats[m],start,m>=3,d,patches)
        del options,tokens,paths,rows,patches
    result=[]
    digest=hashlib.sha256(book).digest()[:16]
    for m in modes:
        magic=b'P64D' if stats[m]['patched'] else (b'P64C' if m>=3 else b'P64B')
        if stats[m]['transforms']:
            magic=b'P64E'
        head=HEADER.pack(magic,w,len(raw),digest,zlib.crc32(raw))
        for x in t[end:]:
            writers[m].put(codes[x],6)
        stats[m]['total']=end//w
        stats[m]['addr_bits']=bits
        result.append((m,head+writers[m].finish(),stats[m]))
    return result


def unpack(blob,book,limit=64*MIB):
    if blob[:4]==b'P64A':
        return unpack_a(blob,book,limit)
    check(len(blob)>=HEADER.size)
    magic,w,n,ref,crc=HEADER.unpack_from(blob)
    check(magic in (b'P64B',b'P64C',b'P64D',b'P64E') and 1<=w<=64,'Format resep tidak sesuai.')
    check(n<=limit,'Hasil melampaui batas ukuran.')
    check(book and hashlib.sha256(book).digest()[:16]==ref,'Kamus berbeda atau kosong.')
    d=standardize(book)
    bits=max(1,(len(d)-1).bit_length())
    symbols,_=alphabet(d)
    rd=Reader(memoryview(blob)[HEADER.size:])
    count,tail=divmod((n*8+5)//6,w)
    output=bytearray()
    for start in range(0,count,PAGE):
        read_page(rd,min(PAGE,count-start),w,bits,d,symbols,output,magic!=b'P64B',magic in (b'P64D',b'P64E'),magic==b'P64E')
    for _ in range(tail):
        output.append(symbols[rd.get(6)])
    check(rd.i==len(rd.data) and rd.n<8 and rd.value==0)
    result=b64decode(output+b'='*(-len(output)%4),validate=True)
    check(len(result)==n and zlib.crc32(result)==crc and standardize(result)==output,
          'Pemulihan gagal melewati pemeriksaan isi.')
    return result


def show(w,mode,packet,stats):
    label={2:'v2 linear',4:'v4 tanpa transformasi',5:'v5 dengan transformasi'}[mode]
    print(f'  {label} · {size(len(packet))} byte. '
          f'{size(stats["run_blocks"])} blok dalam {size(stats["runs"])} deret.')
    if stats['patched']:
        print(f'     {size(stats["patched"])} deret terkoreksi, '
              f'{size(stats["wrong"])} dari {size(stats["covered"])} blok diperbaiki.')
    if mode!=5:
        return
    if not stats['transforms']:
        print('     Tidak ada transformasi yang lebih hemat.')
        return
    length,start,p,desc,params,kind=stats['affine_example']
    a,b,c=params
    print(f'     {size(stats["transforms"])} transformasi pada '
          f'{size(stats["affine_blocks"])} blok. Pola mandiri {stats["independent"]}.')
    print(f'     Contoh di karakter {start} pada Base64 target, lebar {w}.')
    print(f'     P(j) = {formula(p,desc)} untuk j dari 0 sampai {length-1}.')
    print(f'     Nilai = ({a} × x + {b} × i + {c}) mod 64.')
    if kind is not None:
        print(f'     Jenis koreksi {FIX_NAMES[kind]}.')


def select(raw,book,widths,k,compare=False,linear=False,tolerance=35,legacy=False):
    best=control=None
    print(f'Asli {size(len(raw))} byte. Kamus {size(len(book))} byte. '
          f'Maksimal {k} kandidat per blok.')
    widths=list(dict.fromkeys(widths))
    check(widths and all(1<=w<=64 for w in widths),'Lebar harus 1 sampai 64 karakter.')
    check(book and 1<=k<=128 and 0<=tolerance<=95,'Periksa kamus, kandidat, dan toleransi.')
    search=None
    step=min(widths)
    if (not legacy and not linear and len(widths)>1 and
            all(w%step==0 for w in widths) and (8*len(raw)+5)//6<=PAGE*step):
        print('Mencari pola perubahan karakter di kamus…',flush=True)
        search=transform_index(standardize(raw),standardize(book),step,k)
    for w in widths:
        print(f'\nBlok {w} karakter Base64. Menelusuri kamus…',flush=True)
        for mode,packet,stats in pack_many(raw,book,w,k,compare,linear,tolerance,search,legacy):
            check(unpack(packet,book,len(raw))==raw,'Pemulihan tidak identik.')
            show(w,mode,packet,stats)
            if mode==4:
                control=len(packet) if control is None else min(control,len(packet))
            if best is None or len(packet)<=len(best[0]):
                best=(packet,mode,w,stats)
    result,mode,w,stats=best
    print(f'\nTerpilih {size(len(result))} byte, lebar {w}, format {result[:4].decode()}.')
    if compare:
        print(f'Hemat {size(control-len(result))} byte dibandingkan v4 terbaik.')
    if len(result)<len(raw):
        print(f'Hemat {size(len(raw)-len(result))} byte dari file asli.')
    else:
        print('Kirim file asli jika tujuannya meminimalkan ukuran.')
    print('Pemulihan identik byte demi byte.')
    return result


def demo():
    """Kontrol sintetis. Pencari menerima hanya isi kamus dan isi file uji."""
    import random
    rng=random.Random(12345)
    book=bytes(rng.randrange(256) for _ in range(98304))
    d=standardize(book)
    w=8
    chosen=sorted(rng.sample(range(8,992),50))
    print('Uji sintetis. Kamus 98.304 byte. Target 1.000 blok × 8 karakter Base64.')
    print('Satu karakter per blok berubah di 50 lokasi untuk kasus dengan koreksi.')
    print('Semua ukuran resep dalam byte, termasuk metadata.')
    print('Contoh                      Asli      v4      v5    Hemat dari v4')
    cases=[('Salinan langsung',8,(1,0,0),False),
           ('Transformasi',8,(5,3,17),False),
           ('Transformasi + koreksi',8,(5,3,17),True),
           ('Pengali genap',8,(6,9,21),False),
           ('Langkah 11 + koreksi',11,(5,3,17),True),
           ('Acak independen',0,None,False)]
    for name,step,coeff,noise in cases:
        if coeff is None:
            raw=bytes(rng.randrange(256) for _ in range(6000))
        else:
            a,b,c=coeff
            source=b''.join(d[777+j*step:785+j*step] for j in range(1000))
            target=bytearray(ABC[(a*ABC.index(ch)+b*i+c)%64] for i,ch in enumerate(source))
            if noise:
                for j in chosen:
                    target[j*w]=ABC[(ABC.index(target[j*w])+19)%64]
            raw=b64decode(target,validate=True)
        old,new=pack_many(raw,book,w,16,True)
        check(unpack(old[1],book)==raw==unpack(new[1],book))
        u,v=len(old[1]),len(new[1])
        check(v<=u)
        print(f'{name:26} {len(raw):6} {u:7} {v:7} {u-v:11}')
        if new[2]['transforms']:
            length,start,p,desc,params,kind=new[2]['affine_example']
            print(f'  Ditemukan P(j) = {formula(p,desc)}, (a,b,c) = {params}. '
                  f'{new[2]["wrong"]} blok dikoreksi.')
    print('Semua hasil pulih identik byte demi byte.')


def main():
    parser=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter)
    sub=parser.add_subparsers(dest='task',required=True)
    sub.add_parser('demo',help='Uji rumus nilai karakter, koreksi dan data acak.')
    for action in ('uji','buat','pulihkan'):
        cmd=sub.add_parser(action)
        cmd.add_argument('input',type=Path)
        cmd.add_argument('kamus',type=Path)
        if action!='uji':
            cmd.add_argument('output',type=Path,help='Nama file baru, tanpa menimpa file lama.')
        if action!='pulihkan':
            cmd.add_argument('--blok',type=int,nargs='+',default=[4,8],help='Lebar blok dalam karakter Base64, 1 sampai 64.')
            cmd.add_argument('--kandidat',type=int,default=16,help='Batas pilihan posisi per blok, 1 sampai 128.')
            cmd.add_argument('--toleransi',type=int,default=35,help='Batas persen blok yang dikoreksi, 0 sampai 95. Bawaan 35.')
            mode=cmd.add_mutually_exclusive_group()
            mode.add_argument('--banding',action='store_true',help='Bandingkan v4 dan v5 dengan lebar dan kandidat yang sama.')
            mode.add_argument('--v4',action='store_true',help='Gunakan v4 tanpa transformasi nilai.')
            mode.add_argument('--linear',action='store_true',help='Gunakan hanya metode v2 dan tulis format P64B.')
        if action=='buat':
            cmd.add_argument('--hanya-hemat',action='store_true',help='Tulis resep hanya bila lebih kecil dari file asli.')
        cmd.add_argument('--maks-mib',type=int,default=64,help='Batas ukuran file dan kamus dalam MiB. Bawaan 64.')
    args=parser.parse_args()
    try:
        if args.task=='demo':
            return demo()
        limit=args.maks_mib*MIB
        check(0<limit<=2**40,'Batas ukuran tidak valid.')
        book=read(args.kamus,limit)
        if args.task=='pulihkan':
            blob=read(args.input,6*limit+128)
            result=unpack(blob,book,limit)
            print('Kamus, ukuran hasil, dan CRC32 cocok.')
        else:
            raw=read(args.input,limit)
            result=select(raw,book,args.blok,args.kandidat,args.banding,args.linear,args.toleransi,args.v4)
            if args.task=='uji' or (args.hanya_hemat and len(result)>=len(raw)):
                return
        with args.output.open('xb') as f:
            f.write(result)
        print(f'Tersimpan di {args.output}')
    except (OSError,ValueError,OverflowError,MemoryError) as exc:
        parser.exit(1,f'Gagal. {exc}\n')


if __name__=='__main__':
    main()
