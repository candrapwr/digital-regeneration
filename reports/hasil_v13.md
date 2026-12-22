# DRT V13 · Penomoran blok dan transformasi

[Beranda](../README.md) · [English summary](../README.en.md#v13-results) · [88 hasil](v13.csv) · [Program](../drt_v13.py) · [Pengukuran](../tools/benchmark_v13.py)

**Apakah satu instruksi bisa membentuk beberapa blok acak berturut-turut?** Pada percobaan ini, instruksi terpanjang membentuk dua blok. Menyimpan aturan dan letaknya menambah biaya. Paket terkecil di setiap ukuran memakai satu nomor untuk setiap blok.

## Dari dua alamat menjadi satu nomor

Seperti pada [V10-D](hasil_v10d.md), kedua komputer menyusun tabel A dari font dan B dari wallpaper. Setiap blok memiliki empat simbol Base64. Penerima menjumlahkan dua blok per sel modulo 64. Bentuk 1×4 mengambil empat simbol sebaris. Bentuk 2×2 memakai dua baris bersebelahan dengan lebar matriks 96 simbol.

Satu blok bisa dihasilkan oleh banyak pasangan. Kedua pihak menyimpan pasangan dengan nomor A terkecil lalu nomor B terkecil untuk setiap hasil berbeda. Pasangan terpilih diurutkan menurut A lalu B dan diberi nomor mulai dari nol. Prosedur ini tidak menggunakan isi target. Penerima membangun ulang tabel yang sama dari kedua bahan.

Untuk setiap bentuk, 32.768 × 16.384 pasangan menghasilkan seluruh 16.777.216 kemungkinan blok. Satu nomor 24 bit cukup untuk menunjuk pasangan pembentuknya. Empat simbol Base64 juga memuat 24 bit. Dengan tabel lengkap, ini setara dengan mengganti kode tiap blok. Informasi tentang susunan file tetap berpindah melalui urutan nomor.

## Empat mode yang diuji

| Mode | Cara menyusun blok |
|---|---|
| 0 | Satu nomor 24 bit per blok |
| 1 | Kedua alamat bergerak satu langkah maju atau mundur secara independen |
| 2 | Gerakan seperti mode 1, ditambah hasil blok sebelumnya yang digeser melingkar satu sel ke kiri |
| 3 | Kedua keluarga aturan tersedia |

Di awal barisan, hasilnya selalu jumlah blok A dan B. Untuk langkah selanjutnya di mode 2, jika hasil sebelumnya adalah (a, b, c, d), program menambahkan (b, c, d, a) ke jumlah blok lokal, tetap modulo 64. Alamat tidak berputar. Ada empat arah gabungan untuk setiap keluarga aturan.

Pencari mencoba semua pasangan awal yang cocok. Pembuat paket mengambil kecocokan pertama yang diizinkan dalam urutan pemindaian dan melewati barisan yang tumpang tindih. Ini tidak menjamin biaya minimum global. Blok yang tidak masuk barisan tetap menggunakan nomor 24 bit. Jika suatu blok tidak tersedia di tabel, program berhenti. Tidak ada operasi penulisan literal target.

Header 107 byte memuat penanda D13T, bentuk, mode, flag, panjang target dan tiga SHA-256. Mode 1–3 menyimpan jumlah barisan, jarak dari akhir barisan sebelumnya, informasi panjang serta 29 bit pasangan awal dan 3 bit aturan. Kolom `spec` menghitung biaya instruksi tersebut di luar header. Kolom `covered` menghitung blok dalam barisan, termasuk blok awal. Kolom `bytes` menghitung paket lengkap. Kolom `v12_bytes` adalah paket V12 terbaik untuk sampel dan bentuk yang sama.

## Hasil

Untuk sampel 8 MiB dengan bentuk 1×4, file asli berukuran 8.388.608 byte. Pembanding V12 berukuran 8.854.329 byte.

| Mode | Barisan | Blok dalam barisan | Biaya instruksi | Paket lengkap |
|---|---:|---:|---:|---:|
| 0 | 0 | 0 | 0 B | 8.388.716 B |
| 1 | 24 | 48 | 169 B | 8.388.741 B |
| 2 | 19 | 38 | 133 B | 8.388.735 B |
| 3 | 43 | 86 | 294 B | 8.388.752 B |

Mode 3 mengganti 86 nomor senilai 258 byte dengan 294 byte instruksi. Biaya bersih naik 36 byte. Mode 0 pada bentuk 1×4 selalu memerlukan 107 + 3 × ⌈ukuran asli / 3⌉ byte. Untuk 8 MiB, tambahan 108 byte terdiri dari header dan satu byte akibat pembulatan. Selisih persentase yang mengecil saat ukuran file bertambah mengikuti rumus tersebut.

## Cara mengulang percobaan

Pengukuran memakai satu sampel acak OS baru untuk tiap ukuran. Dua bentuk dan empat mode memakai sampel yang sama dengan V12. Penguji menjalankan penerima pada proses Python terpisah per bentuk, lalu membandingkan setiap keluaran byte demi byte. Seluruh 88 hasil identik. Kedua proses berjalan pada satu mesin Linux. Ini belum menguji dua perangkat fisik.

Lingkungan yang dipakai adalah Python 3.12.16, NumPy 2.3.5, dan GCC 14.2 dengan C++20. Bahan A merupakan gabungan font 16 MiB dan B merupakan wallpaper PNG 4.112.986 byte dari [V8](hasil_v8.md). Sidik SHA-256 yang dipakai tercantum di bawah ini.

| Bahan | SHA-256 |
|---|---|
| A | `6cae428974d04a41b1ebec2bf9b372c6686e6fb062644730b518d15bb8fe5023` |
| B | `33a3249941dba959e7e768fd9ca4c6c81964a8304b688dab3abbafcf6f58b32a` |

```bash
python3 -m pip install numpy==2.3.5
python3 tools/benchmark_v13.py font.bin wallpaper.png --compare-v12 > hasil-v13.csv
```

Tanpa `--compare-v12`, kolom pembanding kosong. Secara default program menghasilkan 11 sampel dengan `os.urandom`. Opsi `--samples direktori` memakai kembali file acak yang dinamai sesuai ukuran dalam KiB, yaitu `1`, `4`, `16`, `64`, `128`, `256`, `512`, `1024`, `2048`, `4096`, dan `8192`. Sampel serta bahan pihak ketiga tidak disertakan. Hasil yang persis sama memerlukan input yang cocok dengan sidik dalam laporan dan CSV.

Biaya awal program, kedua bahan, memori dan waktu pembuatan indeks tidak masuk ukuran paket. Indeks pasangan pengirim sendiri membutuhkan sekitar 2 GiB RAM, di luar tabel tambahan. Tabel nomor ke pasangan pada penerima memerlukan 64 MiB saat lengkap. Bahan lain dapat memberi cakupan berbeda.
