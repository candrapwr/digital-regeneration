# DRT V11-B · Mencari rumus di antara pasangan alternatif

[Beranda](../README.md) · [English summary](../README.en.md#v11-b-results) · [Data](v11b.csv) · [Program](../drt_v11b.py) · [Pencari](../tools/v11b_search.cpp) · [Penguji](../tools/benchmark_v11b.py)

**Apakah banyak cara untuk membentuk satu blok membuat urutan blok berikutnya lebih mudah diprediksi?** Pada empat file historis, setiap blok mempunyai beberapa pilihan pasangan. Namun, untuk kedua bentuk blok yang dicoba, biaya menyimpan rumus sama atau lebih besar dari penghematan yang dihasilkan. Pada contoh yang sengaja dibuat mengikuti satu barisan, pencari berhasil menemukan kembali barisan itu.

## Satu rumus yang benar-benar ditemukan

Dua bahan sintetis masing-masing berukuran 24.576 byte dibuat dengan NumPy `default_rng` dan seed 1101 serta 1102. Pembuat contoh memilih blok 1×4 dari kedua tabel lokal. Ia bergerak maju satu nomor pada tabel A dan mundur satu nomor pada tabel B. Setiap langkah menghasilkan empat simbol Base64 melalui penjumlahan per sel modulo 64.

| Nomor blok | Alamat A | Alamat B |
|---:|---:|---:|
| 0 | 4.000 | 6.000 |
| 1 | 4.001 | 5.999 |
| 2 | 4.002 | 5.998 |
| 4.095 | 8.095 | 1.905 |

Pencari menerima isi target serta kedua tabel. Ia tidak menerima langkah dan alamat awal yang dipakai pembuat contoh. Sebanyak 4.018 dari 4.096 blok mempunyai lebih dari satu pasangan yang tepat. Pencari mengubah 3.820 pilihan dari pasangan pertama dan menemukan kembali **A(n) = 4.000 + n dan B(n) = 6.000 − n**, untuk n dari 0 sampai 4.095.

| Target sintetis 12.288 byte | Pilihan pasangan di seluruh posisi | Tanpa rumus | Rumus pada pasangan pertama | Rumus dengan alternatif | Terpanjang dengan alternatif |
|---|---:|---:|---:|---:|---:|
| Urutan asli | 20.220 | 13.855 B | 13.863 B | 119 B | 4.096 blok |
| Urutan diacak | 20.220 | 13.851 B | 13.851 B | 13.851 B | 0 blok |

Paket 119 byte terdiri atas header 107 byte dan tabel rumus 12 byte. Dalam kontrol kedua, penguji mengacak urutan kelompok tiga byte target dengan seed 1103. Pada 1×4, setiap kelompok tepat mewakili empat simbol. Frekuensi dan pilihan untuk tiap blok dipertahankan. Satu perubahan urutan itu menghilangkan seluruh barisan yang ditemukan. Target sintetis ini menguji kemampuan pencari mengenali pola yang sengaja ditanam. Kedua bahan dibuat terlebih dahulu dan tidak dihitung dalam biaya paket.

## Apa yang dibandingkan?

V11-B memakai [aturan V10-D](hasil_v10d.md) untuk bahan, penomoran blok, lebar 96 simbol, pengisi tepi, verifikasi dan penjumlahan. Hanya bentuk 2×2 dan 1×4 yang diuji karena keduanya memberi cakupan penuh di V10-D. Untuk setiap konfigurasi, ketiga paket memiliki header berukuran sama.

- **plain** memilih pasangan pertama menurut urutan alamat A lalu B. Tidak ada rumus. Untuk 16 konfigurasi historis, penguji mengembalikan penanda format empat byte ke `D10D` lalu mencocokkan SHA-256 seluruh paket dengan [catatan V10-D](v10d.csv). Ini memeriksa bahwa pembanding sama persis.
- **first** menerapkan rumus pada urutan pasangan pertama. Ini mengukur pola yang sudah ada tanpa kebebasan mengganti pasangan.
- **alt** mencoba pilihan lain untuk dua blok pertama sebuah barisan. Setiap dua pasangan menentukan langkah kedua alamat. Pencari menguji kelanjutannya hingga salah satu alamat keluar dari tabel atau blok yang dihasilkan berbeda. Langkah boleh negatif, positif atau nol. Hanya nilai sel yang dihitung modulo 64. Alamat tidak berputar.
- **best** memilih paket terkecil dari tiga kandidat di atas. Jika ukurannya seri, urutan prioritasnya adalah plain, first, lalu alt. Ini pilihan otomatis pada perintah `buat`.

Rumus memerlukan setidaknya tiga blok. Pada tiap posisi yang belum dipakai, pencari memilih barisan valid terpanjang, memutus seri menurut urutan pasangan, lalu melanjutkan setelah barisan itu. Jika tidak ada barisan, satu pasang alamat biasa disimpan. Pendekatan serakah ini bisa melewatkan kombinasi interval bertumpang tindih yang lebih hemat. Memeriksa semua pasangan yang cocok pada suatu posisi tidak menjamin ukuran paket global minimum.

Resep tidak memiliki operasi untuk memasukkan literal target. Bila tidak semua blok memiliki pasangan, tidak ada resep yang diterbitkan. Penerima memperluas setiap barisan menjadi alamat, membentuk setiap blok dari dua tabel lokal dan memeriksa panjang, pengisi serta SHA-256. Seluruh paket tetap menyampaikan informasi tentang target melalui pilihan alamat.

## Empat file historis dengan font dan wallpaper asli

Ukuran adalah byte seluruh paket. Dua kolom terakhir memisahkan semua blok dalam rumus dari blok yang setidaknya satu alamatnya bergerak. Selisihnya merupakan pengulangan pasangan yang sama.

| File | Bentuk | plain | first | alt | Blok dalam rumus alt | Blok dengan alamat bergerak |
|---|---|---:|---:|---:|---:|---:|
| Stocks.csv | 2×2 | 70.163 | 70.163 | 70.163 | 0 | 0 |
| GPL-3 | 2×2 | 39.267 | 39.267 | 39.267 | 0 | 0 |
| china.jpg | 2×2 | 219.615 | 219.617 | 219.620 | 44 | 3 |
| Acak OS | 2×2 | 1.169.799 | 1.169.799 | 1.169.819 | 9 | 9 |
| Stocks.csv | 1×4 | 55.837 | 56.500 | 56.447 | 288 | 3 |
| GPL-3 | 1×4 | 28.331 | 28.370 | 28.370 | 39 | 0 |
| china.jpg | 1×4 | 219.227 | 219.247 | 219.247 | 115 | 0 |
| Acak OS | 1×4 | 1.169.811 | 1.169.811 | 1.169.827 | 15 | 15 |

Pada foto 1×4, seluruh 115 blok dalam rumus berasal dari pengulangan pasangan tetap. Pada CSV 1×4, kebebasan mengganti pasangan menurunkan paket 53 byte terhadap first. Namun, alt tetap 610 byte lebih besar dari plain. Pemadatan deret alamat pada plain juga dapat memanfaatkan pengulangan.

**Data acak 1 MiB, bentuk 1×4.** Sebanyak 349.526 posisi memiliki total 11.186.519 pilihan, sekitar 32 per posisi. Pencari menemukan lima barisan baru yang masing-masing mencakup tiga blok. Hanya 15 dari 349.526 blok mengikuti rumus, sekitar 0,0043%. Menyimpan rumus dan memadatkan ulang alamat sisanya menambah 16 byte. Pada 2×2 ada tiga barisan baru sepanjang tiga blok, dengan biaya tambahan 20 byte.

## Kontrol dengan simbol kedua bahan diacak

Target historis tetap sama. Simbol Base64 bahan diacak sebelum pembentukan tabel, memakai seed V10-D yang sama. Pengirim mencari paket baru dan penerima mengulangi pengacakan tersebut. Ini berbeda dari kontrol sintetis yang mengacak urutan target.

| File | Bentuk | plain | first | alt | Blok dalam rumus alt | Blok dengan alamat bergerak |
|---|---|---:|---:|---:|---:|---:|
| Stocks.csv | 2×2 | 71.291 | 71.291 | 71.291 | 0 | 0 |
| GPL-3 | 2×2 | 39.387 | 39.387 | 39.403 | 3 | 3 |
| china.jpg | 2×2 | 219.655 | 219.673 | 219.677 | 44 | 3 |
| Acak OS | 2×2 | 1.169.951 | 1.169.951 | 1.169.975 | 15 | 15 |
| Stocks.csv | 1×4 | 59.456 | 60.011 | 60.081 | 288 | 3 |
| GPL-3 | 1×4 | 29.087 | 29.230 | 29.230 | 39 | 0 |
| china.jpg | 1×4 | 219.191 | 219.235 | 219.235 | 115 | 0 |
| Acak OS | 1×4 | 1.169.739 | 1.169.739 | 1.169.751 | 6 | 6 |

Semua 16 konfigurasi historis memilih plain. Pengujian hanya memakai satu pengacakan bahan dan empat file yang telah dikenal. Hasil ini berlaku pada aturan langkah tetap bersama, batas tabel, urutan penomoran dan strategi pemilihan yang digunakan. Pengujian berikutnya dapat membolehkan satu alamat saja mengikuti aturan, sambil menghitung penuh biaya alamat kedua pada target baru.

## Format dan pemeriksaan

Header D11B memakai struktur V10-D dengan bit atas penanda codec untuk menandai keberadaan rumus. Jika ada, tabel menyimpan banyaknya rumus, jarak dari akhir rumus sebelumnya, panjang beserta penanda langkah dan pasangan pertama. Untuk barisan bergerak, tabel juga menyimpan pasangan kedua. Jumlah, jarak dan panjang memakai bilangan bulat dengan panjang variabel. Tiap pasangan dalam tabel menggunakan empat byte. Alamat di luar barisan memakai format V10-D terkecil antara pengemasan 29 bit dan pemadatan dua deret alamat dengan zlib, bzip2 atau LZMA.

[CSV](v11b.csv) memuat 18 baris. Kolom `multiple` menghitung posisi dengan lebih dari satu pilihan. `pair_count` menjumlahkan banyaknya pilihan per posisi, termasuk kemunculan berulang. `runs`, `run_tiles`, `longest`, `moving_tiles` dan `changed` berturut-turut menghitung banyaknya rumus, blok dalam rumus, panjang terpanjang, blok dengan alamat bergerak dan blok yang berganti pasangan terhadap plain. Awalan first atau alt menunjukkan kandidat. `alt_minus_plain` bernilai positif bila rumus memperbesar paket.

Setiap baris memeriksa tiga paket. Seluruh **54 pemulihan** menghasilkan isi identik byte demi byte. Penguji menjalankan proses penerima baru untuk tiap paket di direktori sementara berisi paket dan kedua bahan. Program penerima tidak menerima target. Pengujian menggunakan satu mesin Linux tanpa isolasi sistem operasi. Reproduksi pada dua perangkat fisik masih perlu diuji.

## Menjalankan kembali

Lihat [demo mandiri](../README.md#menjalankan-drt-v11-b). Gunakan Python 3.12.16, NumPy 2.3.5 dan kompiler C++17 yang dapat dipanggil dengan `c++` (pengujian menggunakan GCC 14.2). Pencari dikompilasi di sisi pengirim saja. Batas ukuran target 8 MiB dan tiap bahan 64 MiB. Pencarian dapat membutuhkan banyak memori karena menyimpan semua pasangan untuk setiap blok unik yang diminta. Satu batch dibatasi 4 juta blok.

```bash
python3 -m unittest discover -s tests -p 'test_drt_v11b.py' -v
python3 tools/benchmark_v11b.py > kontrol.csv
python3 tools/benchmark_v11b.py --archive /path/arsip --wallpaper /path/wallpaper.png > hasil.csv
```

Perintah terakhir membutuhkan [arsip historis V10-D](hasil_v10d.md#menjalankan-kembali) yang tidak disertakan. Untuk target sendiri, dua bahan harus berbeda dan tersedia persis sama di penerima. Gunakan jalur keluaran baru. Ganti bentuk dengan `2x2` untuk membandingkan. Opsi `--shuffle` mengaktifkan kontrol bahan. Perintah audit mencatat setiap rumus dengan posisi mulai dari nol pada urutan blok aktif dan diakhiri ringkasan hasil.

```bash
python3 drt_v11b.py buat target.bin font.bin wallpaper.png resep.d11b --shape 1x4 --mode best
python3 drt_v11b.py audit resep.d11b font.bin wallpaper.png
python3 drt_v11b.py pulihkan resep.d11b font.bin wallpaper.png hasil.bin
cmp target.bin hasil.bin
```
