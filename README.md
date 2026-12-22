# Digital Regeneration Theory (DRT)

**Bahasa Indonesia** · [English](README.en.md)

> “Ngapain kirim seluruh file kalau bahan-bahannya sudah ada di komputer sana? Kirim resepnya saja, biar komputer di sana yang menyusunnya.”

Bayangkan kamu ingin mengirim sebuah foto ke teman di kota lain. Temanmu belum pernah menerima foto itu. Namun, di laptopnya sudah ada ribuan file. Sebagian mungkin sama persis dengan yang ada di laptopmu, mulai dari jenis huruf bawaan sampai program yang kalian pakai sehari-hari.

**Mungkinkah sebagian bahan untuk menyusun foto itu sudah ada di laptop temanmu, tersebar di dalam file yang sama sekali tidak berhubungan dengan foto tersebut?**

Itulah pertanyaan yang melahirkan *Teori Regenerasi Digital*. Proyek ini menyelidiki apa yang bisa dibangun kembali di tempat tujuan, apa yang masih harus dikirim, dan kapan resep untuk menyusunnya cukup pendek sehingga layak digunakan.

[Contoh sehari-hari](#dua-orang-dua-buku-resep-satu-pesan) · [Cara kerja](#apa-yang-berpindah-di-antara-dua-komputer) · [Hasil penelitian](#sampai-mana-penelitian-ini) · [Panduan penggunaan](#mulai-dengan-contoh-yang-tersedia)

## Dari mana ide ini muncul?

Inspirasinya datang dari adegan regenerasi sel dalam film fiksi ilmiah. Bayangkan sebuah mesin di tempat yang jauh mampu membangun kembali suatu benda. Mesin itu sudah punya bahan baku di sekelilingnya. Yang perlu diketahuinya adalah bahan mana yang harus diambil, berapa banyak, dan bagaimana menyusunnya agar setiap bagian kembali ke tempat yang tepat.

Sekarang bayangkan benda itu adalah sebuah file. Kalau kita bisa membacakan petunjuk kepada komputer di tempat lain, **seberapa sedikit yang perlu kita katakan agar komputer itu bisa membuat salinan yang persis sama?**

Ada satu syarat penting. Kalau yang dikirim sebuah foto, dua gambar yang tampak sama di layar masih bisa menyimpan data yang berbeda. Misalnya, tanggal pengambilan yang tersimpan di dalam foto bisa berubah. Bagi DRT, satu perbedaan sekecil itu pun berarti pemulihan belum berhasil.

## Dua orang, dua buku resep, satu pesan

Kamu dan temanmu punya buku masak dengan edisi dan nomor halaman yang sama. Kalian sudah sepakat bertemu besok pagi. Sekarang kamu ingin memberi tahu tempat dan jamnya. Di buku itu ada tiga baris berikut.

| Halaman | Isi buku masak | Bagian yang bisa dipakai |
|---|---|---|
| 8 | BELI IKAN **DI PASAR** | Kata ke-3 dan ke-4 |
| 21 | DIAMKAN SELAMA SATU **JAM** | Kata ke-4 |
| 34 | BAGI MENJADI **TUJUH** BAGIAN | Kata ke-3 |

Sekarang coba ikuti petunjuk ini seperti temanmu membacanya.

1. Tulis kata **KETEMU**.
2. Ambil kata ke-3 dan ke-4 dari baris di halaman 8.
3. Ambil kata ke-4 dari baris di halaman 21, lalu kata ke-3 dari baris di halaman 34.
4. Pisahkan setiap kata dengan satu spasi dan tambahkan titik di akhir.

> **KETEMU DI PASAR JAM TUJUH.**

Buku masak itu tidak pernah memuat janji temu kalian. Meski begitu, temanmu bisa menyusun empat dari lima kata dengan membuka bukunya sendiri. Kamu mengirim satu kata baru, lokasi empat kata lainnya, dan aturan menyusunnya.

Di sinilah letak pertanyaan tersulitnya. Untuk pesan sependek ini, akan lebih cepat mengetik kalimatnya langsung. Sekarang bayangkan satu petunjuk bisa menggantikan **seratus halaman** yang sudah sama persis di kedua buku. Kapan petunjuk mulai lebih hemat daripada isi yang digantikannya?

## Apa yang berpindah di antara dua komputer?

Di komputer, satuan kecil penyusun file disebut *byte*. Program bisa mencari urutan byte yang sama di dua file, meskipun yang satu berisi gambar dan yang lain berisi huruf untuk menampilkan tulisan. Program cukup mengetahui posisi awal dan panjang bagian yang cocok.

Dalam proyek ini, **kamus** adalah nama untuk bahan yang sengaja dipilih dan sudah tersedia di kedua sisi. Kamus bisa berupa satu file lama, kumpulan font, atau bahkan skrip DRT itu sendiri. **Resep** adalah petunjuk untuk mengambil dan menyusun bahan itu, lengkap dengan bagian baru yang belum bisa dibuat dari bahan yang ada.

```mermaid
flowchart TD
    A["File asli di komputer A"] --> C["Cari bagian yang bisa dipakai ulang"]
    D["Kamus milik A"] --> C
    C --> R["Resep berisi lokasi, urutan, dan bagian baru"]
    R -->|"Dikirim ke komputer B"| B["Susun file di komputer B"]
    E["Kamus identik milik B"] --> B
    B --> F["Salinan dengan isi yang sama persis"]
```

Komputer B sudah memiliki kamusnya sebelum menerima resep. Ia tidak perlu membuka file asli di komputer A. File di A tetap utuh, dan B menghasilkan salinan baru. Urutan langkah yang jelas membuat B tahu persis apa yang harus ditulis, tanpa perlu menebak.

### Kalau kedua komputer punya bahan yang sama, mengapa masih perlu resep?

Perhatikan dua kata ini. **KASUR** dan **RUSAK** memakai lima huruf yang sama, masing-masing satu kali. Kalau kamu hanya diberi kumpulan hurufnya, bagaimana kamu tahu kata mana yang dimaksud?

Komputer menghadapi masalah yang sama. Waktu yang panjang mungkin cukup untuk mencoba berbagai susunan. Komputer tetap perlu informasi untuk memilih susunan yang benar. Semakin mudah susunan itu dijelaskan, semakin pendek resep yang mungkin kita temukan.

## Apa yang ingin dicapai DRT?

Bayangkan sebuah kantor cabang yang koneksi internetnya terbatas. Kemarin kantor itu sudah menerima tabel laporan. Hari ini ada sembilan baris tambahan. Kalau laporan lama masih tersedia, penerima bisa menyalin bagian yang tetap sama dari komputernya sendiri dan melengkapinya dengan perubahan hari ini.

Dalam [percobaan Resep64 V3](reports/hasil_uji_resep64_v3.md), laporan lama berukuran **66.557 byte**. Versi lengkapnya menjadi **67.924 byte**. Dengan laporan lama di kedua sisi, resep untuk menghasilkan versi lengkap hanya **487 byte**, termasuk petunjuk dan tambahan data yang telah dipadatkan.

Itu contoh ketika hubungan kedua file sudah jelas. **Pertanyaan yang ingin dijelajahi lebih jauh adalah apa yang terjadi kalau kantor cabang itu tidak punya laporan kemarin.** Bisakah file lain yang kebetulan tersedia di sana, misalnya kumpulan font bawaan, ikut membantu? Seberapa besar manfaatnya setelah biaya semua petunjuk dihitung?

### Apa hubungannya dengan kompresi?

DRT memulai pencarian dengan melihat apa yang sudah dimiliki penerima. Kompresi membantu memperpendek informasi yang masih harus dikirim, termasuk daftar petunjuknya. Kedua gagasan ini beririsan. Sejumlah teknik kompresi juga sudah memanfaatkan kamus bersama.

Karena itu, ada dua pertanyaan terpisah untuk setiap hasil.

- **Apakah file berhasil dibangun kembali?** Setiap byte hasil harus sama dengan sumbernya.
- **Apakah pengiriman menjadi lebih hemat?** Hitung seluruh resep, termasuk bagian baru, koreksi, dan biaya menyediakan kamus jika penerima belum memilikinya.

## Ketika bahan sama tetapi urutannya berubah

Satu percobaan memakai target tetap berukuran **4.096 byte**. Kami menyiapkan tiga kamus berukuran sama. Setiap jenis byte muncul sama banyak di ketiga kamus. Yang berubah hanya susunannya. Pada setiap putaran, A dan B memakai salinan kamus yang identik.

| Kondisi bahan yang tersedia | Ukuran resep | Hasil pemulihan |
|---|---:|---|
| Seluruh target ada dalam satu rentang kamus | **35 byte** | Identik |
| Sebanyak 41 posisi dalam rentang itu ditukar dengan bagian lain | **169 byte** | Identik |
| Seluruh isi kamus diacak | **4.129 byte** | Identik |

Pada kondisi pertama, petunjuknya cukup singkat, seperti meminta teman membuka satu halaman. Pada kondisi kedua, penerima juga perlu tahu apa yang harus diperbaiki. Pada kondisi terakhir, paketnya justru **33 byte lebih besar** daripada file asli.

Jadi, ketiga resep berhasil membangun ulang file. Hanya dua yang menghemat pengiriman. [Lihat data percobaan](reports/control.csv).

## Sampai mana penelitian ini?

**Peta Base64 V7 sudah bisa membuat resep dan memulihkan file secara lokal.** Pengujian awal menyimulasikan dua komputer lewat proses dan folder terpisah di satu mesin Linux. Pengguna masih memindahkan paket sendiri. Program memulihkan seluruh isi file, termasuk informasi yang tersimpan di dalamnya. Nama file, izin akses, dan waktu modifikasi yang dicatat sistem operasi berada di luar cakupan.

| Sampel | Ukuran asli | Resep V6 | Resep V7 | Hasil V7 |
|---|---:|---:|---:|---|
| Tabel angka, Stocks.csv | 67.924 | 37.519 | **8.428** | Hemat 87,59% |
| Teks lisensi GPL-3 | 35.149 | 21.397 | **9.349** | Hemat 73,40% |
| Foto, china.jpg | 196.653 | 196.278 | **170.048** | Hemat 13,53% |
| Data acak dari sistem operasi | 1.048.576 | 1.048.613 | **1.048.609** | Bertambah 33 byte |

Semua angka ukuran dalam byte. [Laporan V7](reports/hasil_peta_v7.md) mencatat bahwa keempat file pulih identik. Kedua sisi sudah memiliki program dan kamus font 16 MiB.

**Berapa banyak yang benar-benar terbantu oleh kamus?** Pada teks GPL-3, konfigurasi yang sama menghasilkan 9.707 byte tanpa contoh tulisan dari font dan 9.349 byte dengan contoh tersebut. Kamus membantu menghemat **358 byte**. Sebagian font ternyata memuat kalimat lisensi yang mirip. Pada tabel angka dan JPEG, penghematan terbesar berasal dari cara program membaca pola di dalam file itu sendiri.

**Yang masih terbuka** adalah seberapa sering bahan yang benar-benar tidak berkaitan bisa membantu, berapa lama pencariannya, dan apakah penghematannya sepadan. Dengan kamus dan program yang tetap, jumlah resep pendek lebih sedikit daripada jumlah kemungkinan file. Karena itu, tidak ada cara untuk menjamin semua file punya resep yang lebih kecil. [Baca riwayat dan batas penelitian](docs/RIWAYAT.md).

---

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

Buka [ilustrasi posisi Base64](examples/posisi-base64.html) di peramban lokal. Geser pengaturnya untuk melihat 70 kemungkinan susunan empat A dan empat B. Prinsipnya sama dengan contoh KASUR dan RUSAK.

## Mengirim file sendiri

**Di komputer A**, ganti `data.csv` dengan file yang akan dikirim. Berikan file biner asli. Pada jalur pemetaan, program mengubah file dan kamus menjadi deretan karakter Base64 agar posisi simbol dapat dibandingkan. Mengubahnya menjadi Base64 saja justru menambah panjang data.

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

## Catatan teknis dan biaya awal

Dalam rumus `F = G(D, R)`, mesin pemulih `G` menerima sumber daya bersama `D` dan resep `R`, lalu menghasilkan isi target `F`. Resep dapat memuat perintah menyalin rentang, mengulang motif, menerapkan transformasi dan memperbaiki posisi yang meleset. Bagian yang tidak bisa diprediksi perlu disertakan.

V7 juga mencoba metode langsung dan metode khusus format. Pencarian berhenti saat lapisan berikutnya tidak lagi menghemat byte atau mencapai batas 32 lapisan. Tidak ada jaminan minimum global.

**Biaya awal perlu dihitung.** Dengan skrip sebagai kamus, tiga file terstruktur berjumlah 299.726 byte menjadi 188.181 byte dalam mode cepat. Bila penerima juga perlu mengunduh skrip 119.983 byte, transfer pertama menjadi 308.164 byte. Biaya skrip tidak berulang selama kedua sisi tetap memiliki versi yang sama.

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
