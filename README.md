# Digital Regeneration Theory (DRT)

**Teori Regenerasi Digital** · Prototipe penelitian · Peta Base64 V7

**Bahasa Indonesia** · [English](README.en.md) · [Riwayat penelitian](docs/RIWAYAT.md) · [Data hasil](reports/history.csv)

> Kalau komputer tujuan sudah punya bahan yang dibutuhkan, seberapa sedikit informasi yang perlu dikirim untuk membangun kembali file yang sama persis?

DRT adalah nama kerja penelitian ini. Inspirasinya datang dari regenerasi sel dalam fiksi ilmiah. Bahan yang tersedia di kedua komputer bisa berupa skrip yang sama, versi lama sebuah dokumen, atau kumpulan file sistem. Pengirim mencari cara menjelaskan susunan target. Penerima membaca resep dan membangun kembali isinya secara lokal.

Syarat utamanya adalah **isi file identik byte demi byte**. Ukuran kiriman adalah ukuran keberhasilan kedua. Sebuah resep bisa memulihkan file dengan tepat sekaligus lebih mahal untuk dikirim daripada file asli.

## Sampai mana penelitian ini?

**V7 sudah berfungsi sebagai prototipe lokal.** Pengirim dan penerima disimulasikan dalam proses dan direktori terpisah pada satu komputer Linux. Pengguna memindahkan paket sendiri. Transfer jaringan, nama file, waktu modifikasi, izin akses, dan metadata sistem berkas berada di luar lingkup prototipe ini.

| Sampel | Asli | Peta V6 | Peta V7 | Hasil V7 |
|---|---:|---:|---:|---|
| Stocks.csv | 67.924 | 37.519 | **8.428** | Hemat 87,59% |
| Teks GPL-3 | 35.149 | 21.397 | **9.349** | Hemat 73,40% |
| china.jpg | 196.653 | 196.278 | **170.048** | Hemat 13,53% |
| Acak dari OS | 1.048.576 | 1.048.613 | **1.048.609** | Bertambah 33 byte |

Angka dalam byte berasal dari [laporan V7](reports/hasil_peta_v7.md). Paket mencakup header, instruksi, parameter, koreksi, dan data literal. Kamus font 16 MiB dan program diasumsikan sudah ada di kedua sisi. Keempat hasil pada pengujian awal pulih identik.

**Apa yang benar-benar dibantu kamus?** Pada teks GPL-3, memakai contoh teks dari kamus menurunkan ukuran dari 9.707 menjadi 9.349 byte dengan konfigurasi lain yang sama. Selisihnya 358 byte. Beberapa font mengandung teks lisensi serupa. Untuk CSV dan JPEG, penghematan terbesar berasal dari pola angka dan struktur JPEG. Belum ada bukti bahwa kamus yang sepenuhnya tak berkaitan memberi penghematan konsisten pada data acak.

## Mulai dengan contoh yang tersedia

Gunakan Python 3.8 atau lebih baru dengan modul standar `zlib`, `bz2`, dan `lzma`. NumPy opsional mempercepat pencarian pada kamus besar. Jalankan dari direktori utama repositori.

```bash
python3 peta_base64_v7.py pulihkan examples/contoh_lisensi.p64 peta_base64_v7.py hasil.txt
```

Skrip V7 juga berfungsi sebagai kamus. Paket contoh **9.705 byte** menghasilkan teks GNU GPL versi 3 sepanjang **35.149 byte**. Angkanya berbeda dari tabel karena kamusnya berbeda. Pertahankan isi skrip, termasuk akhir barisnya. Nama keluaran harus baru.

Contoh kedua memakai mesin Resep64. Resep sepanjang **19 byte** menjelaskan pola diagonal sintetis berukuran 1 MiB. Angka ini berlaku untuk pola tersebut saja.

```bash
python3 legacy/resep64_v3.py pulihkan examples/diagonal.r64 diagonal.bin
```

Buka [ilustrasi posisi Base64](examples/posisi-base64.html) di peramban lokal untuk melihat 70 kemungkinan susunan empat A dan empat B.

## Mengirim file sendiri

**Di komputer A**, ganti `data.csv` dengan file yang akan dikirim. Berikan file biner asli. Jalur pemetaan melakukan konversi Base64 secara internal.

```bash
python3 peta_base64_v7.py buat data.csv peta_base64_v7.py kirim.p64 --hanya-hemat
```

Jika paket dibuat, pindahkan `kirim.p64` ke komputer B. Jika program melewati penulisan karena ukuran, kirim file asli. Pilih nama paket yang belum ada.

**Di komputer B**, gunakan salinan skrip yang identik.

```bash
python3 peta_base64_v7.py pulihkan kirim.p64 peta_base64_v7.py hasil.csv
```

Kamus dapat diganti dengan file lain. Jika kedua sisi memiliki `lama.csv`, gunakan file itu sebagai argumen kamus pada kedua perintah. Kesamaan versi OS saja tidak menjamin kesamaan isi file.

| Pilihan pengirim | Kegunaan |
|---|---|
| `--peta` | Batasi kandidat ke metode yang memakai kamus. |
| `--tahap-v6` | Bandingkan resep V6 dan pengodean ulang instruksinya. |
| `--lanjut lama.p64` | Mulai dari resep P64B–F yang cocok dengan target dan kamus. |
| `--cepat` | Lewati pemindaian virtual V6 dan kurangi jumlah kandidat. |
| `--banding` | Tampilkan ukuran paket dan metode terbaik per kelompok. |
| `--hanya-hemat` | Tulis paket hanya jika lebih kecil dari file asli. |

Batas awal V7 sebesar 64 MiB berlaku per file dan kamus. Indeks dapat memerlukan RAM beberapa kali lebih besar. Gunakan resep dari sumber tepercaya. Pemeriksaan ukuran, penanda kamus, dan CRC32 membantu mendeteksi kesalahan data. Program tidak menyediakan autentikasi atau enkripsi.

## Cara membaca hasil

Dalam rumus `F = G(D, R)`, mesin pemulih `G` menerima sumber daya bersama `D` dan resep `R`, lalu menghasilkan isi target `F`. Resep dapat memuat perintah menyalin rentang, mengulang motif, menerapkan transformasi dan memperbaiki posisi yang meleset. Bagian yang tidak bisa diprediksi perlu disertakan.

V7 juga mencoba metode langsung dan metode khusus format. Pencarian berhenti saat lapisan berikutnya tidak lagi menghemat byte atau mencapai batas 32 lapisan. Tidak ada jaminan minimum global.

**Biaya awal perlu dihitung.** Dengan skrip sebagai kamus, tiga file terstruktur berjumlah 299.726 byte menjadi 188.181 byte dalam mode cepat. Bila penerima perlu menerima skrip 119.983 byte juga, transfer pertama menjadi 308.164 byte. Biaya skrip tidak berulang selama kedua sisi tetap memiliki versi yang sama.

## Isi repositori

| Lokasi | Isi |
|---|---|
| [peta_base64_v7.py](peta_base64_v7.py) | Program utama, termasuk pembaca P64A–G. |
| [legacy](legacy/) | Resep64 V1–V3, Kamus OS dan Peta Base64 V1–V6. |
| [examples](examples/) | Resep teks, dua pola sintetis, dan ilustrasi interaktif. |
| [Riwayat](docs/RIWAYAT.md) | Ide awal, perubahan per versi, hasil negatif, batas, dan arah lanjutan. |
| [Laporan Resep64 V3](reports/hasil_uji_resep64_v3.md) · [Laporan Peta V7](reports/hasil_peta_v7.md) | Laporan asli. Perintah lama mengasumsikan file berada di folder kerja. |
| [Hasil](reports/) | Tabel, [log historis](reports/logs/) dan [sidik 15 berkas asli](reports/originals.csv). |
| [Alat penelitian](tools/) | Eksperimen susunan kamus dan pembaca arsip lokal opsional. |

## Status publikasi

DRT adalah nama proyek dan hipotesis kerja. Kebaruan ilmiah belum ditetapkan. Kajiannya beririsan dengan pengodean diferensial, kompresi lossless berbantuan informasi bersama, dan kompleksitas Kolmogorov bersyarat. Lihat [catatan penelitian](docs/RIWAYAT.md) dan [asal materi](NOTICE.md). Lisensi untuk kode proyek belum ditentukan.
