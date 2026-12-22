#!/usr/bin/env python3
"""Peta Base64 v2 · pilih alamat kamus yang menghemat bit.
Python 3.8+, tanpa paket tambahan. Kedua input dibaca sebagai byte asli.

  python3 peta_base64_v2.py demo
  python3 peta_base64_v2.py uji data.csv kamus.bin --banding
  python3 peta_base64_v2.py buat data.csv kamus.bin kirim.p64 --hanya-hemat
  python3 peta_base64_v2.py pulihkan kirim.p64 kamus.bin hasil.csv

Kamus yang sama persis diperlukan saat memulihkan. Gunakan misalnya kamus.bin
buatan kamus_os.py. Format P64B di sini berbeda dari resep .mic dan .r64.
Perintah pulihkan juga menerima resep P64A buatan peta_base64.py.

Pencarian beroperasi pada Base64 standar tanpa padding untuk kedua sisi.
Untuk tiap blok target, ambil sejumlah pilihan posisi di kamus. Cari deret
p + j*d, tabel alamat yang sering dipakai, dan indeks simbol 6 bit.
Biaya header, tabel, panjang, dan langkah masuk ke dalam ukuran resep.
Tidak ada kompresor tambahan. CRC32 digunakan untuk memeriksa pemulihan.

Bawaan menguji 4 dan 8 karakter dengan sampai 16 pilihan per blok.
--banding juga menguji satu alamat pertama dengan format baru yang sama.
Untuk pencarian lebih luas, coba --blok 3 4 5 6 8 --kandidat 32. Lebar kecil
dan pilihan yang banyak dapat memperlambat pencarian. Pencarian terbatas
pada kandidat, lebar, dan tabel yang diuji. Tidak ada jaminan minimum global.
"""
from array import array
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
    # K=1 untuk kontrol yang hanya melihat kecocokan pertama.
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


# Pembatas memori per halaman. Nilai ini merupakan bagian dari format P64B.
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
            # Membuang blok awal dari solusi sah tidak menaikkan biaya sisanya.
            # Karena itu cukup menguji ujung terpanjang pada setiap kelas.
            if longest<9:
                paths.append((min(length,9),p,delta,stepbits+6))
            if length>9:
                paths.append((length,p,delta,stepbits+14))
            longest=length
        options[i]=paths
    return options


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


def solve(tokens,rows,paths,w,bits,q,lookup):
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
                total=modebits+bits+extra+cost[i+length]
                if total<price:
                    price,op,arg=total,SERIES,index
        cost[i]=price
        actions[i]=op
        lengths[i]=arg
        if price+i*span<literal_best:
            literal_best=price+i*span
            literal_end=i
    return cost[0],actions,lengths


def put_page(out,tokens,options,w,bits,indices,detail,base):
    n=len(tokens)
    rows=[options.get(t,()) for t in tokens]
    paths=arithmetic_paths(rows,w,bits)
    freq=Counter(tokens)
    best=None
    for q,table,addresses,overhead in tables(freq,options,w,bits):
        lookup={token:j for j,token in enumerate(table)}
        price,ops,args=solve(tokens,rows,paths,w,bits,q,lookup)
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
        out.put(op,2)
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
        else:
            length,p,delta,extra=paths[i][args[i]]
            out.put(p,bits)
            tag=step_type(delta,w)
            out.put(tag,2)
            if tag>=2:
                out.put(zigzag(delta),6 if tag==2 else bits+1)
            out.put(int(length>9),1)
            out.put(length-2,11 if length>9 else 3)
            detail['runs']+=1
            detail['run_blocks']+=length
            changed=sum(rows[i+j][0]!=p+j*delta for j in range(length))
            detail['alt_run']+=changed
            if changed:
                detail['new_runs']+=1
                ex=detail.get('example')
                if ex is None or ex[3]<length:
                    detail['example']=(base+i*w,p,delta,length,
                         [rows[i+j][0] for j in range(min(length,6))])
        i+=length
    check(total==8*len(out.buf)+out.n-start_bit,'Biaya bit dan hasil enkode tidak sama.')


def read_page(rd,n,w,bits,d,symbols,out):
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
            length=1
            delta=0
            if op==SERIES:
                tag=rd.get(2)
                if tag==1:
                    delta=w
                elif tag>=2:
                    delta=signed(rd.get(6 if tag==2 else bits+1))
                large=rd.get(1)
                length=2+rd.get(11 if large else 3)
                check(not large or length>9)
            check(length<=remaining)
            end=p+(length-1)*delta
            check(min(p,end)>=0 and max(p,end)+w<=len(d),'Rujukan deret di luar kamus.')
            for j in range(length):
                pos=p+j*delta
                out.extend(d[pos:pos+w])
        remaining-=length


def pack_many(raw,book,w=4,k=16,compare=False,prepared=None):
    check(1<=w<=64,'Lebar harus 1 sampai 64 karakter.')
    check(1<=k<=128,'Kandidat harus 1 sampai 128.')
    check(book,'Kamus tidak boleh kosong.')
    t=standardize(raw)
    d=standardize(book)
    bits=max(1,(len(d)-1).bit_length())
    symbols,_=alphabet(d)
    codes={x:i for i,x in enumerate(symbols)}
    modes=[1,k] if compare and k>1 else [k]
    writers={m:Writer() for m in modes}
    stats={m:Counter() for m in modes}
    end=len(t)-len(t)%w
    for start in range(0,end,PAGE*w):
        page=t[start:min(end,start+PAGE*w)]
        tokens=[page[i:i+w] for i in range(0,len(page),w)]
        options=prepared if prepared is not None else occurrences([page],d,w,k)
        for m in modes:
            subset=options if m==k else {x:v[:1] for x,v in options.items()}
            put_page(writers[m],tokens,subset,w,bits,codes,stats[m],start)
            del subset
        del options,tokens
    head=HEADER.pack(b'P64B',w,len(raw),hashlib.sha256(book).digest()[:16],zlib.crc32(raw))
    for m in modes:
        for x in t[end:]:
            writers[m].put(codes[x],6)
        stats[m]['total']=end//w
        stats[m]['addr_bits']=bits
    return [(m,head+writers[m].finish(),stats[m]) for m in modes]


def unpack(blob,book,limit=64*MIB):
    if blob[:4]==b'P64A':
        return unpack_a(blob,book,limit)
    check(len(blob)>=HEADER.size)
    magic,w,n,ref,crc=HEADER.unpack_from(blob)
    check(magic==b'P64B' and 1<=w<=64,'Format resep tidak sesuai.')
    check(n<=limit,'Hasil melampaui batas ukuran.')
    check(book and hashlib.sha256(book).digest()[:16]==ref,'Kamus berbeda atau kosong.')
    d=standardize(book)
    bits=max(1,(len(d)-1).bit_length())
    symbols,_=alphabet(d)
    rd=Reader(memoryview(blob)[HEADER.size:])
    count,tail=divmod((n*8+5)//6,w)
    output=bytearray()
    for start in range(0,count,PAGE):
        read_page(rd,min(PAGE,count-start),w,bits,d,symbols,output)
    for _ in range(tail):
        output.append(symbols[rd.get(6)])
    check(rd.i==len(rd.data) and rd.n<8 and rd.value==0)
    result=b64decode(output+b'='*(-len(output)%4),validate=True)
    check(len(result)==n and zlib.crc32(result)==crc and standardize(result)==output,
          'Pemulihan gagal melewati pemeriksaan isi.')
    return result


def show(w,m,packet,stats):
    print(f'  Maks. {m:>3} kandidat · {size(len(packet))} byte · '
          f'{size(stats["runs"])} deret, {size(stats["run_blocks"])} blok dalam deret')
    print(f'     {size(stats["short"])} kode pendek, {size(stats["direct"])} alamat langsung, '
          f'{size(stats["symbols"])} blok lewat indeks simbol.')
    if stats['alt_table'] or stats['alt_run']:
        print(f'     Alamat alternatif dipakai pada {size(stats["alt_table"])} entri tabel '
              f'dan {size(stats["alt_run"])} blok dalam deret.')
    example=stats.get('example')
    if example is not None:
        start,p,d,n,naive=example
        seq=[p+j*d for j in range(len(naive))]
        print(f'     Contoh mulai karakter {start} pada Base64 target, lebar {w}.')
        print(f'     Pilihan pertama {naive}')
        print(f'     Pilihan baru    {seq}')
        print(f'     Posisi = {p} + ({d}) × j, untuk j = 0 sampai {n-1}.')


def select(raw,book,widths,k,compare=False):
    best=control=None
    print(f'Asli {size(len(raw))} byte. Kamus {size(len(book))} byte.')
    for w in dict.fromkeys(widths):
        print(f'\nBlok {w} karakter Base64. Menelusuri kamus…',flush=True)
        for m,packet,stats in pack_many(raw,book,w,k,compare):
            check(unpack(packet,book,len(raw))==raw,'Pemulihan tidak identik.')
            show(w,m,packet,stats)
            if m==1:
                control=min(control,len(packet)) if control is not None else len(packet)
            if best is None or len(packet)<=len(best[0]):
                best=(packet,m,w)
    result,m,w=best
    print(f'\nTerpilih {size(len(result))} byte, lebar {w}, batas {m} kandidat.')
    if control is not None and k>1:
        print(f'Selisih dengan pilihan pertama terbaik {size(control-len(result))} byte.')
    if len(result)<len(raw):
        print(f'Hemat {size(len(raw)-len(result))} byte dari file asli.')
    else:
        print('Kirim file asli jika tujuannya meminimalkan ukuran.')
    print('Pemulihan identik byte demi byte.')
    return result


def demo():
    print('Contoh buatan. Setiap huruf punya dua posisi. Indeks dimulai dari nol.')
    # Materi uji sengaja memakai simbol Base64 yang valid di setiap posisi.
    letters=b'ABCDEFGH'
    d=bytearray(b'/'*104)
    for j,first in enumerate([1,7,3,11,6,9,13,8]):
        d[first]=d[30+j*10]=letters[j]
    out=select(b64decode(letters),b64decode(d),[1],16,True)
    check(unpack(out,b64decode(d))==b64decode(letters))
    print('\nContoh buatan yang lebih panjang. Ada pilihan kedua untuk 48 blok.')
    d=bytearray(b'/'*640)
    tokens=[bytes([a])+b'0xZ' for a in ABC[:48]]
    for j,token in enumerate(tokens):
        # Posisi pengecoh berbeda setiap blok, urutannya dibalik per pasangan.
        p=4*(j^1)
        d[p:p+4]=token
        base=220+j*8
        d[base:base+4]=token
    select(b64decode(b''.join(tokens)),b64decode(d),[4],16,True)


def main():
    parser=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter)
    sub=parser.add_subparsers(dest='task',required=True)
    sub.add_parser('demo',help='Lihat perbandingan pada dua contoh buatan.')
    for action in ('uji','buat','pulihkan'):
        cmd=sub.add_parser(action)
        cmd.add_argument('input',type=Path)
        cmd.add_argument('kamus',type=Path)
        if action!='uji':
            cmd.add_argument('output',type=Path,help='Nama file baru, tanpa menimpa file lama.')
        if action!='pulihkan':
            cmd.add_argument('--blok',type=int,nargs='+',default=[4,8],help='Lebar blok dalam karakter Base64, 1 sampai 64.')
            cmd.add_argument('--kandidat',type=int,default=16,help='Batas pilihan posisi per blok, 1 sampai 128.')
            cmd.add_argument('--banding',action='store_true',help='Bandingkan dengan pemakaian alamat pertama saja.')
        if action=='buat':
            cmd.add_argument('--hanya-hemat',action='store_true')
        cmd.add_argument('--maks-mib',type=int,default=64,help='Batas ukuran file dan kamus dalam MiB.')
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
            result=select(raw,book,args.blok,args.kandidat,args.banding)
            if args.task=='uji' or (args.hanya_hemat and len(result)>=len(raw)):
                return
        with args.output.open('xb') as f:
            f.write(result)
        print(f'Tersimpan di {args.output}')
    except (OSError,ValueError,OverflowError,MemoryError) as exc:
        parser.exit(1,f'Gagal. {exc}\n')


if __name__=='__main__':
    main()
