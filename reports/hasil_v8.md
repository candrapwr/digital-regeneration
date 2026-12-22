# DRT V8 · Regenerasi dari potongan kamus lokal

[Beranda](../README.md) · [English summary](../README.en.md#v8-results) · [48 baris data](v8.csv) · [Program](../drt_v8.py) · [Prosedur](../tools/benchmark_v8.py)

**Pertanyaan.** Bisakah komputer B membangun file yang belum pernah ia miliki jika resep hanya boleh menunjuk dan mengulang rentang dalam kamus lokal? Dalam percobaan ini, jawabannya bergantung pada isi kamus dan panjang minimum rentang. Pada batas 2 byte, B memulihkan keempat sampel menggunakan satu wallpaper. Pada batas 4 dan 8 byte, tidak ada satu pun dari empat sampel yang pulih utuh dengan kedua kamus yang dicoba.

## Cara membaca percobaan

Pengirim dan penerima memakai program yang sama dan salinan kamus yang identik. Satu instruksi menentukan posisi awal dalam kamus, panjang rentang, dan jumlah salinan berurutan. Rentang yang sama boleh digunakan berkali-kali. Tidak ada instruksi yang menulis nilai dari resep langsung ke hasil. Seluruh byte keluaran dibaca dari kamus. Program bekerja pada byte mentah tanpa tahap Base64.

**Cakupan** dihitung dari jumlah maksimum byte target yang bisa dibentuk oleh rentang yang tidak bertumpang tindih di sisi target, dibagi panjang target. Setiap posisi terhitung paling banyak satu kali. Satu posisi kosong menggagalkan pembuatan paket. Saat seluruh posisi tercakup, pengirim memeriksa hasil dekode terhadap target. Proses Python lain di direktori sementara menerima skrip, resep, dan kamus. Program penguji membandingkan keluarannya dengan target byte demi byte. Keduanya berjalan di satu mesin Linux dengan Python 3.12.16. Pemisahan direktori ini tidak memberikan isolasi sistem operasi.

## Hasil empat sampel historis

Nilai dalam tiga kolom tengah menunjukkan jumlah byte yang berhasil dicakup. Kolom resep menghitung seluruh paket termasuk header dan checksum. Tanda — berarti tidak ada paket yang diterbitkan. Setiap resep dalam tabel menghasilkan file identik di proses penerima.

| Kamus | Target | Panjang | k = 2 | k = 4 | k = 8 | Ukuran resep k = 2 |
|---|---|---:|---:|---:|---:|---:|
| Font | Stocks.csv | 67.924 | 67.924 | 28.448 | 9 | 186.265 |
| Font | GPL-3 | 35.149 | 35.149 | 26.780 | 7.927 | 96.641 |
| Font | china.jpg | 196.653 | 196.652 | 2.501 | 544 | — |
| Font | Acak OS | 1.048.576 | 1.048.575 | 3.383 | 0 | — |
| Wallpaper | Stocks.csv | 67.924 | 67.924 | 366 | 0 | 238.185 |
| Wallpaper | GPL-3 | 35.149 | 35.149 | 100 | 0 | 124.257 |
| Wallpaper | china.jpg | 196.653 | 196.653 | 1.159 | 0 | 709.081 |
| Wallpaper | Acak OS | 1.048.576 | 1.048.576 | 3.914 | 0 | 3.789.361 |

Ada **6 keberhasilan dari 24 kombinasi** empat target, dua kamus dan tiga nilai k. Seluruhnya pada k = 2. Setiap paket yang berhasil pada sampel historis berukuran lebih besar dari target. Biaya penyediaan kamus dan program tidak termasuk karena keduanya diasumsikan telah tersedia di B.

### Mengapa wallpaper bisa membentuk data acak?

Kamus font 16 MiB memuat **65.517 dari 65.536** kemungkinan pasangan byte. Wallpaper PNG 4.112.986 byte memuat **semua 65.536 pasangan**. Penghitungan memakai setiap dua byte yang bersebelahan, bergeser satu posisi setiap kali. JPEG dan data acak dengan kamus font masing-masing menyisakan satu posisi pada solusi terbaik. Ini tidak berarti byte tersebut sama sekali tidak ada di kamus.

Dengan semua pasangan tersedia, setiap target berukuran genap bisa dibagi menjadi pasangan lalu dirujuk satu per satu pada k = 2. Untuk panjang ganjil diperlukan setidaknya satu potongan ganjil yang cocok. Keempat target di atas berhasil pada wallpaper, termasuk dua yang panjangnya ganjil. Pada sampel acak 1 MiB, penerima menjalankan **473.661 instruksi**. Ukuran paket menjadi **3,61 kali** panjang target.

Kasus ini menunjukkan kelemahan k = 2. Saat seluruh pasangan tersedia, alamat dapat berfungsi layaknya kode pengganti untuk dua byte sekaligus. Syarat asal byte terpenuhi secara operasional, tetapi pemetaan masih membawa informasi yang menentukan isi target. Klaim bahwa sistem menemukan rumus pendek untuk data acak tidak didukung hasil ini. Kenaikan k berdampak besar. Pada k = 4, cakupan data acak dengan wallpaper turun menjadi 0,373268%.

### Bahan dan batas kesimpulan

- Empat file dan kamus font berasal dari arsip V7. Penguji memeriksa sidik SHA-256 terhadap [catatan historis](history.csv). Font pernah menyumbang teks lisensi, sehingga kemiripan sebagian dengan GPL-3 mungkin terjadi.
- Wallpaper telah tersedia di sistem. Kamus kedua ini dipilih setelah melihat cakupan pasangan kamus font dan hasil awal. Pemilihannya bersifat eksploratif. Tidak ada isi target yang ditambahkan ke kamus. Percobaan berikutnya perlu menetapkan kamus sebelum memilih target baru agar pengaruh pemilihan kamus bisa diukur.
- Baris k = 1 mengukur ketersediaan nilai byte sebagai kontrol. V8 tidak menerbitkan resep k = 1. Kolom kosong pada CSV berarti pengukuran tersebut tidak berlaku. Kode sampel dengan akhiran `_png` memakai wallpaper.
- Hanya file yang cocok dengan sidik pada CSV dapat mereproduksi angka historis secara tepat. Data acak baru dan wallpaper versi lain dapat menghasilkan angka berbeda. File pihak ketiga dan target historis tidak disertakan dalam perubahan ini.

## Kontrol yang tersedia di repositori

| Kontrol | Hasil yang diamati |
|---|---|
| Buku masak | 30 dari 30 byte pada k = 2, lima instruksi, resep 113 byte. Pada k = 4 tercakup 28 byte dan pada k = 8 tercakup 18 byte. |
| Pola berulang | Rentang delapan byte diulang 512 kali. Satu instruksi menghasilkan 4.096 byte dari paket 81 byte untuk ketiga k. |
| Satu karakter hilang | Hanya 16 dari 17 byte dapat dibentuk untuk ketiga k. Tidak ada paket. |
| Rentang bertumpang tindih | Kamus memuat `abcdefgh` dan `bcdefghi` secara terpisah. Keduanya bersama menyentuh semua posisi `abcdefghi`. Pada k = 8 hanya 8 dari 9 byte yang dapat disusun tanpa tumpang tindih. |

### Menjalankan ulang

Dari direktori utama, jalankan pengujian unit dan empat kontrol mandiri dengan pustaka standar Python.

```bash
python3 -m unittest discover -s tests -v
python3 tools/benchmark_v8.py > kontrol-v8.csv
```

Untuk pengukuran historis lengkap, arahkan `--archive` ke folder yang memuat `A/kamus.bin`, `teks`, `lisensi`, `foto`, dan `acak`. Opsi kedua menunjuk file PNG yang dipakai sebagai kamus tambahan. Penguji mencetak ukuran, jumlah pasangan unik, dan sidik setiap kamus ke stderr.

```bash
python3 tools/benchmark_v8.py --archive /path/to/kamus_os_2 \
  --wallpaper /usr/share/wallpapers/Next/contents/images/5120x2880.png > ulang-v8.csv
cmp reports/v8.csv ulang-v8.csv
```

Pengujian unit mencakup pemeriksaan terhadap pencarian menyeluruh untuk 3.969 pasangan string biner pendek dan 450 kasus deterministik tambahan, pilihan rentang yang membuat strategi rakus gagal, pengulangan panjang, kamus salah, paket cacat, dan perilaku CLI. Kedelapan metode uji lulus.

## Cara mencari cakupan maksimum

1. Untuk tiap posisi target, cari rentang cocok sepanjang k sampai 2k − 1 byte. Rentang yang lebih panjang dapat dipecah menjadi potongan legal sepanjang k dan satu sisa sepanjang k sampai 2k − 1. Karena rentang boleh dipakai ulang, pemecahan ini mempertahankan cakupan.
2. Hitung solusi terbaik dari akhir target ke awal. Di posisi i, bandingkan melewatkan satu byte dengan mengambil setiap panjang cocok L lalu menambahkan cakupan terbaik mulai di i + L. Simpan pilihan terbaik. Langkah melewati byte hanya untuk mengukur kekurangan.
3. Jika cakupan lengkap, gabungkan rentang yang bersebelahan di kamus dan ringkas rujukan identik berurutan. Hasil mengoptimalkan cakupan. Jumlah instruksi dan ukuran paket masih dapat dioptimalkan lebih lanjut.

## Format DRT8

Semua bilangan bulat tidak bertanda dan berurutan big-endian. Alamat dihitung dari nol.

| Bagian | Ukuran | Isi |
|---|---:|---|
| Header | 41 byte | Penanda ASCII `DRT8`, k (1 byte), panjang hasil (4 byte), SHA-256 kamus (32 byte) |
| Instruksi | 8 byte per entri | Alamat (4 byte), panjang ≥ k (2 byte), jumlah salinan ≥ 1 (2 byte) |
| Pemeriksaan | 32 byte | SHA-256 dari header dan seluruh instruksi |

Penerima memeriksa panjang paket, checksum, kamus, nilai k, rentang dan panjang keluaran. Checksum hanya mendeteksi kerusakan dan tidak mengautentikasi pengirim. `audit --trace` menampilkan jejak setiap rujukan. Pembuktian bahwa suatu kamus dipilih secara independen memerlukan catatan eksperimen tersendiri. Gunakan kamus yang memang boleh dibaca oleh penerima.

Batas prototipe adalah 8 MiB per target dan 128 MiB per kamus. Pengindeksan dapat menggunakan RAM berlipat dari ukuran masukan, terutama ketika sebagian besar rentang target berbeda. File kosong menghasilkan paket tanpa instruksi. Target tidak kosong yang lebih pendek dari k tidak dapat dibentuk.
