# DRT V9 · Pemetaan posisi 64 elemen Base64

[Bahasa Indonesia](../README.md) · [English summary](../README.en.md#v9-results) · [Data hasil](v9.csv) · [48 kandidat per sampel](v9_candidates.json)

V8 menggunakan file eksternal sebagai kamus. Hasilnya menunjukkan bahwa kamus yang memuat seluruh pasangan byte bisa berfungsi seperti tabel pengganti. V9 mengeksplorasi pemikiran lanjutan penggagas DRT. Jika bagian dasar yang digunakan hanya simbol Base64, penerima cukup memiliki alfabet standar 64 simbol dalam program. Penelitian berfokus pada aturan untuk menentukan letak setiap simbol.

## Contoh konstruksi

Misalkan target Base64 adalah `ABACABAC`. Dengan posisi mulai dari nol, peta dapat dinyatakan sebagai berikut.

| ID simbol | Posisi | Rumus posisi (n = 0, 1, ...) | Jumlah |
|---:|---|---|---:|
| 0 (A) | 0, 2, 4, 6 | 2n | 4 |
| 1 (B) | 1, 5 | 1 + 4n | 2 |
| 2 (C) | 3, 7 | 3 + 4n | 2 |

Ini ilustrasi rumus, bukan format paket persis yang dipilih program. V9 menyimpan panjang file, ID metode, jumlah posisi, parameter dan jarak antarkemunculan. Jika satu simbol merupakan pengisi seluruh posisi tersisa, daftar posisinya tidak perlu disimpan. Karakter padding `=` ditambahkan berdasarkan panjang file saat decoding.

## Desain eksperimen

V9 mencoba enam tata letak angka. Pemetaan dapat memakai indeks asli atau indeks dalam daftar posisi yang belum terisi. Urutan pengisian adalah urutan alfabet atau urutan frekuensi dari yang paling jarang. Varian jarang (*sparse*) mencatat hanya alfabet yang digunakan. Dalam setiap tata letak, dua strategi diuji:

- Delta posisi: selisih dengan posisi sebelumnya dikurangi satu, lalu ditulis sebagai bilangan bulat berukuran variabel.
- Adaptif: memilih representasi delta, rentetan jarak yang sama (rumus aritmetika), pola jarak periodik hingga 32 suku, atau kode Rice atas jarak posisi.

Setiap aliran angka dicoba dengan empat pilihan: tanpa kompresi tambahan, zlib, bz2, dan lzma. Jadi ada **48 kandidat per target**, dipilih dari ukuran paket lengkap. `--plain` hanya mengizinkan resep angka tanpa kompresi tambahan. Bahkan pada mode tersebut, bilangan bulat dan kode Rice tetap memiliki pengodean biner yang ringkas. Tidak ada opcode yang menuliskan potongan isi file sumber ke keluaran. Setiap karakter dihasilkan dengan memilih elemen alfabet tetap dan mengisi posisi yang ditentukan.

## Hasil pengukuran

Semua ukuran berikut adalah byte. Angka V7 dan V8 diambil dari laporan sebelumnya, tanpa menjalankan kembali pencarian historis. Pada V8, resep dari wallpaper menggunakan k = 2. Kolom V9 angka menunjukkan paket terkecil tanpa kompresi tambahan; kolom V9 terbaik menunjukkan paket terkecil dari seluruh kandidat. Semua paket terbaik V9 dipulihkan secara independen oleh proses penerima yang tidak diberi argumen target maupun file kamus. Penerima memiliki program dan resep. Hasilnya diperiksa terhadap target byte demi byte.

| File | Asli | V7 | V8 wallpaper | V9 angka | V9 terbaik |
|---|---:|---:|---:|---:|---:|
| Stocks.csv | 67.924 | 8.428 | 238.185 | 53.930 | 52.526 |
| GPL-3 | 35.149 | 9.349 | 124.257 | 32.729 | 32.722 |
| china.jpg | 196.653 | 170.048 | 709.081 | 198.967 | 198.665 |
| Acak OS | 1.048.576 | 1.048.609 | 3.789.361 | 1.058.591 | 1.058.197 |
| Pola ABAC berulang | 786.432 | — | — | 62 | 62 |
| Pola dengan koreksi berkala | 786.432 | — | — | 1.373 | 124 |

**6 dari 6 sampel pulih identik.** Dua pola terakhir adalah kontrol sintetis V9, sehingga tidak mempunyai angka pembanding V7/V8 untuk input yang sama. Kontrol pertama berasal dari decoding `ABAC` yang diulang 262.144 kali. Kontrol kedua mengganti satu simbol menjadi Z setiap 4.093 posisi, mulai posisi 17, sebelum melakukan decoding. Kedua kontrol mempunyai aturan yang dibuat sejak awal; hasilnya tidak dapat digeneralisasi ke isi file acak.

Pada file acak, ukuran resep turun **72,07% dibanding V8 wallpaper**. Namun ukuran V9 itu tetap 9.621 byte atau 0,92% lebih besar dari file asli. CSV berkurang 22,67% dari ukuran asli dan lisensi berkurang 6,90%. JPEG membesar 1,02%. V7 masih lebih kecil daripada V9 pada seluruh empat sampel historis. Kamus font V8 berhasil untuk CSV (186.265 byte) dan GPL-3 (96.641 byte), serta menyisakan masing-masing satu byte pada foto dan data acak. V9 menghapus ketergantungan pada kamus file eksternal.

### Pembanding kompresor umum

| File | V9 terbaik | zlib level 9 | bz2 level 9 | lzma preset 6 |
|---|---:|---:|---:|---:|
| Stocks.csv | 52.526 | 27.123 | 24.306 | 24.084 |
| GPL-3 | 32.722 | 12.112 | 10.706 | 11.428 |
| china.jpg | 198.665 | 195.641 | 196.505 | 195.928 |
| Acak OS | 1.058.197 | 1.048.902 | 1.053.604 | 1.048.688 |
| Pola ABAC berulang | 62 | 789 | 48 | 248 |
| Pola dengan koreksi berkala | 124 | 1.229 | 78 | 272 |

Kompresor umum menerima target biner secara langsung; ukuran di atas memakai format standar masing-masing, tanpa menambahkan header DRT9. DRT9 menghitung header 42 byte termasuk SHA-256 target. Bz2 lebih kecil pada kedua kontrol sintetis. V9 menunjukkan bahwa pola posisi dapat sangat ringkas pada data terstruktur, tetapi belum mencapai efisiensi kompresor terbaik untuk sampel ini.

## Apa yang sebenarnya dicapai?

Alfabet Base64 sendiri tidak menyimpan struktur khusus file target. Penerima memang menempatkan simbol lokal berdasarkan angka, tetapi angka tersebut tetap harus membawa informasi yang cukup untuk mengetahui susunan objek. Apabila posisi acak, daftar gap dapat menjadi representasi alternatif dari seluruh informasi sumber. Base64 membatasi alfabet menjadi 64 simbol sekaligus menambah jumlah simbol; empat simbol penuh membawa informasi yang setara dengan tiga byte biner.

Dengan demikian V9 adalah eksperimen sintesis dari alfabet tetap, berbeda dari eksperimen V8 tentang kontribusi isi kamus eksternal. Hasil identik menguji pelaksanaan konstruksi, sedangkan ukuran serta struktur resep menguji efektivitasnya. Keberhasilan pada enam sampel tidak membuktikan bahwa semua file mempunyai rumus pendek atau bahwa informasi target dapat dihilangkan. Untuk program dan alfabet tetap, diperlukan resep yang berbeda untuk setiap target berbeda.

## Menjalankan

Gunakan Python 3.8+ dengan pustaka standar. Batas prototipe adalah 8 MiB per target. Biaya komputasi dan RAM meningkat dengan panjang target. Gunakan nama keluaran baru.

```bash
python3 drt_v9.py buat examples/pesan_v8.txt pesan.drt9
python3 drt_v9.py pulihkan pesan.drt9 hasil-v9.txt
cmp examples/pesan_v8.txt hasil-v9.txt
python3 drt_v9.py buat examples/pesan_v8.txt pesan-angka.drt9 --plain
python3 -m unittest discover -s tests -p 'test_drt_v9.py' -v
```

Pengukuran kontrol dapat dijalankan tanpa arsip. Untuk mengulangi sampel historis, program mengharapkan direktori dengan file `teks`, `lisensi`, `foto`, dan `acak` seperti arsip kamus_os_2. Sidik SHA-256 diperiksa terhadap `history.csv`. File asli pihak ketiga tidak diunggah dalam pembaruan ini.

```bash
python3 tools/benchmark_v9.py > kontrol-v9.csv
python3 tools/benchmark_v9.py --archive /path/to/kamus_os_2 --candidates kandidat.json > ulang-v9.csv
```

Pengujian dilakukan di satu mesin Linux dengan Python 3.12.16. Pengujian unit memeriksa kedua strategi, keenam tata letak dan empat pembungkus pada masukan terkontrol, termasuk sisa satu dan dua byte, urutan alfabet, gap, batas dekompresi, serta paket cacat. Pemeriksaan penerima terpisah berlaku untuk keenam hasil terbaik; versi angka juga diperiksa terhadap sumber pada pengirim. Belum dilakukan uji dua mesin fisik atau pengukuran penggunaan RAM yang sistematis.

## Format paket DRT9

Header terdiri dari penanda ASCII DRT9 (4 byte), panjang target (4 byte big-endian), ID tata letak (1 byte), ID pembungkus (1 byte), serta sidik SHA-256 target (32 byte). Aliran resep dimulai setelah header. ID tata letak menentukan apakah posisi dihitung langsung atau relatif ke slot yang masih kosong, serta apakah urutan alfabet atau masker perlu dicatat. Setiap kelompok posisi memuat jumlah, ID formula, panjang muatan angka, kemudian muatan angka. Pemulih menolak posisi bertabrakan, posisi di luar batas, slot kosong, padding nonkanonik, dan hasil yang tidak cocok dengan sidik target. Sidik tidak mengautentikasi pengirim.

Kode dan catatan V1–V8 dipertahankan tanpa perubahan. V9 memilih minimum di antara kandidat yang dicoba, bukan minimum matematis dari seluruh kemungkinan rumus.
