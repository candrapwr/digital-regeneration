# Digital Regeneration Theory (DRT)

**Bahasa Indonesia** · [English](README.en.md)

> “Ngapain kirim seluruh file kalau bahan-bahannya sudah ada di komputer sana? Kirim resepnya saja, biar komputer di sana yang menyusunnya.”

Bayangkan kamu ingin mengirim sebuah foto ke teman di kota lain. Temanmu belum pernah menerima foto itu. Namun, di laptopnya sudah ada ribuan file. Sebagian mungkin sama persis dengan yang ada di laptopmu, mulai dari jenis huruf bawaan sampai program yang kalian pakai sehari-hari.

**Mungkinkah sebagian bahan untuk menyusun foto itu sudah ada di laptop temanmu, tersebar di dalam file yang sama sekali tidak berhubungan dengan foto tersebut?**

Itulah pertanyaan yang melahirkan *Teori Regenerasi Digital* atau DRT.

**Gagasan utamanya adalah membentuk kembali sebuah objek digital di tempat lain dengan memanfaatkan elemen yang sudah tersedia di tempat tujuan.** Kita ingin mengetahui seberapa jauh penerima bisa membangun objek itu secara mandiri hanya dengan mengikuti petunjuk, serta informasi tambahan apa yang masih diperlukan. Penghematan ukuran kiriman adalah salah satu manfaat yang ingin dicapai dari proses tersebut.

DRT berangkat dari sebuah gagasan konseptual yang sedang dieksplorasi melalui eksperimen. Nama teori ini merupakan identitas penelitian, dengan kebaruan ilmiah yang masih perlu dibuktikan.

[Contoh sehari-hari](#dua-orang-dua-buku-resep-satu-pesan) · [Cara kerja](#apa-yang-berpindah-di-antara-dua-komputer) · [Ukuran keberhasilan](#bagaimana-keberhasilan-drt-diukur) · [Hasil penelitian](#sampai-mana-penelitian-ini) · [Panduan penggunaan](#mulai-dengan-contoh-yang-tersedia)

## Dari mana ide ini muncul?

Inspirasinya datang dari adegan regenerasi sel dalam film fiksi ilmiah. Bayangkan sebuah mesin di tempat yang jauh mampu membangun kembali suatu benda. Mesin itu sudah punya bahan baku di sekelilingnya. Yang perlu diketahuinya adalah bahan mana yang harus diambil, berapa banyak, dan bagaimana menyusunnya agar setiap bagian kembali ke tempat yang tepat.

Sekarang bayangkan benda itu adalah sebuah file. Kalau kita bisa membacakan petunjuk kepada komputer di tempat lain, **seberapa sedikit yang perlu kita katakan agar komputer itu bisa membuat salinan yang persis sama?**

Dalam ruang lingkup DRT saat ini, identitas objek ditentukan oleh seluruh isi file. Kalau yang dikirim sebuah foto, dua gambar yang tampak sama di layar masih bisa menyimpan data yang berbeda. Misalnya, tanggal pengambilan yang tersimpan di dalam foto bisa berubah. Bagi DRT, satu perbedaan sekecil itu pun berarti regenerasi identik belum tercapai.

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

Komputer B sudah memiliki kamusnya sebelum menerima resep. Setelah menerima resep yang lengkap, ia tidak perlu lagi membuka file asli di komputer A. File di A tetap utuh, dan B membentuk salinan melalui proses lokal. Urutan langkah yang jelas membuat B tahu persis apa yang harus ditulis, tanpa perlu menebak.

### Apa maksudnya objek baru yang identik?

Ada dua hal yang dapat dibedakan. **Identitas isi** menjawab apakah hasilnya sama persis dengan file sumber. **Cara pembentukan** menjelaskan dari mana setiap bagian hasil diperoleh.

File yang dibentuk di B merupakan salinan baru di lokasi berbeda. Tujuannya adalah agar sebanyak mungkin bagian hasil berasal dari sumber daya yang memang sudah tersedia di B atau dari aturan yang bisa dijalankan di sana. Sekadar menghasilkan file baru di B belum menunjukkan keberhasilan pemanfaatan lokal karena transfer file biasa juga menghasilkan salinan baru.

Apabila sumber memuat metadata internal seperti EXIF, komentar, atau tanggal yang tersimpan di dalam file, hasil regenerasi identik harus mempertahankannya. DRT tidak bertujuan menghapus jejak asal, membersihkan metadata, atau membuat variasi dari objek sumber.

### Kalau kedua komputer punya bahan yang sama, mengapa masih perlu resep?

Perhatikan dua kata ini. **KASUR** dan **RUSAK** memakai lima huruf yang sama, masing-masing satu kali. Kalau kamu hanya diberi kumpulan hurufnya, bagaimana kamu tahu kata mana yang dimaksud?

Komputer menghadapi masalah yang sama. Waktu yang panjang mungkin cukup untuk mencoba berbagai susunan. Komputer tetap perlu informasi untuk memilih susunan yang benar. Semakin mudah susunan itu dijelaskan, semakin pendek resep yang mungkin kita temukan.

## Apa yang ingin dicapai DRT?

Bayangkan dua laboratorium, satu di Bumi dan satu di Mars. Keduanya memiliki persediaan kepingan berwarna dengan bentuk dan ukuran yang sama, yang biasa digunakan untuk berbagai keperluan.

Laboratorium di Bumi menyusun kepingan tersebut menjadi sebuah mosaik dengan bentuk yang belum pernah dibuat sebelumnya. Laboratorium di Mars belum pernah melihat mosaik itu dan tidak memiliki salinannya. Namun, seluruh jenis kepingan yang dibutuhkan sudah tersedia di sana, tersebar di antara persediaan dan benda-benda lain.

Bagaimana jika laboratorium di Bumi hanya memberikan petunjuk tentang kepingan mana yang harus dipilih, bagaimana kepingan itu diatur, dan di mana masing-masing harus ditempatkan? Laboratorium di Mars kemudian membangun mosaik sendiri menggunakan bahan yang sudah ada di sana. Mosaik asli tetap berada di Bumi, sementara di Mars terbentuk sebuah objek baru dengan susunan yang identik.

**Inilah visi DRT: meregenerasi sebuah objek di lokasi lain dengan memanfaatkan elemen yang telah tersedia di lokasi tersebut.**

Dalam dunia digital, mosaik itu dapat berupa file apa pun. Kepingan-kepingannya adalah elemen data yang tersebar di dalam file lokal, seperti font, program, dan dokumen yang mungkin sama sekali tidak berkaitan dengan objek sumber. Resep menentukan bagaimana elemen tersebut diambil, diolah, dan disusun kembali agar hasilnya identik hingga setiap byte.

Pertanyaan utama penelitian ini adalah seberapa jauh objek tersebut dapat dibentuk dari sumber daya lokal dan aturan pembentukan, meskipun penerima belum pernah memiliki objek aslinya. Jika sebagian susunannya tidak dapat ditentukan dari bahan dan aturan yang tersedia, resep masih harus membawa informasi tambahan.

Ilustrasi ini tidak bergantung pada kondisi jaringan atau jarak antarkomputer. Regenerasi tetap menjadi tujuan utama, bahkan apabila proses pencarian resep dan pembentukannya membutuhkan waktu lebih lama. Jika pada akhirnya resep menjadi lebih kecil daripada file asli, hal itu merupakan salah satu indikator efektivitas pendekatan ini, bukan satu-satunya tujuan.

### Apa hubungannya dengan kompresi?

DRT membawa sudut pandang pembentukan objek. Pertanyaan pertamanya adalah *bahan apa yang sudah ada di komputer tujuan, dan bagaimana bahan itu bisa disusun menjadi objek yang kita inginkan?*

Kompresi dapat digunakan untuk memperpendek informasi tambahan, daftar posisi, dan petunjuk yang harus dikirim. Sejumlah teknik kompresi serta pengodean diferensial yang sudah ada juga menggunakan data acuan bersama. Secara matematis, keduanya berkaitan karena resep tetap membawa informasi yang diperlukan untuk menentukan isi target.

V7 masih dapat menyertakan potongan data sumber secara langsung (*literal*) jika tidak menemukan petunjuk yang lebih baik. Bahkan pada data acak, paket terpilih bisa berisi seluruh data asli beserta header. Hasil seperti itu tetap bisa memulihkan isi file secara tepat, tetapi belum menunjukkan keberhasilan pemanfaatan bahan lokal.

Arah eksplorasi DRT adalah mencari lebih banyak cara membentuk isi dari elemen lokal dan aturan yang sudah diketahui. Target jangka panjangnya adalah menemukan resep yang mampu menjelaskan semakin banyak bagian objek tanpa mengirim ulang bagian tersebut.

## Bagaimana keberhasilan DRT diukur?

Yang pertama kali perlu dijawab adalah apakah objek berhasil dibentuk kembali secara identik, kemudian sejauh mana pembentukannya mengandalkan bahan lokal. Efisiensi pengiriman dan biaya komputasi menentukan apakah pendekatan itu berguna dalam praktik.

| Aspek | Pertanyaan penelitian | Cara menilainya |
|---|---|---|
| Ketepatan identitas | Apakah objek yang dihasilkan sama persis? | Bandingkan setiap byte dengan file sumber. Laporkan jumlah file yang pulih identik terhadap seluruh percobaan. |
| Pemanfaatan sumber daya lokal | Seberapa banyak pembentukan hasil benar-benar menggunakan bahan yang sudah tersedia? | Catat rentang yang diambil dari kamus, penggunaan aturan pembentukan, serta data baru yang harus didekode dari resep. Bandingkan juga hasil memakai acuan bersama dengan metode yang setara tanpa acuan. |
| Kemandirian proses pemulihan | Dapatkah penerima membentuk file menggunakan resep dan sumber daya lokalnya saja? | Jalankan penerima tanpa akses ke file sumber. Pastikan seluruh input tambahan tercatat. |
| Reproduksibilitas | Apakah kondisi awal dan instruksi yang sama menghasilkan isi identik? | Ulangi pemulihan pada lingkungan komputasi berbeda dengan resep dan sumber daya yang sama. |
| Efisiensi | Apakah manfaatnya sepadan dengan pekerjaan yang diperlukan? | Hitung ukuran resep, biaya menyiapkan kamus dan program, waktu, serta kebutuhan memori. |

Ketepatan isi merupakan syarat mutlak. Kemandirian pemulihan juga berlaku pada banyak sistem kompresi, sehingga manfaat khusus kamus lokal perlu diukur secara terpisah. Ukuran resep saja belum menjelaskan dari mana isi hasil terbentuk.

**Status pengukuran saat ini.** Laporan V1–V7 terutama mencatat ketepatan isi dan ukuran paket. Pengujian lokal menggunakan proses terpisah. Besarnya kontribusi kamus baru diukur pada beberapa kondisi terkontrol. Rincian asal setiap byte hasil, penggunaan RAM, dan reproduksibilitas pada perangkat fisik berbeda merupakan arah penelitian lanjutan. Tabel di atas adalah kerangka evaluasi yang diusulkan, belum seluruhnya menjadi fitur pengukuran V7.

## Ketika bahan sama tetapi urutannya berubah

Satu percobaan memakai target tetap berukuran **4.096 byte**. Kami menyiapkan tiga kamus berukuran sama. Setiap jenis byte muncul sama banyak di ketiga kamus. Yang berubah hanya susunannya. Pada setiap putaran, A dan B memakai salinan kamus yang identik.

| Kondisi bahan yang tersedia | Posisi yang cocok | Hasil regenerasi | Ukuran resep |
|---|---:|---|---:|
| Seluruh target ada dalam satu rentang kamus | 4.096 | **Identik** | 35 byte |
| Sebanyak 41 posisi dalam rentang itu ditukar dengan bagian lain | 4.055 | **Identik** | 169 byte |
| Seluruh isi kamus diacak | 9 | **Identik** | 4.129 byte |

Kolom posisi cocok dihitung pada rentang target yang sama di setiap kamus. Pada kondisi pertama, petunjuknya cukup singkat, seperti meminta teman membuka satu halaman. Pada kondisi kedua, penerima juga perlu tahu apa yang harus diperbaiki. Pada kondisi terakhir, tidak ditemukan resep yang menguntungkan. Ukuran paket akhirnya setara dengan seluruh data sumber ditambah header, sehingga **33 byte lebih besar** daripada file asli.

Ketiga keluaran mencapai ketepatan isi. Namun, kondisi ketiga belum berhasil memanfaatkan kemiripan kamus untuk mengurangi informasi yang dikirim. Ini memperlihatkan mengapa kesamaan elemen dan keberhasilan pemulihan belum cukup untuk membuktikan manfaat regenerasi berbasis kamus. [Lihat data percobaan](reports/control.csv).

## Sampai mana penelitian ini?

**Peta Base64 V7 sudah bisa membuat resep dan memulihkan file secara lokal.** Pengujian awal menyimulasikan dua komputer lewat proses dan folder terpisah di satu mesin Linux. Pengguna masih memindahkan paket sendiri. Program memulihkan seluruh isi file, termasuk informasi yang tersimpan di dalamnya. Nama file, izin akses, dan waktu modifikasi yang dicatat sistem operasi berada di luar cakupan.

### Ketepatan hasil

Keempat sampel utama dapat dikembalikan ke isi aslinya secara identik (4 dari 4). Penerima menggunakan resep serta kamus identik di direktori terpisah. Pengujian belum dilakukan pada dua komputer fisik yang berbeda.

### Ukuran paket hasil pencarian

| Sampel | Regenerasi identik | Ukuran asli | Resep V6 | Resep V7 | Selisih dari asli |
|---|---|---:|---:|---:|---:|
| Tabel angka, Stocks.csv | Ya | 67.924 | 37.519 | 8.428 | −87,59% |
| Teks lisensi GPL-3 | Ya | 35.149 | 21.397 | 9.349 | −73,40% |
| Foto, china.jpg | Ya | 196.653 | 196.278 | 170.048 | −13,53% |
| Data acak dari sistem operasi | Ya | 1.048.576 | 1.048.613 | 1.048.609 | +33 byte |

Semua angka ukuran dalam byte. Kedua sisi sudah memiliki program dan kamus font 16 MiB. Angka ini mendokumentasikan biaya resep selama [percobaan V7](reports/hasil_peta_v7.md). Penghematan tidak langsung menunjukkan berapa persen objek dibentuk dari isi kamus.

**Berapa banyak yang benar-benar terbantu oleh kamus?** Pada teks GPL-3, konfigurasi yang sama menghasilkan 9.707 byte tanpa contoh tulisan dari font dan 9.349 byte dengan contoh tersebut. Kamus membantu menghemat **358 byte**. Sebagian font ternyata memuat kalimat lisensi yang mirip. Pada tabel angka dan JPEG, penghematan terbesar berasal dari cara program membaca pola di dalam file itu sendiri.

### Contoh pembanding: ketika bahan lokal sudah terkait dengan target

Dalam [percobaan Resep64 V3](reports/hasil_uji_resep64_v3.md), laporan lama berukuran **66.557 byte**. Versi lengkapnya, dengan sembilan baris tambahan, menjadi **67.924 byte**. Dengan laporan lama di kedua sisi, resep untuk menghasilkan versi lengkap hanya **487 byte**, termasuk petunjuk dan tambahan data yang telah dipadatkan.

Percobaan ini memberi acuan ketika hubungan antara bahan lokal dan target sudah jelas. Tantangan utama DRT adalah menemukan cara meregenerasi objek ketika penerima belum memiliki versi sebelumnya dan bahan yang tersedia berasal dari file yang tidak berkaitan.

### Batas penelitian dan tahap berikutnya

**Yang masih terbuka** adalah seberapa sering bahan yang benar-benar tidak berkaitan bisa membantu, berapa lama pencariannya, dan apakah penghematannya sepadan. Satu langkah lanjutan adalah membuat pencatatan yang menunjukkan kontribusi rentang kamus, aturan pembentukan, dan informasi yang berasal dari resep. Langkah lain adalah membandingkan pemulihan dengan dan tanpa kamus menggunakan model dan anggaran waktu yang setara. Dengan kamus dan program yang tetap, jumlah resep pendek lebih sedikit daripada jumlah kemungkinan file. Karena itu, tidak ada cara untuk menjamin semua file punya resep yang lebih kecil. [Baca riwayat dan batas penelitian](docs/RIWAYAT.md).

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

Jika paket dibuat, pindahkan `kirim.p64` ke komputer B. Jika program melewati penulisan karena ukuran, kirim file asli bila tujuanmu adalah transfer yang hemat. Untuk eksperimen regenerasi tanpa syarat penghematan, hilangkan opsi `--hanya-hemat` agar program juga dapat menulis paket yang lebih besar dari sumber. Gunakan nama paket yang belum ada.

**Di komputer B**, gunakan salinan skrip yang identik.

```bash
python3 peta_base64_v7.py pulihkan kirim.p64 peta_base64_v7.py hasil.csv
```

Kamus dapat diganti dengan file lain. Jika kedua sisi memiliki `lama.csv`, gunakan file itu sebagai argumen kamus pada kedua perintah. Kesamaan versi OS saja tidak menjamin kesamaan isi file.

| Pilihan pengirim | Kegunaan |
|---|---|
| `--peta` | Batasi pencarian ke jalur pemetaan kamus. Jalur ini masih dapat menyertakan data literal. |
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
