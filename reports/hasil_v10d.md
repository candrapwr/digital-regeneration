# DRT V10-D · Membentuk satu blok dari dua bahan lokal

[Beranda](../README.md) · [English summary](../README.en.md#v10-d-results) · [48 baris hasil](v10d.csv) · [Program](../drt_v10d.py) · [Penguji](../tools/benchmark_v10d.py)

**Bisakah font dan wallpaper bersama-sama membentuk sebuah foto?** Pada foto uji ini, bisa. Penerima memakai satu blok dari setiap bahan, menjumlahkannya, lalu menempatkan hasilnya di posisi yang ditentukan urutan resep. Foto yang dihasilkan identik hingga setiap byte. Pada blok 2×2, resep foto memerlukan 219.615 byte untuk membentuk foto 196.653 byte.

Ada dua pertanyaan yang perlu dipisahkan. Apakah penerima benar-benar memakai kedua file? Ya, nilai kedua blok masuk ke perhitungan. Apakah struktur asli font dan wallpaper memberikan keuntungan khusus? Mengacak simbol keduanya dan mencari resep baru tetap menghasilkan cakupan penuh pada blok empat simbol. Bukti yang ada belum cukup untuk menyimpulkan bahwa struktur kedua file itu diperlukan.

## Satu instruksi secara konkret

Program menyatakan simbol Base64 sebagai angka 0 sampai 63. Bayangkan dua blok 3×3 pada contoh buatan yang bisa dijalankan dari README. Alamat pertama adalah 0 di tabel A, alamat kedua 1 di tabel B. Tiap sel dijumlahkan dan diambil sisanya setelah dibagi 64.

| Baris | Blok A nomor 0 | Blok B nomor 1 | Blok hasil |
|---|---|---|---|
| Atas | 0, 0, 4 | 61, 63, 15 | 61, 63, 19 |
| Tengah | 18, 4, 37 | 53, 45, 11 | 7, 49, 48 |
| Bawah | 36, 9, 6 | 45, 27, 6 | 17, 36, 12 |

Pada sel kiri tengah, 18 + 53 = 71 dan 71 − 64 = 7. Dengan dua alamat, penerima membentuk sembilan angka. Kedua blok sumber harus memiliki setidaknya satu sel bernilai selain nol. Sebuah sel boleh bernilai nol, sehingga kontribusi kedua bahan dinilai per blok.

Contoh ini mengulang pasangan tersebut 1.024 kali. Resep 134 byte menghasilkan 6.912 byte. Angka kecil ini berasal dari pengulangan yang sengaja dibuat. Saat penguji mengubah satu simbol Base64, satu blok kehilangan pasangan. Cakupan turun menjadi 9.207 dari 9.216 simbol dan program menolak membuat paket. Ini menguji perilaku saat ada celah.

## Hasil pada empat file historis

Setiap angka resep menghitung seluruh paket, termasuk header 107 byte. Kolom V8 dan V9 berasal dari [data historis](v9.csv). Semua resep pada tabel ini menghasilkan file identik. Kedua tabel lokal dan program diasumsikan tersedia atau dapat dibangun di penerima. Biaya awal penyediaannya tidak termasuk.

| Target | Asli | V8 wallpaper | V9 | V10-D 2×2 | V10-D 1×4 | 2×2 diacak | 1×4 diacak |
|---|---:|---:|---:|---:|---:|---:|---:|
| Stocks.csv | 67.924 | 238.185 | 52.526 | 70.163 | 55.837 | 71.291 | 59.456 |
| GPL-3 | 35.149 | 124.257 | 32.722 | 39.267 | 28.331 | 39.387 | 29.087 |
| china.jpg | 196.653 | 709.081 | 198.665 | 219.615 | 219.227 | 219.655 | 219.191 |
| Acak OS | 1.048.576 | 3.789.361 | 1.058.197 | 1.169.799 | 1.169.811 | 1.169.951 | 1.169.739 |

**Apa pengaruh dua dimensi?** Blok 1×4 mengambil empat simbol sebaris. Blok 2×2 mengambil dua simbol pada dua baris berdekatan. Keduanya memakai batas jumlah pasangan dan format alamat yang sama. Pada CSV dan GPL-3, resep sebaris lebih kecil masing-masing 14.326 dan 10.936 byte. Untuk foto selisihnya hanya 388 byte. Pada data acak, 2×2 lebih kecil 12 byte. Empat file ini belum mendukung keunggulan umum 2×2. Lebar 96 merupakan pilihan eksperimen. Baris tersebut tidak mengikuti batas piksel foto atau baris asli CSV.

Pada GPL-3, 1×4 menghemat 4.391 byte terhadap V9. Itu satu-satunya sampel historis yang mengungguli V9 dengan bahan asli. Pada CSV, 1×4 lebih kecil dari ukuran asli, tetapi masih lebih besar dari V9. Pemadatan aliran alamat ikut berperan dalam hasil ini. Tanpa pemadatan tambahan, paket 1×4 GPL-3 memerlukan 42.582 byte. Pengujian ini tidak menunjukkan keunggulan atas kompresor umum yang dicatat pada [hasil V9](hasil_v9.md).

### Kontribusi bahan dan pengaruh panjang blok

Cakupan menghitung simbol Base64 target pada blok yang cocok seluruhnya, dibagi jumlah simbol target tanpa tanda pengisi. Satu simbol yang tidak cocok menggagalkan seluruh blok. Kolom A dan B menghitung kecocokan langsung dengan satu blok di tabel tersebut. Penjumlahan A+B tersedia untuk semua pasangan.

| Target | A saja 2×2 | B saja 2×2 | A+B 2×2 | A+B 2×3 | A+B 2×3 diacak | A+B 3×3 |
|---|---:|---:|---:|---:|---:|---:|
| Stocks.csv | 4,6596% | 0,0353% | 100% | 0,8215% | 0,8016% | 0% |
| GPL-3 | 0,6103% | 0,0597% | 100% | 0,7041% | 0,8578% | 0% |
| china.jpg | 0,3699% | 0,0778% | 100% | 0,7792% | 0,7940% | 0% |
| Acak OS | 0,1967% | 0,0907% | 100% | 0,7476% | 0,7682% | 0% |

Dengan pengacakan, 3×3 juga menghasilkan nol kecocokan pada keempat file. Tak ada resep 2×3 atau 3×3 untuk keempat file, termasuk ketika bahan diacak. Pengacakan dilakukan sebelum membentuk tabel, dengan satu pasangan seed. Penerima menjalankan pengacakan yang sama. Hasil perbandingan ini belum mengukur variasi antar-seed.

A menyediakan 32.768 blok berbeda dan B menyediakan 16.384. Jika dipasangkan, ada hingga **536.870.912 pilihan**. Kontrol satu sumber memiliki jauh lebih sedikit pilihan. Selisih cakupan dengan satu sumber tidak cukup untuk membuktikan bahwa jenis file tertentu istimewa.

- Empat simbol memiliki 2²⁴ kemungkinan. Anggaran 2²⁹ pasangan setara dengan rata-rata 32 pasangan per kemungkinan jika dihitung di seluruh ruang pola. Beberapa pola bisa memiliki sangat banyak pasangan, sebagian mungkin tidak punya pasangan sama sekali.
- Enam simbol memiliki 2³⁶ kemungkinan. Bahkan jika setiap pasangan memberi hasil berbeda, tabel hanya dapat menjangkau paling banyak 0,78125% dari **seluruh pola yang mungkin**. Sebuah file bisa melebihi persentase ini jika lebih sering memakai pola yang tersedia.
- Sembilan simbol memiliki 2⁵⁴ kemungkinan. Batas proporsi pola turun menjadi 1 dari 33.554.432. Contoh sintetis tetap berhasil karena sengaja mengulang satu pola yang tersedia.

Satu alamat gabungan memerlukan 29 bit sebelum pemadatan untuk menghasilkan empat simbol yang memuat hingga 24 bit. Pilihan alamat masih bertindak sebagai kode untuk isi target. Menemukan pasangan untuk seluruh data acak pada percobaan ini tidak menjamin ada resep pendek untuk setiap file.

## Protokol dan batasan

1. Kedua pihak memakai bahan A dan B dengan isi serta urutan yang sama. A adalah gabungan font 16 MiB dan B adalah PNG wallpaper 4.112.986 byte dari [percobaan V8](hasil_v8.md). Keempat target diperiksa terhadap sidik SHA-256 V9. File sudah dikenal saat desain dipilih, sehingga uji ini eksploratif. Font dapat memuat teks lisensi. Tidak ada sampel historis atau file pihak ketiga yang ditambahkan ke repositori.
2. Ubah setiap bahan dan target secara terpisah ke Base64 tanpa tanda `=`. Gunakan indeks alfabet standar, 96 kolom per baris dan blok tanpa tumpang tindih. Mode kontrol mengacak simbol bahan saja dengan NumPy PCG64, seed 7103 dan 7109. Baca pita baris lengkap dari kiri ke kanan, atas ke bawah. Buang blok nol dan duplikat pada bahan. Simpan blok berbeda pertama hingga batas tabel masing-masing.
3. Tambahkan sel nol di tepi akhir target. Abaikan blok yang seluruhnya pengisi. Blok sebagian tetap harus cocok dengan sel pengisinya. Cari pasangan pertama menurut urutan indeks A lalu B. Pencarian memeriksa kunci lengkap setelah penyaringan. Pencarian berhenti bila semua pola ditemukan atau seluruh pasangan telah diperiksa. Tidak ada literal, koreksi atau pergantian bentuk blok otomatis.
4. Header menyimpan penanda D10D, bentuk, mode pengacakan, cara menyimpan alamat, panjang asli dan tiga SHA-256. Sidik target dipakai untuk verifikasi setelah konstruksi. Isi berikutnya hanya pasangan alamat. Pilih ukuran terkecil antara 29 bit per pasangan dan dua deret indeks 16 bit yang dipadatkan dengan zlib, bzip2 atau LZMA. Kolom `packed_bytes` mencatat ukuran paket 29 bit, `recipe_bytes` mencatat ukuran paket terpilih. Program membatasi target hingga 8 MiB dan tiap bahan hingga 64 MiB.
5. Pengirim memverifikasi hasil. Untuk setiap resep yang berhasil, penguji juga menjalankan proses Python baru di direktori sementara berisi kedua bahan dan paket. Proses penerima tidak mendapat argumen target. Penguji membandingkan keluarannya byte demi byte dengan target. Keduanya berjalan pada satu mesin Linux, tanpa isolasi sistem operasi. Uji lintas perangkat fisik masih terbuka.

## Menjalankan kembali

Gunakan [demo mandiri](../README.md#menjalankan-drt-v10-d) untuk membuat contoh dari nol. Lingkungan pengukuran menggunakan Python 3.12.16 dan NumPy 2.3.5. Untuk pengujian mandiri dan pengukuran dua kontrol, jalankan dari akar repositori.

```bash
python3 -m unittest discover -s tests -p 'test_drt_v10d.py' -v
python3 tools/benchmark_v10d.py > kontrol.csv
```

Untuk mereproduksi seluruh CSV diperlukan salinan yang cocok dengan sidik pada [CSV](v10d.csv). Direktori arsip harus memuat `A/kamus.bin`, `teks`, `lisensi`, `foto`, dan `acak`. Arsip tidak disertakan. Pengukuran menyertakan 6 target × 4 bentuk × 2 susunan. Kolom kosong berarti tidak ada resep untuk diperiksa.

```bash
python3 tools/benchmark_v10d.py --archive /path/arsip --wallpaper /path/wallpaper.png > hasil.csv
```

Untuk file milik sendiri, gunakan nama keluaran yang belum ada. Pilihan bentuk adalah `1x4`, `2x2`, `2x3`, dan `3x3`. Tambahkan `--shuffle` pada `buat` untuk kontrol. Kode keluar 2 menandakan ada celah, 1 menandakan kesalahan dan 0 menandakan keberhasilan. Perintah audit mencetak satu baris JSON per blok aktif diikuti ringkasan.

```bash
python3 drt_v10d.py buat target.bin font.bin wallpaper.png resep.d10d --shape 1x4
python3 drt_v10d.py pulihkan resep.d10d font.bin wallpaper.png hasil.bin
cmp target.bin hasil.bin
python3 drt_v10d.py audit resep.d10d font.bin wallpaper.png > audit.jsonl
```
