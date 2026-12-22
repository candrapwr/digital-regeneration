# Resep64 v3

**Hasil uji dan petunjuk penggunaan · 21 Desember 2026**

Pada 12 file uji dalam 11 format, ukuran total turun dari **5.436.951 menjadi 2.955.074 byte**. Penghematan mencapai 45,65% dari total asli atau 10,51% dari hasil v2. Pengujian memulihkan setiap resep terpilih dalam proses Python terpisah dan membandingkan semua byte dengan file asal.

## 1. Perbandingan tanpa kamus tambahan

Seluruh angka ukuran memakai satuan byte dan mencakup metadata resep. Kedua komputer diasumsikan sudah memiliki program yang sama. Setiap file diproses sendiri. Program tidak memanfaatkan salinan file uji lain dalam perbandingan utama.

| File sampel | Asli | v2 | Standar terbaik | v3 | Metode terpilih |
|---|---:|---:|---:|---:|---|
| CSV · `Stocks.csv` | 67.924 | 27.134 | 24.095 | 24.095 | LZMA |
| Python · `resep64_v2.py` | 26.254 | 9.040 | 8.598 | 8.598 | bzip2 |
| JSON · `issue.json` | 117.105 | 7.002 | 5.761 | 5.761 | bzip2 |
| DOCX · `default.docx` | 38.116 | 35.390 | 34.779 | 34.691 | Susun ulang ZIP lalu LZMA |
| PDF · `lm-info.pdf` | 900.836 | 800.560 | 795.039 | 795.039 | LZMA |
| ZIP · `images_colibre.zip` | 2.956.398 | 1.621.338 | 1.393.392 | 1.367.941 | Susun ulang ZIP lalu LZMA |
| PNG · `logo2.png` | 22.279 | 22.069 | 22.069 | 22.067 | Blok dan zlib |
| JPG · `flower.jpg` | 142.987 | 135.779 | 135.779 | 135.629 | Blok dan zlib |
| JPG · `china.jpg` | 196.653 | 195.652 | 195.652 | 195.620 | Blok dan zlib |
| MP4 · `example-movie.mp4` | 194.607 | 66.538 | 62.467 | 62.467 | LZMA |
| WAV · `test-44100Hz-le-1ch-4bytes.wav` | 17.720 | 2.830 | 2.711 | 2.711 | LZMA |
| TTF · `DejaVuSans.ttf` | 756.072 | 378.808 | 301.183 | 300.455 | Blok lalu LZMA |
| **Total** | **5.436.951** | **3.302.140** | **2.981.525** | **2.955.074** | |

Kolom **Standar terbaik** mengambil ukuran terkecil dari zlib, bzip2, dan LZMA pada file utuh dalam wadah resep yang diuji. Pada 12 sampel ini, v2 selalu memilih zlib. Versi 3 memilih kompresor standar untuk enam file. Enam file lainnya mendapat manfaat dari pemilahan blok atau pengelompokan bagian arsip.

- Beralih dari v2 ke pilihan kompresor standar terbaik menghemat 320.615 byte.
- Pemrosesan tambahan v3 menghemat 26.451 byte lagi, atau 0,89% dibandingkan total kompresor standar terbaik. Sebanyak 25.451 byte dari selisih itu berasal dari satu arsip ZIP.
- Pada dua JPG, pemilahan blok menghemat 150 byte dan 32 byte dibandingkan pilihan standar terbaik. Penghematan tambahan pada PNG hanya 2 byte.

**Konteks sampel.** CSV dan PNG berasal dari contoh Matplotlib. JSON berasal dari contoh pengujian jsonschema, DOCX dari templat python-docx, dan JPG dari scikit-learn. PDF adalah dokumentasi Latin Modern, ZIP berisi ikon LibreOffice, MP4 merupakan klip contoh TeX Live, WAV berasal dari data uji SciPy, dan TTF adalah font DejaVu Sans. Sampel Python merupakan skrip v2 yang digunakan sebelumnya. Arsip ZIP memuat 4.540 entri tanpa kompresi dan satu entri terkompresi. Klip contoh MP4 berukuran kecil. Rasio setiap sampel bergantung pada isinya dan tidak mewakili semua file berekstensi sama.

## 2. Pengiriman dengan kamus yang sudah tersedia

Pengirim dan penerima menyimpan file acuan yang sama. Ukuran kiriman mencakup penanda 16 byte untuk mencocokkan kamus. Kolom terakhir memperlihatkan biaya jika salinan acuan harus dikirim mentah satu kali terlebih dahulu.

| Target | Asli | v3 tanpa acuan | Ukuran acuan | Resep dengan acuan | Acuan mentah + resep |
|---|---:|---:|---:|---:|---:|
| CSV dengan tambahan 9 baris | 67.924 | 24.095 | 66.557 | **487** | 67.044 |
| Skrip Python v2 dengan acuan v1 | 26.254 | 8.598 | 8.954 | **6.715** | 15.669 |
| china.jpg dengan acuan flower.jpg | 196.653 | 195.620 | 142.987 | **192.859** | 335.846 |

Untuk simulasi CSV, file lama berisi baris sampai Desember 2021. Versi terbaru menambah sembilan baris sebanyak 1.367 byte. Penerima menyalin 66.557 byte dari versi lama, lalu menerapkan tambahan dari resep. Rangkaian instruksi dan isi tambahan awalnya berukuran 1.403 byte. Kompresi dengan konteks kamus membuatnya menjadi 487 byte. Kiriman itu 97,98% lebih kecil daripada hasil v3 tanpa acuan.

Jika penerima belum punya acuan, ukuran 24.095 byte lebih hemat untuk satu pengiriman CSV ini. Kamus tambahan paling bermanfaat bila tersedia sejak awal atau dipakai berulang kali.

## 3. Kontrol sintetis dan pengujian program

| Data uji | Asli | v2 | v3 |
|---|---:|---:|---:|
| Diagonal dengan motif ABCDE | 1.048.576 | 19 | 19 |
| Diagonal dengan 13.981 simbol Base64 diubah | 1.048.576 | 27.940 | 25.123 |
| Byte acak dari sistem operasi | 1.048.576 | 1.048.587 | 1.048.587 |

Pada kontrol kedua, v3 memisahkan jarak antarposisi yang berubah dari karakter penggantinya, lalu mengompresi kedua deret itu. Kontrol acak hanya mendapat tambahan 11 byte pembungkus. Opsi `--hanya-hemat` menghindari penulisan resep yang sama besar atau lebih besar.

Pengujian tambahan memeriksa 2.204 rangkaian instruksi, meliputi seluruh 10 jenis operasi blok. Uji lain mencakup masukan kosong, panjang ganjil, data terpotong, kamus keliru, penyisipan, penghapusan, pembacaan versi lama, dan pencegahan penimpaan file. Pemulihan dua lapis juga berhasil pada salah satu kandidat sintetis. Kandidat lain yang lebih kecil tetap menang untuk sampel itu.

## 4. Menjalankan program

Gunakan Python 3.8 atau lebih baru dengan modul standar zlib, bz2 dan lzma. Pengujian dilakukan di Linux dengan Python 3.12.16. Program berjalan secara lokal, memakai memori, dan tidak memerlukan paket dari pip. Jalankan dari folder tempat skrip disimpan.

### Uji data buatan dan periksa file sendiri

```bash
python3 resep64_v3.py demo
python3 resep64_v3.py analisis data.pdf
python3 resep64_v3.py uji data.pdf foto.jpg video.mp4 arsip.zip
```

Perintah `uji` menampilkan ukuran v2 dan v3 serta memeriksa pemulihan tanpa menulis file hasil. Jika nama file mengandung spasi, bungkus namanya dalam tanda kutip.

### Kirim file tanpa acuan

```bash
python3 resep64_v3.py buat data.pdf kirim.r64 --hanya-hemat
python3 resep64_v3.py info kirim.r64
python3 resep64_v3.py pulihkan kirim.r64 pulih.pdf
```

Jika perintah pertama melewati penulisan, kirim file asli. Gunakan nama output baru agar tidak tertukar dengan resep percobaan sebelumnya.

### Kirim revisi dengan versi lama sebagai kamus

Di komputer pengirim, simpan file lama dan file baru, lalu jalankan perintah berikut.

```bash
python3 resep64_v3.py buat baru.csv perubahan.r64 --kamus lama.csv --hanya-hemat
```

Jika resep terbentuk, kirim file resepnya. Komputer penerima memerlukan skrip dan salinan lama yang identik apabila resep memakai kamus.

```bash
python3 resep64_v3.py pulihkan perubahan.r64 hasil.csv --kamus lama.csv
```

Pada Mac atau Linux, jika kedua salinan tersedia untuk pengecekan, `cmp baru.csv hasil.csv` akan selesai tanpa keluaran ketika semua byte sama.

### Buat satu kamus dari beberapa berkas

```bash
python3 resep64_v3.py kamus bersama.rkd template.docx logo.png data_lama.csv
python3 resep64_v3.py buat laporan.docx kirim.r64 --kamus bersama.rkd
python3 resep64_v3.py pulihkan kirim.r64 salinan.docx --kamus bersama.rkd
```

Kamus gabungan berisi salinan data sumber. Sediakan salinan yang identik di kedua komputer dan bagikan hanya kepada pihak yang boleh membaca sumbernya.

## 5. Cara memilih resep

1. Program membandingkan metode versi lama, kompresi utuh, serta beberapa rencana blok. Pada tiap bagian program dapat menyimpan data mentah, salinan blok sebelumnya, acuan kamus, pola berulang, deret angka, rumus Base64 atau hasil zlib.
2. Batas blok awal berkisar dari 16 hingga 65.536 byte. Setiap bagian dibandingkan dengan dua pecahan yang lebih kecil. Untuk kamus tambahan, pencocokan rentang juga mencari bagian yang bergeser akibat penyisipan dan penghapusan.
3. Program menguji pemadatan atas rangkaian instruksi dan data. Lapisan baru hanya dipakai bila ukurannya berkurang sesudah menghitung penanda dan ukuran lapisan. Bawaan tiga lapis. Gunakan `--lapis 0` untuk menonaktifkannya atau `--lapis 6` untuk mencoba batas tertinggi.
4. Program memilih paket terkecil dari kandidat yang diuji dan memulihkannya sebelum menulis. Penerima memeriksa ukuran dan CRC32. Program memulihkan isi biner. Nama file, izin, dan waktu modifikasi tidak disertakan.

Pencarian memakai sampel dan sejumlah model terbatas. Tidak ada jaminan semua file mengecil atau rumus paling pendek selalu ditemukan. Batas awal file asli dan kamus masing-masing 64 MiB. Untuk file lebih besar, atur misalnya `--maks-mib 256` pada pengirim dan penerima bila memori cukup. Pemakaian RAM dapat melebihi ukuran file karena beberapa kandidat diproses dalam memori.
