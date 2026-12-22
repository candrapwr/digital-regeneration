# Digital Regeneration Theory (DRT) — Fase 1 (V1–V13)

**Bahasa Indonesia** · [English](README.en.md)

**Fase 1 selesai. V13 adalah versi terakhir dalam fase ini.**

Repositori ini menyimpan kode, eksperimen, dan hasil penelitian dari V1 hingga V13 sebagai rujukan. **Fase 2 akan dilanjutkan di repositori terpisah** untuk meneliti bagaimana interaksi antarsel digital dapat membentuk sebuah file.

> “Ngapain kirim seluruh file kalau bahan-bahannya sudah ada di komputer sana? Kirim resepnya saja, biar komputer di sana yang menyusunnya.”

Bayangkan kamu ingin mengirim sebuah foto ke teman di kota lain. Temanmu belum pernah menerima foto itu. Namun, di laptopnya sudah ada ribuan file. Sebagian mungkin sama persis dengan yang ada di laptopmu, mulai dari jenis huruf bawaan sampai program yang kalian pakai sehari-hari.

**Mungkinkah sebagian bahan untuk menyusun foto itu sudah ada di laptop temanmu, tersebar di dalam file yang sama sekali tidak berhubungan dengan foto tersebut?**

Itulah pertanyaan yang melahirkan *Teori Regenerasi Digital* atau DRT.

**Tujuan utama DRT adalah regenerasi murni (*Pure Regeneration Mode*): membentuk kembali seluruh objek digital secara identik di lokasi lain, dari elemen yang sudah tersedia di sana, tanpa mengirim potongan isi file sumber sebagai bahan pembentuk.** Pengirim memberikan resep yang menentukan cara mengambil, mengolah, dan menyusun elemen lokal. Penerima membangun objeknya sendiri, meskipun belum pernah memiliki file asli atau versi sebelumnya.

Ukuran resep yang kecil, kecepatan, dan efisiensi merupakan manfaat yang diharapkan setelah tujuan regenerasi murni tercapai. Resep yang lebih besar dari file asli pun masih dapat memenuhi prinsip regenerasi murni.

**V13 memberi satu nomor untuk setiap kemungkinan blok.** Bayangkan sebuah katalog berisi semua yang bisa dibuat dari dua bahan lokal. Satu nomor memberi tahu penerima pasangan mana yang perlu dipakai. Pada file acak 8 MiB, resep terkecil hanya 108 byte lebih besar dari file asli. Setiap nomor masih membawa informasi sebanyak blok yang diwakilinya.

[Coba V13](#menjalankan-drt-v13) · [Hasil V13](#hasil-v13) · [Laporan lengkap](reports/hasil_v13.md)

**V12 mencoba memprediksi satu alamat.** Misalnya, ambil blok font nomor 4.000, lalu 4.001, 4.002 dan seterusnya. Untuk setiap langkah, pilih blok wallpaper mana pun yang jika dijumlahkan dengan blok font tersebut menghasilkan bagian foto yang tepat. Penerima cukup membaca satu aturan untuk font. Ia tetap memerlukan daftar alamat wallpaper, dan setiap alamat itu dihitung dalam ukuran resep.

[Coba V12](#menjalankan-drt-v12) · [Hasil V12](#hasil-v12) · [Laporan lengkap](reports/hasil_v12.md)

**V11-B mencari satu rumus untuk banyak alamat.** Bayangkan ada beberapa cara untuk membuat potongan foto yang sama. Komputer boleh memilih kombinasi yang memudahkan langkah berikutnya. Misalnya, setiap kali berpindah ke blok berikutnya, maju satu nomor di tabel font dan mundur satu nomor di tabel wallpaper. Jika pola itu terus cocok, penerima cukup mengetahui titik awal, langkah dan jumlah pengulangan.

[Coba V11-B](#menjalankan-drt-v11-b) · [Hasil V11-B](#hasil-v11-b) · [Laporan lengkap](reports/hasil_v11b.md)

**V10-D mencoba menggabungkan dua bahan lokal.** Bayangkan laptop temanmu punya sekumpulan font dan satu wallpaper. Bisakah keduanya dipakai untuk membentuk foto yang belum ia miliki? Dalam uji ini, setiap petunjuk memilih satu blok dari font dan satu blok dari wallpaper. Penerima menjumlahkan kedua blok untuk membuat bagian foto. Cara ini berhasil pada empat file dengan blok kecil. Mengacak bahan juga memberi cakupan penuh, sehingga manfaat susunan asli keduanya masih menjadi pertanyaan terbuka.

[Coba V10-D](#menjalankan-drt-v10-d) · [Hasil V10-D](#hasil-v10-d) · [Laporan lengkap](reports/hasil_v10d.md)

**Perkembangan V9.** Berdasarkan hasil V8, V9 mengeksplorasi pemetaan posisi dengan alfabet Base64 tetap (64 elemen). Penerima cukup memiliki program dan resep angka, tanpa file kamus tambahan. Enam sampel berhasil pulih identik, termasuk empat file historis dan dua pola sintetis. Resep data acak 1 MiB berukuran 1.058.197 byte, sementara pola berulang 786.432 byte dapat dibentuk dengan resep 62 byte. Efektivitas sangat bergantung pada susunan target.

[Coba V9](#menjalankan-drt-v9) · [Hasil V9](#hasil-v9) · [Laporan V9](reports/hasil_v9.md)

**DRT V8 sudah bisa dicoba.** Dengan satu wallpaper PNG sebagai kamus dan rujukan minimal 2 byte, proses penerima membentuk ulang CSV, lisensi, foto JPEG, dan data acak secara identik. Keempat resep lebih besar dari target. Saat batas dinaikkan menjadi 4 atau 8 byte, keempat target menyisakan celah.

[Coba V8](#menjalankan-drt-v8) · [Hasil V8](#hasil-v8) · [Laporan lengkap](reports/hasil_v8.md)

DRT berangkat dari sebuah gagasan konseptual yang sedang dieksplorasi melalui eksperimen. Nama teori ini merupakan identitas penelitian, dengan kebaruan ilmiah yang masih perlu dibuktikan.

[Contoh sehari-hari](#dua-orang-dua-buku-resep-satu-pesan) · [Cara kerja](#apa-yang-berpindah-di-antara-dua-komputer) · [Regenerasi murni](#pure-regeneration-mode) · [Ukuran keberhasilan](#bagaimana-keberhasilan-drt-diukur) · [Hasil penelitian](#sampai-mana-penelitian-ini) · [Panduan penggunaan](#mulai-dengan-contoh-yang-tersedia)

## Dari mana ide ini muncul?

Inspirasinya datang dari adegan regenerasi sel dalam film fiksi ilmiah. Bayangkan sebuah mesin di tempat yang jauh mampu membangun kembali suatu benda. Mesin itu sudah punya bahan baku di sekelilingnya. Yang perlu diketahuinya adalah bahan mana yang harus diambil, berapa banyak, dan bagaimana menyusunnya agar setiap bagian kembali ke tempat yang tepat.

Sekarang bayangkan benda itu adalah sebuah file. Kalau kita bisa membacakan petunjuk kepada komputer di tempat lain, **bisakah komputer itu membuat objek yang persis sama, seluruhnya dari bahan lokal, hanya dengan mengikuti petunjuk kita?**

Dalam ruang lingkup DRT saat ini, identitas objek ditentukan oleh seluruh isi file. Kalau yang dikirim sebuah foto, dua gambar yang tampak sama di layar masih bisa menyimpan data yang berbeda. Misalnya, tanggal pengambilan yang tersimpan di dalam foto bisa berubah. Bagi DRT, satu perbedaan sekecil itu pun berarti regenerasi identik belum tercapai.

## Dua orang, dua buku resep, satu pesan

Kamu dan temanmu mempunyai buku masak dengan edisi dan nomor halaman yang sama. Kamu ingin meminta temanmu membeli ikan di pasar pukul tujuh. Buku itu memuat tiga baris berikut.

| Halaman | Isi buku masak | Bagian yang tersedia |
|---|---|---|
| 8 | BELI IKAN DI PASAR. | Kata ke-1 hingga ke-4 |
| 21 | DIAMKAN SELAMA SATU JAM. | Kata ke-4 |
| 34 | BAGI MENJADI TUJUH BAGIAN. | Kata ke-3 |

Kamu tidak perlu mengirim kata-kata dari pesan itu. Berikan petunjuk berikut:

1. Ambil kata ke-1 hingga ke-4 dari halaman 8, tanpa tanda titik.
2. Ambil kata ke-4 dari halaman 21 tanpa tanda titik, lalu kata ke-3 dari halaman 34.
3. Gunakan spasi dari halaman 8 untuk memisahkan setiap kata, lalu ambil tanda titik pada akhir baris halaman 8.

Temanmu akan membangun pesan ini dari bukunya sendiri:

> **BELI IKAN DI PASAR JAM TUJUH.**

Buku masak itu tidak pernah memuat pesan lengkap tersebut. Semua unsur pesan, termasuk spasi dan tanda titik, diambil dari buku yang sudah dimiliki temanmu. Kamu hanya memberikan lokasi dan aturan penyusunan. Inilah contoh sederhana regenerasi murni.

Contoh ini dapat dijalankan dengan [kamus tiga baris](examples/kamus_v8.txt) dan [pesan target](examples/pesan_v8.txt). V8 membaca potongan byte, jadi pembagian potongannya bisa berbeda dari pembagian kata di atas. Program menyusun semua 30 byte termasuk baris baru di akhir dari lima rujukan. Resep lengkapnya 113 byte.

## Apa yang berpindah di antara dua komputer?

Di komputer, satuan kecil penyusun file disebut *byte*. Program bisa mencari urutan byte yang sama di dua file, meskipun yang satu berisi gambar dan yang lain berisi huruf untuk menampilkan tulisan. Program cukup mengetahui posisi awal dan panjang bagian yang cocok.

Dalam proyek ini, **kamus** adalah nama untuk bahan yang sengaja dipilih dan sudah tersedia di kedua sisi. Kamus bisa berupa satu file lama, kumpulan font, atau bahkan skrip DRT itu sendiri. **Resep** dalam regenerasi murni adalah petunjuk untuk mengambil, mengolah, dan menyusun bahan tersebut. Resep tidak menyediakan potongan isi file sumber sebagai pengganti bahan yang tidak ditemukan.

```mermaid
flowchart TD
    A["File asli di komputer A"] --> C["Cari cara membentuk seluruh isi"]
    D["Kamus milik A"] --> C
    C --> R["Resep: lokasi dan aturan penyusunan"]
    R -->|"Dikirim ke komputer B"| B["Susun file di komputer B"]
    E["Kamus identik milik B"] --> B
    B --> F["Salinan dengan isi yang sama persis"]
```

Komputer B sudah memiliki kamusnya sebelum menerima resep. Setelah menerima resep yang lengkap, ia tidak perlu lagi membuka file asli di komputer A. File di A tetap utuh, dan B membentuk salinan melalui proses lokal. Urutan langkah yang jelas membuat B tahu persis apa yang harus ditulis, tanpa perlu menebak.

### Apa maksudnya objek baru yang identik?

Ada dua hal yang dapat dibedakan. **Identitas isi** menjawab apakah hasilnya sama persis dengan file sumber. **Cara pembentukan** menjelaskan dari mana setiap bagian hasil diperoleh.

File yang dibentuk di B merupakan instans baru dengan isi yang identik. Dalam regenerasi murni, seluruh hasil harus berasal dari elemen lokal yang telah tersedia, melalui instruksi konstruksi. Sekadar menghasilkan file baru di B belum menunjukkan keberhasilan DRT.

Misalnya, mengirim foto melalui email juga akan menciptakan salinan baru di komputer penerima, tetapi bahan pembentuknya adalah isi foto yang dikirim melalui jaringan. Dalam regenerasi murni, foto dibangun menggunakan bahan yang sudah dimiliki B sebelum resep diterima, bukan dari isi foto yang dikirim dalam bentuk mentah, Base64, atau muatan terkompresi.

Apabila sumber memuat metadata internal seperti EXIF, komentar, atau tanggal yang tersimpan di dalam file, hasil regenerasi identik harus mempertahankannya. DRT tidak bertujuan menghapus jejak asal, membersihkan metadata, atau membuat variasi dari objek sumber.

### Kalau kedua komputer punya bahan yang sama, mengapa masih perlu resep?

Perhatikan dua kata ini. **KASUR** dan **RUSAK** memakai lima huruf yang sama, masing-masing satu kali. Kalau kamu hanya diberi kumpulan hurufnya, bagaimana kamu tahu kata mana yang dimaksud?

Komputer menghadapi masalah yang sama. Waktu yang panjang mungkin cukup untuk mencoba berbagai susunan. Komputer tetap perlu informasi untuk memilih susunan yang benar. Semakin mudah susunan itu dijelaskan, semakin pendek resep yang mungkin kita temukan.

## Apa yang ingin dicapai DRT?

Bayangkan dua laboratorium, satu di Bumi dan satu di Mars. Keduanya memiliki persediaan kepingan berwarna dengan bentuk dan ukuran yang sama, yang biasa digunakan untuk berbagai keperluan.

Laboratorium di Bumi menyusun kepingan tersebut menjadi sebuah mosaik dengan bentuk yang belum pernah dibuat sebelumnya. Laboratorium di Mars belum pernah melihat mosaik itu dan tidak memiliki salinannya. Namun, seluruh jenis kepingan yang dibutuhkan sudah tersedia di sana, tersebar di antara persediaan dan benda-benda lain.

Bagaimana jika laboratorium di Bumi hanya memberikan petunjuk tentang kepingan mana yang harus dipilih, bagaimana kepingan itu diatur, dan di mana masing-masing harus ditempatkan? Laboratorium di Mars kemudian membangun mosaik sendiri menggunakan bahan yang sudah ada di sana. Mosaik asli tetap berada di Bumi, sementara di Mars terbentuk sebuah objek baru dengan susunan yang identik.

**Inilah visi DRT: meregenerasi seluruh objek di lokasi lain dengan elemen yang telah tersedia di lokasi tersebut, tanpa mengirim bagian dari objek asli sebagai bahan.**

Dalam dunia digital, mosaik itu dapat berupa file apa pun. Kepingan-kepingannya adalah elemen data yang tersebar di dalam file lokal, seperti font, program, dan dokumen yang mungkin sama sekali tidak berkaitan dengan objek sumber. Resep menentukan bagaimana elemen tersebut diambil, diolah, dan disusun kembali agar hasilnya identik hingga setiap byte.

Pertanyaan utama penelitian ini adalah bagaimana seluruh objek dapat dibentuk dari sumber daya lokal dan aturan pembentukan, meskipun penerima belum pernah memiliki objek aslinya. Resep tetap harus membawa informasi yang menentukan susunan yang benar, tetapi tidak boleh menyisipkan potongan isi sumber sebagai bahan baru. Jika cara pembentukannya belum ditemukan, percobaan regenerasi murni dinyatakan belum berhasil.

Ilustrasi ini tidak bergantung pada kondisi jaringan atau jarak antarkomputer. Regenerasi tetap menjadi tujuan utama, bahkan apabila proses pencarian resep dan pembentukannya membutuhkan waktu lebih lama. Jika pada akhirnya resep menjadi lebih kecil daripada file asli, hal itu merupakan salah satu indikator efektivitas pendekatan ini, bukan satu-satunya tujuan.

## Pure Regeneration Mode

Regenerasi murni adalah tujuan penelitian DRT sejak awal. Istilah ini menjelaskan batas yang harus dipenuhi oleh metode konstruksi, terlepas dari besar kecilnya resep.

### Prinsip regenerasi murni

1. **Pilih bahan secara independen.** Untuk uji konfirmasi, tetapkan kamus sebelum memilih target dan catat sidiknya. Kedua komputer memakai kamus identik. Pisahkan uji eksplorasi jika kamus dipilih setelah melihat hasil awal. Hindari menambahkan isi target ke kamus.
2. **Resep hanya berperan sebagai instruksi.** Isinya dapat berupa alamat, panjang, urutan, jumlah pengulangan, atau parameter aturan konstruksi yang telah disepakati. Tidak ada operasi yang langsung menambahkan isi target sebagai data literal, termasuk literal yang disamarkan melalui Base64, enkripsi, atau kompresi.
3. **Seluruh hasil bersumber dari elemen lokal.** Penerima memilih, menggunakan kembali, menyusun, atau mengolah elemen kamus melalui aturan tetap. Transformasi tidak boleh dipakai sebagai celah untuk memasukkan potongan target sebagai parameter data baru.
4. **Identitas harus sempurna.** Hasil wajib cocok dengan file asli hingga setiap byte, termasuk metadata yang menjadi bagian dari isi file.
5. **Tidak ada jalur cadangan yang mengirim isi asli.** Apabila resep murni belum ditemukan, proses belum memenuhi kriteria DRT murni. Hasil hibrida dapat dicatat sebagai pembanding eksperimen.
6. **Efisiensi dinilai terpisah.** Resep boleh lebih besar dari sumber dan pencariannya boleh lama. Hal itu belum tentu berguna secara praktis, tetapi tidak menggugurkan regenerasi murni jika syarat konstruksinya terpenuhi.

### Apakah file acak juga bisa diregenerasi?

Bayangkan kamus yang berisi nilai 0 sampai 255 secara berurutan. Jika angka 72 berada di alamat 72, satu alamat per byte bisa menghasilkan daftar yang persis sama dengan isi file. Mengacak urutan kamus hanya mengganti kode untuk setiap nilai. V8 memakai rujukan satu byte sebagai kontrol pengukuran saja. Pembaca resep menolaknya.

V8 menerima batas minimal 2, 4, atau 8 byte per rujukan. Nilai tersebut adalah parameter eksperimen. Jika kamus memuat semua pasangan byte, alamat pasangan juga bisa berfungsi sebagai kode pengganti. Itu sebabnya hasil dilaporkan untuk beberapa batas sekaligus.

V8 mencari potongan pada byte asli. Eksperimen Base64 sebelumnya tetap tersedia sebagai pembanding. Resep memberi tahu penerima susunan yang benar, sehingga informasi tentang target tetap berpindah.

### Regenerasi murni dan eksperimen hibrida

| Aspek | DRT V8 · Pure Regeneration Mode | V1–V7 (eksperimen pendahuluan) |
|---|---|---|
| Bahan pembentuk | Seluruhnya berasal dari sumber daya lokal | Dapat menggabungkan bahan lokal dengan data sumber |
| Isi resep | Alamat, panjang, jumlah salinan, dan data pemeriksaan | Petunjuk, parameter, model, dan dapat memuat literal |
| Ketika pemetaan tidak ditemukan | Percobaan belum berhasil | Boleh memakai metode cadangan atau data asli |
| Ukuran resep | Boleh melebihi sumber | Pencarian mengutamakan ukuran paket yang kecil |
| Status | Prototipe dengan operasi salin dan ulangi | Program dan hasil pengujian terdokumentasi |

V1–V7 membantu mempelajari pemetaan, kekuatan pola, koreksi, biaya alamat, dan potensi kamus bersama. Keberhasilan pemulihan file pada versi lama tidak otomatis membuktikan keberhasilan regenerasi murni.

### Apa hubungannya dengan kompresi?

DRT mengutamakan asal bahan pembentuk objek. Dalam transfer biasa, isi objek dikirim. Dalam kompresi lossless biasa, isi diwakili oleh kode yang memungkinkan pemulihan persis. Sejumlah teknik kompresi dengan informasi bersama dan pengodean berbasis kamus telah menggunakan konsep rujukan yang beririsan dengan DRT.

Regenerasi murni dapat mengompresi daftar instruksi selama daftar tersebut tetap tidak memuat muatan isi target. Namun, label “instruksi” tidak menghilangkan informasi mengenai target. Resep yang terdiri dari satu alamat per byte saja secara matematis mirip pengodean substitusi. DRT tidak mengklaim melampaui batas teori informasi, menghapus jejak informasi target, atau membuktikan kebaruan ilmiah hanya karena tidak mengirim literal.

## Bagaimana keberhasilan DRT diukur?

Keberhasilan utama menuntut dua syarat sekaligus: identitas isi yang sempurna dan pembentukan seluruh isi dari elemen lokal tanpa literal target. Efisiensi pengiriman dan biaya komputasi kemudian menentukan nilai praktisnya.

| Aspek | Pertanyaan penelitian | Cara menilainya |
|---|---|---|
| Ketepatan identitas | Apakah objek yang dihasilkan sama persis? | Bandingkan setiap byte dengan file sumber. Laporkan jumlah file yang pulih identik terhadap seluruh percobaan. |
| Kemurnian regenerasi | Apakah seluruh hasil dibentuk dari elemen lokal tanpa data literal target? | Audit format dan operasi pembentuk. Pastikan tidak ada muatan target langsung maupun terkompresi, dan semua byte hasil dapat ditelusuri ke kamus atau operasi yang sah atasnya. |
| Pemanfaatan sumber daya lokal | Seberapa efektif bahan yang sudah tersedia digunakan? | Catat rentang kamus, pengulangan, transformasi dan kontribusi setiap metode. Bandingkan manfaat kamus yang benar-benar bersama dengan acuan pembanding. |
| Kemandirian proses pemulihan | Dapatkah penerima membentuk file menggunakan resep dan sumber daya lokalnya saja? | Jalankan penerima tanpa akses ke file sumber. Pastikan seluruh input tambahan tercatat. |
| Reproduksibilitas | Apakah kondisi awal dan instruksi yang sama menghasilkan isi identik? | Ulangi pemulihan pada lingkungan komputasi berbeda dengan resep dan sumber daya yang sama. |
| Efisiensi | Apakah manfaatnya sepadan dengan pekerjaan yang diperlukan? | Hitung ukuran resep, biaya menyiapkan kamus dan program, waktu, serta kebutuhan memori. |

Ketepatan isi dan kemurnian konstruksi merupakan syarat mutlak. Ukuran resep saja tidak menunjukkan asal bahan pembentuk. Kemandirian pemulihan juga berlaku pada banyak sistem kompresi, sehingga manfaat khusus kamus lokal perlu diukur secara terpisah.

**Status pengukuran.** V8 menghitung cakupan maksimum tanpa tumpang tindih, memeriksa kecocokan hasil, dan menyediakan jejak rujukan. Pengujian memakai dua proses di satu mesin. Pengukuran RAM dan pengujian di dua komputer fisik masih terbuka.

## Eksperimen terdahulu tentang susunan kamus

Satu percobaan memakai target tetap berukuran **4.096 byte**. Kami menyiapkan tiga kamus berukuran sama. Setiap jenis byte muncul sama banyak di ketiga kamus. Yang berubah hanya susunannya. Pada setiap putaran, A dan B memakai salinan kamus yang identik.

| Kondisi bahan yang tersedia | Posisi yang cocok | Hasil regenerasi | Ukuran resep |
|---|---:|---|---:|
| Seluruh target ada dalam satu rentang kamus | 4.096 | **Identik** | 35 byte |
| Sebanyak 41 posisi dalam rentang itu ditukar dengan bagian lain | 4.055 | **Identik** | 169 byte |
| Seluruh isi kamus diacak | 9 | **Identik** | 4.129 byte |

Kolom posisi cocok dihitung pada rentang target yang sama di setiap kamus. Pada kondisi pertama, petunjuknya cukup singkat, seperti meminta teman membuka satu halaman. Pada kondisi kedua, penerima juga perlu tahu apa yang harus diperbaiki. Pada kondisi terakhir, tidak ditemukan resep yang menguntungkan. Ukuran paket akhirnya setara dengan seluruh data sumber ditambah header, sehingga **33 byte lebih besar** daripada file asli.

Ketiga keluaran mencapai ketepatan isi dalam eksperimen pendahuluan. Kondisi ketiga memakai paket setara data asli beserta header dan tidak memenuhi kriteria regenerasi murni. Kondisi lain belum diaudit menggunakan aturan murni yang ketat. Ini memperlihatkan mengapa kesamaan elemen dan keberhasilan pemulihan belum cukup untuk membuktikan manfaat regenerasi berbasis kamus. [Lihat data percobaan](reports/control.csv).

## Sampai mana penelitian ini?

### Hasil V13

Pengujian memakai 11 file acak, dua bentuk blok dan empat mode. Seluruh 88 hasil identik hingga setiap byte. Tabel menampilkan paket lengkap terkecil tiap versi pada sampel yang sama.

| Asli | V12 (byte) | V13 (byte) | Tambahan V13 dari asli |
|---|---:|---:|---:|
| 1 KiB | 1.242 | 1.133 | +109 B |
| 4 KiB | 4.545 | 4.205 | +109 B |
| 16 KiB | 17.699 | 16.493 | +109 B |
| 64 KiB | 69.646 | 65.645 | +109 B |
| 128 KiB | 138.852 | 131.180 | +108 B |
| 256 KiB | 277.400 | 262.253 | +109 B |
| 512 KiB | 554.218 | 524.396 | +108 B |
| 1 MiB | 1.107.455 | 1.048.685 | +109 B |
| 2 MiB | 2.213.982 | 2.097.260 | +108 B |
| 4 MiB | 4.427.556 | 4.194.413 | +109 B |
| 8 MiB | 8.854.329 | 8.388.716 | +108 B |

Setiap nomor memakai 24 bit untuk empat simbol Base64. Paket terkecil hanya memakai nomor blok. Aturan yang menggerakkan kedua alamat, dengan atau tanpa rotasi hasil sebelumnya, paling panjang cocok untuk dua blok berurutan. Penghematan terhadap V12 berasal dari penomoran. Tambahan 108–109 byte terdiri dari header 107 byte dan pembulatan blok terakhir. [Metode dan batas kesimpulan](reports/hasil_v13.md) · [Data lengkap](reports/v13.csv).

### Hasil V12

V11-B mencari dua barisan aritmetika sekaligus. V12 membolehkan satu alamat bergerak bebas dan mencatat biayanya. Mode a3 memprediksi alamat font (A) dan b3 memprediksi alamat wallpaper (B), mulai dari tiga blok berurutan. Mode a4 dan b4 hanya menyimpan barisan yang panjangnya minimal empat. Mode plain memakai pasangan alamat biasa. Ketika ada beberapa pilihan, program memilih paket terkecil untuk bentuk blok yang diminta.

| Target | Blok | Asli (byte) | V11-B terbaik (byte) | Mode V12 | V12 terbaik (byte) |
|---|---|---:|---:|---|---:|
| Stocks.csv | 2×2 | 67.924 | 70.163 | b4 | 70.112 |
| GPL-3 | 2×2 | 35.149 | 39.267 | b3 | 37.580 |
| china.jpg | 2×2 | 196.653 | 219.615 | b3 | 208.236 |
| Acak OS | 2×2 | 1.048.576 | 1.169.799 | b3 | 1.107.507 |
| Stocks.csv | 1×4 | 67.924 | 55.837 | plain | 55.837 |
| GPL-3 | 1×4 | 35.149 | 28.331 | plain | 28.331 |
| china.jpg | 1×4 | 196.653 | 219.227 | b3 | 208.118 |
| Acak OS | 1×4 | 1.048.576 | 1.169.811 | b3 | 1.107.485 |

**Pada data acak 1×4, 287.130 dari 349.526 blok (82,15%) masuk ke dalam barisan alamat wallpaper.** Karena dua alamat pertama setiap barisan tetap disimpan, penerima menghitung sendiri 95.832 alamat wallpaper (27,42% dari seluruh blok). Barisan terpanjang hanya empat blok. Dengan 95.649 rumus pendek, biaya mencatat letak dan panjang rumus sangat berpengaruh. Memadatkan catatan tersebut menghemat 70.991 byte pada b3. Paket akhirnya 62.326 byte lebih kecil dari V11-B untuk bentuk yang sama dan masih 58.909 byte lebih besar dari file asli.

Jika diambil ukuran terkecil dari kedua bentuk, V12 memperbaiki hasil foto dan data acak. Pada CSV dan lisensi, hasil terbaik tetap berasal dari pasangan biasa. Semua 100 pemulihan identik byte demi byte pada satu mesin. [Rincian biaya, kontrol dan batas kesimpulan](reports/hasil_v12.md) · [Data V12](reports/v12.csv).

### Hasil V11-B

Jika sebuah blok bisa dihasilkan oleh banyak pasangan, bisakah kita memilih alamat yang membentuk barisan? V11-B mencari dua alamat awal dan dua langkah tetap untuk setidaknya tiga blok berurutan. Setiap pasangan yang dihasilkan harus tepat. Blok di luar rumus tetap memakai pasangan alamat lokal. Bila satu blok tidak memiliki pasangan, program menolak membuat paket.

**Contoh terkontrol.** Kami sengaja membangun target 12.288 byte dengan alamat A mulai dari 4.000 dan naik satu, sementara B mulai dari 6.000 dan turun satu. Pengirim hanya diberi target dan kedua bahan. Setelah mengganti 3.820 pilihan alamat, pencari menemukan kembali satu rumus untuk 4.096 blok. Paket turun dari 13.855 menjadi **119 byte**. Setelah urutan blok target diacak, jumlah pilihan tetap sama dan tak ada rumus yang ditemukan. Paketnya 13.851 byte.

**Empat file historis.** Kolom pertama setelah bentuk blok memakai pasangan pertama tanpa rumus. Dua kolom berikutnya menerapkan rumus pada pasangan pertama atau membolehkan pilihan alternatif. Kolom terakhir menghitung blok yang dicakup rumus dengan setidaknya satu alamat berubah. Pengulangan pasangan yang sama tidak masuk hitungan ini.

| Target | Blok | V10-D (byte) | Rumus pada pasangan pertama (byte) | Rumus dengan alternatif (byte) | Blok dengan alamat bergerak |
|---|---|---:|---:|---:|---:|
| Stocks.csv | 2×2 | 70.163 | 70.163 | 70.163 | 0 |
| GPL-3 | 2×2 | 39.267 | 39.267 | 39.267 | 0 |
| china.jpg | 2×2 | 219.615 | 219.617 | 219.620 | 3 |
| Acak OS | 2×2 | 1.169.799 | 1.169.799 | 1.169.819 | 9 |
| Stocks.csv | 1×4 | 55.837 | 56.500 | 56.447 | 3 |
| GPL-3 | 1×4 | 28.331 | 28.370 | 28.370 | 0 |
| china.jpg | 1×4 | 219.227 | 219.247 | 219.247 | 0 |
| Acak OS | 1×4 | 1.169.811 | 1.169.811 | 1.169.827 | 15 |

Semua paket menghasilkan file identik. **Tidak ada penghematan terhadap V10-D pada empat file ini**, termasuk setelah kedua bahan diacak. Pada data acak 1×4, rumus baru hanya mencakup 15 dari 349.526 blok. Menyimpan lima rumus pendek itu menambah 16 byte. Mode otomatis memilih paket tanpa rumus pada semua konfigurasi historis. [Cara kerja, perhitungan biaya dan keterbatasan](reports/hasil_v11b.md) · [Data V11-B](reports/v11b.csv).

### Hasil V10-D

V10-D menata simbol Base64 menjadi baris selebar 96 kolom. Untuk setiap blok target, pengirim mencari **dua nomor blok lokal**. Penerima menjumlahkan angka yang letaknya sama pada kedua blok. Hitungan kembali ke nol setiap mencapai 64. Misalnya, 53 ditambah 18 menghasilkan 7. Satu pasangan alamat membentuk beberapa simbol sekaligus. Tidak ada angka koreksi per sel. Satu blok yang gagal membuat program menolak menerbitkan resep.

| Target | Asli (byte) | Resep V9 (byte) | Resep V10-D 2×2 (byte) | Cakupan 2×3 | Cakupan 3×3 |
|---|---:|---:|---:|---:|---:|
| Stocks.csv | 67.924 | 52.526 | 70.163 | 0,822% | 0% |
| GPL-3 | 35.149 | 32.722 | 39.267 | 0,704% | 0% |
| china.jpg | 196.653 | 198.665 | 219.615 | 0,779% | 0% |
| Acak OS | 1.048.576 | 1.058.197 | 1.169.799 | 0,748% | 0% |

**Keempat hasil 2×2 identik hingga setiap byte.** Pada foto, tabel font saja mencakup 970 dari 262.204 simbol dan wallpaper saja 204 simbol. Penjumlahan keduanya mencakup seluruh foto. Jumlah pilihan pasangan jauh lebih besar daripada jumlah blok tiap tabel. Bahkan setelah kedua bahan diacak, seluruh target tetap pulih dengan resep baru untuk 2×2.

Dengan demikian, penerima memang memakai dua bahan lokal. Informasi tentang susunan foto tetap dibawa oleh pilihan alamat. Semua resep 2×2 lebih besar dari V9. Dengan empat simbol sebaris (1×4), resep GPL-3 turun menjadi **28.331 byte** dibanding 32.722 byte pada V9. Pada tiga file lainnya, V9 tetap lebih kecil. [Perbandingan dengan empat simbol sebaris, kontrol sintetis dan batas kesimpulan](reports/hasil_v10d.md) · [Data V10-D](reports/v10d.csv).

### Hasil V9

Setelah V8, muncul pertanyaan baru. Jika kamus hanya berfungsi sebagai alamat simbol, apakah file eksternal masih diperlukan? V9 memakai 64 karakter standar Base64 yang sudah tersedia dalam program. Setiap elemen memiliki ID dari 0 sampai 63. Resep menjelaskan tempat setiap elemen harus diletakkan. Tanda padding Base64 dipulihkan dari panjang target.

Sebagai ilustrasi, posisi karakter A dalam `ABACABAC` adalah 0, 2, 4, dan 6 (indeks mulai dari nol). Keempat posisi dapat dinyatakan dengan rumus 2n untuk n = 0 sampai 3. Program V9 mencari pola jarak yang sama, pola periodik, delta posisi dan kode Rice. Ia juga menguji posisi relatif terhadap slot yang belum terisi dan kompresi aliran angka. Sebanyak 48 kandidat diuji untuk setiap sampel.

| Target | Asli (byte) | V7 (byte) | V8 wallpaper (byte) | V9 tanpa kompresi tambahan | V9 terbaik (byte) |
|---|---:|---:|---:|---:|---:|
| CSV | 67.924 | 8.428 | 238.185 | 53.930 | 52.526 |
| GPL-3 | 35.149 | 9.349 | 124.257 | 32.729 | 32.722 |
| JPEG | 196.653 | 170.048 | 709.081 | 198.967 | 198.665 |
| Acak OS | 1.048.576 | 1.048.609 | 3.789.361 | 1.058.591 | 1.058.197 |
| Pola periodik | 786.432 | — | — | 62 | 62 |
| Pola dengan koreksi berkala | 786.432 | — | — | 1.373 | 124 |

**Seluruh sampel pulih identik.** Angka V7 dan V8 berasal dari laporan historis, sedangkan dua pola terakhir merupakan kontrol baru. V9 mengurangi biaya pemetaan dibanding V8 untuk semua sampel historis, tanpa file acuan eksternal. V7 masih menghasilkan resep lebih kecil pada keempat file tersebut. Kompresor umum juga lebih efisien pada sampel historis. Khusus data acak, V9 menurunkan biaya resep 72,07% dari V8 wallpaper, tetapi masih 0,92% di atas ukuran asli.

V9 menunjukkan bahwa sebagian struktur posisi dapat dijelaskan dengan angka yang ringkas. Karena alfabetnya tetap, tidak ada informasi khusus target di dalam kamus. Resep posisi tetap menyampaikan informasi susunan. Regenerasi identik dan efektivitas ukuran dinilai terpisah. [Metode, pembanding kompresor, dan batas penelitian](reports/hasil_v9.md) · [Data V9](reports/v9.csv).

### Hasil V8

V8 hanya boleh mengambil potongan kamus dan mengulanginya. Parameter **k** menentukan panjang minimum setiap potongan. Jika tersisa satu byte saja, V8 melaporkan kekurangannya dan tidak membuat resep. Tabel menunjukkan hasil pada **k = 2**. Setiap angka ukuran resep berarti hasil sudah dibandingkan byte demi byte oleh penguji.

| Target | Ukuran asli (byte) | Kamus font · resep (byte) | Kamus wallpaper · resep (byte) |
|---|---:|---:|---:|
| Stocks.csv | 67.924 | 186.265 | 238.185 |
| Lisensi GPL-3 | 35.149 | 96.641 | 124.257 |
| china.jpg | 196.653 | Kurang 1 byte | 709.081 |
| Data acak OS | 1.048.576 | Kurang 1 byte | 3.789.361 |

**Mengapa hasilnya berbeda?** Kamus font berisi 65.517 pasangan byte unik. Wallpaper PNG bawaan sistem memuat semua 65.536 pasangan. Dengan wallpaper itu, setiap file yang panjangnya genap bisa disusun dua byte demi dua byte. Untuk file ganjil, penerima juga memerlukan potongan ganjil yang cocok. Resep data acak mencapai 3,61 kali ukuran sumber. Seluruh byte keluaran berasal dari kamus, sementara daftar alamat tetap membawa informasi susunannya.

Pada **k = 4 dan k = 8**, tidak ada sampel utama yang pulih utuh dengan kedua kamus. Cakupan data acak dari wallpaper turun dari 100% menjadi 0,373268% lalu 0%. Wallpaper dipilih sebagai percobaan tambahan setelah melihat hasil awal kamus font. Hasil ini berlaku untuk bahan dan aturan yang diuji. [Baca analisis dan metode](reports/hasil_v8.md) atau [lihat seluruh angka](reports/v8.csv).

### Hasil historis V7

**Peta Base64 V7 sudah bisa membuat resep dan memulihkan file secara lokal dengan pendekatan hibrida.** Ini adalah hasil eksplorasi metode, bukan klaim bahwa tujuan Pure Regeneration Mode telah tercapai. Pengujian awal menyimulasikan dua komputer lewat proses dan folder terpisah di satu mesin Linux. Pengguna masih memindahkan paket sendiri. Program memulihkan seluruh isi file, termasuk informasi yang tersimpan di dalamnya. Nama file, izin akses, dan waktu modifikasi yang dicatat sistem operasi berada di luar cakupan.

#### Ketepatan hasil V7

Keempat sampel utama dapat dikembalikan ke isi aslinya secara identik (4 dari 4). Penerima menggunakan resep serta kamus identik di direktori terpisah. Pengujian belum dilakukan pada dua komputer fisik yang berbeda. Angka 4 dari 4 mengukur pemulihan identik, bukan tingkat keberhasilan regenerasi murni.

#### Ukuran paket V6 dan V7

| Sampel | Pulih identik (uji pendahuluan) | Ukuran asli | Resep V6 | Resep V7 | Selisih dari asli |
|---|---|---:|---:|---:|---:|
| Tabel angka, Stocks.csv | Ya | 67.924 | 37.519 | 8.428 | −87,59% |
| Teks lisensi GPL-3 | Ya | 35.149 | 21.397 | 9.349 | −73,40% |
| Foto, china.jpg | Ya | 196.653 | 196.278 | 170.048 | −13,53% |
| Data acak dari sistem operasi | Ya | 1.048.576 | 1.048.613 | 1.048.609 | +33 byte |

Semua angka ukuran dalam byte. Kedua sisi sudah memiliki program dan kamus font 16 MiB. Angka ini mendokumentasikan biaya resep selama [percobaan V7](reports/hasil_peta_v7.md). Penghematan tidak langsung menunjukkan berapa persen objek dibentuk dari isi kamus. Khusus sampel acak, paket V7 berisi data asli dan header 33 byte. Sampel tersebut pulih identik, tetapi tidak berhasil dalam pengertian regenerasi murni. Hasil lain belum diperiksa dengan audit kemurnian yang ketat.

**Berapa banyak yang benar-benar terbantu oleh kamus?** Pada teks GPL-3, konfigurasi yang sama menghasilkan 9.707 byte tanpa contoh tulisan dari font dan 9.349 byte dengan contoh tersebut. Kamus membantu menghemat **358 byte**. Sebagian font ternyata memuat kalimat lisensi yang mirip. Pada tabel angka dan JPEG, penghematan terbesar berasal dari cara program membaca pola di dalam file itu sendiri.

### Contoh pembanding: ketika bahan lokal sudah terkait dengan target

Dalam [percobaan Resep64 V3](reports/hasil_uji_resep64_v3.md), laporan lama berukuran **66.557 byte**. Versi lengkapnya, dengan sembilan baris tambahan, menjadi **67.924 byte**. Dengan laporan lama di kedua sisi, resep untuk menghasilkan versi lengkap hanya **487 byte**, termasuk petunjuk dan tambahan data yang telah dipadatkan.

Percobaan hibrida ini memberi acuan ketika hubungan antara bahan lokal dan target sudah jelas; tambahan data yang dipadatkan masih diperbolehkan pada tahap itu. Tantangan utama DRT adalah menemukan cara meregenerasi objek ketika penerima belum memiliki versi sebelumnya dan bahan yang tersedia berasal dari file yang tidak berkaitan.

### Batas penelitian dan tahap berikutnya

Fase 1 berawal dari percobaan memecah dan menyusun kembali file. Pada V13, penerima berhasil menggunakan katalog dari dua bahan lokal untuk membentuk ulang kesebelas file acak yang diuji secara identik. Setiap nomor blok sepanjang 24 bit masih membawa informasi sebanyak blok yang diwakilinya. Untuk alfabet/kamus dan program yang tetap, jumlah resep pendek lebih sedikit daripada jumlah kemungkinan file. Karena itu, tidak ada jaminan semua resep akan lebih kecil. [Riwayat hingga V7](docs/RIWAYAT.md).

Fase 2 akan mengkaji pertanyaan baru di repositori terpisah. Bisakah sel-sel digital tumbuh dari kondisi awal dengan mengikuti sejumlah aturan lokal hingga menghasilkan file yang identik dengan target, byte demi byte?

---

## Mulai dengan contoh yang tersedia

### Menjalankan DRT V13

Eksperimen ini memerlukan kompiler C++20 bernama `c++`, Python dan NumPy. Siapkan dua file lokal dengan cukup banyak blok berbeda. Pengirim membutuhkan RAM lebih dari 2 GiB. Perintah ini membuat sampel acak baru dari 1 KiB sampai 8 MiB. Hilangkan `--compare-v12` untuk menjalankan V13 saja.

```bash
python3 -m pip install numpy==2.3.5
python3 tools/benchmark_v13.py font.bin wallpaper.png --compare-v12 > v13.csv
```

### Menjalankan DRT V12

Gunakan direktori demo baru. Pengirim memerlukan Python, NumPy dan kompiler C++17 bernama `c++`. Penerima cukup memiliki Python, NumPy, modul `drt_v10d.py`, `drt_v11b.py`, `drt_v12.py`, kedua bahan dan paket. Contoh berikut telah diuji dengan Python 3.12.16.

```bash
python3 -m pip install numpy==2.3.5
python3 tools/benchmark_v12.py --demo-dir demo12 > demo12.csv
python3 drt_v12.py buat demo12/predict_a demo12/a demo12/b demo12/paket --shape 1x4
python3 drt_v12.py audit demo12/paket demo12/a demo12/b
python3 drt_v12.py pulihkan demo12/paket demo12/a demo12/b demo12/hasil
cmp demo12/predict_a demo12/hasil
```

Audit menunjukkan 4.096 blok dengan alamat A mulai dari 4.000 dan langkah +1. Untuk setiap blok tersebut, alamat B disimpan dengan 14 bit. Contoh ini sengaja dibuat mengikuti rumus. Untuk file sendiri, pilih `--shape 1x4` atau `--shape 2x2`. Opsi `--mode best` aktif secara default. Bila ada blok tanpa pasangan, kode keluar 2 dan program tidak menulis paket.

### Menjalankan DRT V11-B

Jalankan dari akar repositori. Pengirim memerlukan Python, NumPy dan kompiler C++17 yang tersedia sebagai `c++`. Program mengompilasi pencari di direktori sementara. Penerima hanya memerlukan Python, NumPy, `drt_v10d.py`, `drt_v11b.py`, kedua bahan dan paket. Uji ini memakai Python 3.12.16 dan direktori contoh baru.

```bash
python3 -m pip install numpy==2.3.5
python3 tools/benchmark_v11b.py --demo-dir demo11 > demo11.csv
python3 drt_v11b.py buat demo11/formula demo11/a demo11/b demo11/paket --shape 1x4 --mode alt
python3 drt_v11b.py audit demo11/paket demo11/a demo11/b
python3 drt_v11b.py pulihkan demo11/paket demo11/a demo11/b demo11/hasil
cmp demo11/formula demo11/hasil
```

Audit menunjukkan alamat awal 4.000 dan 6.000, langkah +1 dan −1, serta panjang 4.096 blok. Ganti `demo11/formula` dengan `demo11/permuted` dan gunakan nama paket baru untuk mencoba urutan acak. Untuk file lain, hilangkan `--mode alt` agar program otomatis memilih paket terkecil dari tiga kandidat yang diuji. Kode keluar 2 berarti ada blok yang belum bisa dibentuk dan tidak ada paket yang ditulis.

### Menjalankan DRT V10-D

Contoh sintetis berikut membuat dua bahan kecil serta target yang sengaja dibangun dari keduanya. Gunakan direktori baru untuk demo. Pengujian memakai Python 3.12 dan NumPy 2.3.5.

```bash
python3 -m pip install numpy==2.3.5
python3 tools/benchmark_v10d.py --demo-dir demo10 > demo10.csv
python3 drt_v10d.py buat demo10/demo demo10/a demo10/b demo10/paket --shape 3x3
python3 drt_v10d.py pulihkan demo10/paket demo10/a demo10/b demo10/hasil
cmp demo10/demo demo10/hasil
python3 drt_v10d.py audit demo10/paket demo10/a demo10/b > demo10/audit.jsonl
```

Hasil yang diharapkan adalah file identik 6.912 byte dari resep 134 byte. Perintah `audit` mencatat kedua alamat untuk setiap blok. Ganti `demo10/demo` pada perintah `buat` dengan `demo10/gap` dan gunakan nama keluaran baru untuk mencoba satu simbol yang berubah. Program mengembalikan kode 2 tanpa menulis resep. Untuk file sendiri, gunakan `--shape 2x2` dengan dua bahan identik di kedua sisi. Lihat [batas ukuran dan petunjuk lengkap](reports/hasil_v10d.md).

### Menjalankan DRT V9

Gunakan Python 3.8 atau lebih baru dari direktori utama. V9 hanya memerlukan pustaka standar dan tidak membutuhkan file kamus. Untuk membuat resep, berikan file sumber; pemulih cukup menerima resep.

```bash
python3 drt_v9.py buat examples/pesan_v8.txt pesan.drt9
python3 drt_v9.py pulihkan pesan.drt9 hasil-v9.txt
cmp examples/pesan_v8.txt hasil-v9.txt
```

Tambahkan opsi `--plain` pada perintah `buat` untuk menonaktifkan pembungkus kompresi atas aliran angka. Nama keluaran harus baru. Batas target prototipe adalah 8 MiB. [Cara mengulangi pengujian](reports/hasil_v9.md).

### Menjalankan DRT V8

Gunakan Python 3.8 atau lebih baru dari direktori utama. V8 hanya memerlukan pustaka standar. Gunakan nama keluaran baru. Perintah terakhir membandingkan kedua file di Linux atau macOS.

```bash
python3 drt_v8.py buat examples/pesan_v8.txt examples/kamus_v8.txt pesan.drt8 --min 2
python3 drt_v8.py audit pesan.drt8 examples/kamus_v8.txt --trace
python3 drt_v8.py pulihkan pesan.drt8 examples/kamus_v8.txt hasil.txt
cmp examples/pesan_v8.txt hasil.txt
```

Komputer A menjalankan `buat`. Komputer B hanya memerlukan skrip, kamus identik, dan resep. Perintah `audit --trace` menunjukkan posisi sumber setiap potongan, sedangkan `pulihkan` menyusun file. Perintah `cmp` hanya digunakan penguji yang memiliki kedua file. Jika identik, `cmp` tidak menampilkan pesan.

Untuk mencoba file sendiri, ganti argumen target dan kamus. Pilih `--min 2` (bawaan), `--min 4`, atau `--min 8`. Batas penerima juga dapat ditetapkan dengan opsi yang sama. Kode keluar 2 pada percobaan dengan cakupan kurang dari 100% disertai laporan JSON `covered_bytes` dan `missing_bytes`. Batas target 8 MiB dan kamus 128 MiB. [Panduan uji dan format paket](reports/hasil_v8.md).

### Contoh historis V7 dan Resep64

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

## Mengirim file dengan V7 (hibrida)

**Percobaan dengan V7 (hibrida).** Tidak ada opsi V7 yang menjamin bebas literal.

**Di komputer A**, ganti `data.csv` dengan file yang akan dikirim. Berikan file biner asli. Pada jalur pemetaan, program mengubah file dan kamus menjadi deretan karakter Base64 agar posisi simbol dapat dibandingkan. Mengubahnya menjadi Base64 saja justru menambah panjang data.

```bash
python3 peta_base64_v7.py buat data.csv peta_base64_v7.py kirim.p64
```

Jika paket dibuat, pindahkan `kirim.p64` ke komputer B. Perintah ini tidak mensyaratkan paket lebih kecil dari sumber, sehingga paket besar juga dapat diamati. Ingat bahwa paket V7 masih dapat membawa data asli; pemulihan yang berhasil dengan perintah ini belum membuktikan regenerasi murni. Gunakan nama paket yang belum ada.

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

Dalam rumus `F = G(D, R)`, mesin pemulih `G` menerima sumber daya bersama `D` dan resep `R`, lalu menghasilkan isi target `F`. Resep dapat memuat perintah menyalin rentang, mengulang motif, menerapkan transformasi dan memperbaiki posisi yang meleset. Pada eksperimen V7, bagian yang tidak bisa diprediksi dapat disertakan sebagai literal. Pada Pure Regeneration Mode, operasi seperti itu dilarang; setiap bagian harus dibentuk melalui rujukan dan operasi yang sah atas kamus. Resep tetap merupakan informasi pemilihan target.

V7 juga mencoba metode langsung dan metode khusus format. Pencarian berhenti saat lapisan berikutnya tidak lagi menghemat byte atau mencapai batas 32 lapisan. Tidak ada jaminan minimum global.

**Biaya awal perlu dihitung.** Dengan skrip sebagai kamus, tiga file terstruktur berjumlah 299.726 byte menjadi 188.181 byte dalam mode cepat. Bila penerima juga perlu mengunduh skrip 119.983 byte, transfer pertama menjadi 308.164 byte. Biaya skrip tidak berulang selama kedua sisi tetap memiliki versi yang sama.

## Isi repositori

| Lokasi | Isi |
|---|---|
| [V13](drt_v13.py) · [Indeks C++](tools/v13_transform.cpp) · [Pengukuran](tools/benchmark_v13.py) | Penomoran blok dan transformasi pada file acak. |
| [Laporan V13](reports/hasil_v13.md) · [CSV](reports/v13.csv) | 88 hasil dan pembanding V12 pada sampel yang sama. |
| [drt_v12.py](drt_v12.py) · [Pencari C++ bersama](tools/v11b_search.cpp) | Prediksi satu alamat, biaya pasangan, pemulihan dan audit. |
| [Uji V12](tests/test_drt_v12.py) · [Pengukuran](tools/benchmark_v12.py) | Dua arah prediksi dan empat kontrol sintetis. |
| [Laporan V12](reports/hasil_v12.md) · [CSV](reports/v12.csv) | Lima pilihan paket untuk setiap konfigurasi. |
| [drt_v11b.py](drt_v11b.py) · [Pencari C++](tools/v11b_search.cpp) | Pasangan alternatif, rumus, pemulihan dan audit. |
| [Uji V11-B](tests/test_drt_v11b.py) · [Pengukuran](tools/benchmark_v11b.py) | Pencarian acuan, kontrol dan perbandingan historis. |
| [Laporan V11-B](reports/hasil_v11b.md) · [CSV](reports/v11b.csv) | Cakupan rumus dan ukuran paket lengkap. |
| [drt_v10d.py](drt_v10d.py) | Sintesis dari dua blok lokal, pemulihan dan audit alamat. |
| [Uji V10-D](tests/test_drt_v10d.py) · [Pengukuran](tools/benchmark_v10d.py) | Contoh sintetis dan pembanding untuk dua sumber lokal. |
| [Laporan V10-D](reports/hasil_v10d.md) · [CSV](reports/v10d.csv) | Cakupan, ukuran resep dan kontrol pengacakan. |
| [drt_v9.py](drt_v9.py) | Regenerasi dengan resep posisi dan alfabet Base64 tetap. |
| [Uji V9](tests/test_drt_v9.py) · [Pengukuran](tools/benchmark_v9.py) | Uji formula dan perbandingan ukuran. |
| [Laporan V9](reports/hasil_v9.md) · [CSV](reports/v9.csv) | Hasil, metode, dan 48 kandidat per sampel. |
| [drt_v8.py](drt_v8.py) | Pembuatan resep, audit dan pemulihan tanpa literal. |
| [Uji V8](tests/test_drt_v8.py) · [Pengukuran](tools/benchmark_v8.py) | Pemeriksaan otomatis dan pengulangan eksperimen V8. |
| [Laporan V8](reports/hasil_v8.md) · [CSV](reports/v8.csv) | Format, metode, hasil dan keterbatasan. |
| [peta_base64_v7.py](peta_base64_v7.py) | Prototipe hibrida terakhir, termasuk pembaca P64A–G. |
| [legacy](legacy/) | Resep64 V1–V3, Kamus OS dan Peta Base64 V1–V6. |
| [examples](examples/) | Resep teks, dua pola sintetis, dan ilustrasi interaktif. |
| [Riwayat](docs/RIWAYAT.md) | Ide awal, perubahan per versi, hasil negatif, batas, dan arah lanjutan. |
| [Laporan Resep64 V3](reports/hasil_uji_resep64_v3.md) · [Laporan Peta V7](reports/hasil_peta_v7.md) | Laporan asli. Perintah lama mengasumsikan file berada di folder kerja. |
| [Hasil](reports/) | Tabel, [log historis](reports/logs/) dan [sidik 15 berkas asli](reports/originals.csv). |
| [Alat penelitian](tools/) | Eksperimen susunan kamus dan pembaca arsip lokal opsional. |

## Status publikasi

DRT adalah nama proyek dan hipotesis kerja dengan regenerasi murni sebagai visi utama. V8 menguji regenerasi melalui rujukan rentang kamus. V9 menguji sintesis dari alfabet Base64 tetap melalui resep posisi. V10-D menguji sintesis dari dua sumber lokal. V11-B mencari barisan aritmetika pada pasangan alternatif. V12 mengukur biaya memprediksi satu alamat. V13 menguji penomoran blok dan transformasi. Kebaruan ilmiah belum ditetapkan. Kajiannya beririsan dengan pengodean diferensial, kompresi lossless berbantuan informasi bersama, dan kompleksitas Kolmogorov bersyarat. Lihat [catatan penelitian](docs/RIWAYAT.md) dan [asal materi](NOTICE.md). Lisensi untuk kode proyek belum ditentukan.

## Arah penelitian selanjutnya — Fase 2: Digital Cellular Regeneration

Fase 2 berangkat dari inspirasi yang mendasari gagasan DRT sejak awal, yaitu regenerasi objek melalui mekanisme yang menyerupai pertumbuhan sel biologis.

Bayangkan sebuah biji yang tumbuh menjadi pohon. Biji membawa informasi yang mengatur perkembangan, sementara bahan untuk membangun akar, batang, dan daun diperoleh dari lingkungan. Dalam Fase 2, kita ingin mengeksplorasi mekanisme serupa pada objek digital. Komputer penerima memiliki lingkungan yang berisi elemen digital bersama. Sebuah resep berperan sebagai informasi pengendali yang memungkinkan elemen-elemen tersebut berinteraksi, berubah, memperbanyak diri, dan membentuk struktur target.

**Pertanyaan utama Fase 2 adalah apakah objek digital dapat ditumbuhkan secara identik melalui aturan pertumbuhan yang bekerja secara lokal, dengan memanfaatkan bahan yang sudah tersedia di komputer penerima.** Tujuan regenerasi murni tetap dipertahankan. Efisiensi resep merupakan manfaat yang akan diukur sepanjang penelitian.

### Landasan dari Fase 1

- V1–V13 telah mengeksplorasi pemetaan posisi, kamus bersama, kombinasi dua bahan, pencarian rumus alamat, dan penomoran blok.
- V13 mencapai regenerasi identik dalam seluruh 88 pengujian yang dilaporkan. Pada sampel acak 8 MiB, paket terkecil berukuran 8.388.716 byte, hanya 108 byte di atas ukuran target.
- Dalam V13, satu nomor 24 bit mewakili satu blok 24 bit. Penomoran tersebut masih menyampaikan seluruh informasi pemilihan blok. Aturan yang diuji untuk menumbuhkan beberapa blok sekaligus belum memberikan penghematan pada sampel acak.
- Pelajaran ini mendorong eksplorasi mekanisme pertumbuhan yang lebih umum, yaitu bagaimana keadaan sebuah elemen dan interaksinya dengan lingkungan dapat menentukan keadaan elemen berikutnya.

Lihat [laporan V13](reports/hasil_v13.md) untuk hasil, batasan, dan pembanding yang menjadi titik awal Fase 2.

### Model konseptual

Istilah biologis di bawah digunakan sebagai analogi untuk rancangan komputasi.

| Inspirasi biologis | Penerapan yang akan diteliti |
|---|---|
| Sel | Unit digital yang menyimpan keadaan dan dapat berinteraksi dengan tetangganya. |
| DNA | Resep awal berisi aturan, kondisi awal, parameter, dan cara menghentikan pertumbuhan. |
| Nutrisi | Elemen yang berasal dari file atau sumber daya bersama yang telah tersedia di kedua komputer. |
| Lingkungan | Ruang interaksi sel, yang dapat berbentuk deretan, matriks, atau struktur lain. |
| Pembelahan dan diferensiasi | Aktivasi sel baru dan perubahan keadaan sel berdasarkan aturan lokal. |
| Metabolisme | Pemilihan dan transformasi elemen lokal menjadi material pembentuk struktur digital. |
| Regenerasi | Pertumbuhan atau pemulihan struktur melalui interaksi antarsel. |
| Organisme hasil pertumbuhan | Objek digital akhir dengan urutan bit yang tepat sama dengan target. |

Secara umum, pengirim mencari resep berdasarkan target dan lingkungan bersama. Penerima menjalankan aturan tersebut dari keadaan awal, mengambil bahan lokal, dan membentuk struktur secara bertahap. Hasil akhirnya harus memiliki panjang dan isi biner yang identik, tanpa mengandalkan akses ke file asli di sisi penerima.

### Rencana eksperimen

Penomoran berikut merupakan peta jalan awal. Rancangan setiap versi dapat disesuaikan berdasarkan temuan penelitian sebelumnya.

| Tahap | Fokus penelitian |
|---|---|
| **V14 — Cellular Automata** | Membuat mesin pertumbuhan digital deterministik. Menguji interaksi lokal, perubahan keadaan, pembelahan, jumlah langkah, serta kondisi berhenti pada ruang satu dan dua dimensi. |
| **V15 — Digital DNA** | Mempelajari cara menemukan resep awal dan aturan yang menumbuhkan struktur target. Membandingkan pencarian menyeluruh, optimasi, aturan rekursif, dan jika relevan, aturan seluler yang dipelajari. |
| **V16 — Digital Metabolism** | Mengintegrasikan sumber daya lokal yang tidak berkaitan dengan target sebagai material pertumbuhan. Menguji transformasi, pertukaran material, dan kontribusi nyata sumber bersama dibandingkan dengan kamus simbol dasar. |
| **V17 — Digital Evolution** | Menggunakan algoritma genetika dan genetic programming untuk mencari aturan yang dapat menghasilkan target secara identik. Mengukur keberhasilan, kompleksitas resep, waktu pencarian, dan kemampuan aturan digunakan kembali. |

Eksperimen dimulai dari pola kecil yang dapat dianalisis secara menyeluruh, kemudian diarahkan pada pengujian file acak berukuran **1 KiB hingga 8 MiB**, sebagaimana cakupan utama pengujian lanjutan Fase 1.

### Landasan ilmiah dan penelitian terdahulu

Fase 2 akan mempelajari dan, apabila memungkinkan, mereproduksi atau mengadaptasi hasil penelitian yang relevan. Beberapa rujukan awal adalah sebagai berikut.

| Penelitian atau bidang | Relevansi bagi DRT |
|---|---|
| A. Lindenmayer (1968), [Mathematical Models for Cellular Interactions in Development](https://doi.org/10.1016/0022-5193(68)90079-9) | Model perkembangan berdasarkan keadaan sel dan masukan dari sel tetangga. Menjadi dasar eksplorasi L-system dan pertumbuhan rekursif. |
| Mordvintsev dkk. (2020), [Growing Neural Cellular Automata](https://distill.pub/2020/growing-ca/) | Pertumbuhan pola dari satu sel, pemeliharaan bentuk, dan pemulihan bagian yang dihapus. DRT akan mengeksplorasi sasaran biner yang harus identik secara eksak. |
| Wiktor Macura (2006), [Data Compression with Cellular Automata](https://wolframscience.com/conference/2006/presentations/macura.html) | Presentasi penelitian tentang representasi data dengan aturan automata dan kondisi awal. Relevan untuk pencarian resep generatif. |
| [Completely Reproducible Description of Digital Sound Data with Cellular Automata](https://doi.org/10.1016/S0375-9601(01)00610-7) (2002) | Penelitian regenerasi data suara secara lossless menggunakan dinamika aturan seluler. Relevan sebagai pembanding reproduksi data biner. |
| Chavoya dan Duthen (2006), [Using a Genetic Algorithm to Evolve Cellular Automata for 2D/3D Computational Development](https://www.cs.york.ac.uk/rts/docs/GECCO_2006/docs/p231.pdf) | Pencarian aturan automata untuk membentuk struktur target melalui algoritma genetika. |
| C. E. Shannon (1948), [A Mathematical Theory of Communication](https://doi.org/10.1002/j.1538-7305.1948.tb01338.x), serta teori informasi algoritmik | Landasan untuk menilai informasi pemilihan target, panjang resep, dan kompleksitas deskripsi relatif terhadap sumber daya bersama. |

Bidang tambahan yang akan dikaji sesuai kebutuhan meliputi artificial life, komputasi reversibel, self-organization, dan optimasi program. Semua adaptasi kode atau model penelitian terdahulu akan memperhatikan lisensi dan atribusi. Daftar ini merupakan landasan awal dan kajian literatur masih akan diperluas.

### Metodologi dan kriteria keberhasilan

- **Regenerasi murni.** Resep tidak boleh membawa potongan data asli atau data koreksi literal untuk ditempelkan ke keluaran. Aturan pembentukan dan asal elemen harus dapat diaudit.
- **Ketepatan penuh.** Bandingkan seluruh byte hasil dengan target serta verifikasi panjang dan SHA-256. Kemiripan visual atau persentase bit yang cocok hanya menjadi indikator kemajuan.
- **Lingkungan bersama.** Tetapkan bahan, aturan umum, dan versi mesin sebelum memilih target. Jika ada aturan, bobot model, tabel, kondisi awal, atau sumber daya khusus yang dibuat berdasarkan target, hitung seluruh biaya informasinya sebagai bagian dari resep atau biaya persiapan.
- **Reproduksibilitas.** Kendalikan urutan pembaruan sel, seed, representasi numerik, dan kondisi berhenti. Uji pemulihan pada proses independen serta, jika memungkinkan, pada perangkat fisik berbeda.
- **Kontrol eksperimen.** Bandingkan sumber lokal nyata dengan simbol dasar dan sumber yang diacak. Ukur kontribusi material menggunakan kontrol penggantian atau penghilangan bahan. Gunakan V13 sebagai salah satu pembanding.
- **Evaluasi biaya.** Catat cakupan regenerasi, ukuran resep lengkap, waktu pencarian, waktu pertumbuhan, penggunaan memori, dan biaya persiapan sumber daya. Dokumentasikan keberhasilan maupun kegagalan.
- **Penelitian terbuka.** Mulai dari studi literatur, reproduksi, adaptasi, eksperimen, evaluasi, hingga publikasi kode dan hasil yang dapat direproduksi. Siapkan catatan hipotesis, metodologi, rujukan, dan perkembangan penelitian.

### Hipotesis dan batas penelitian

Hipotesis yang akan diuji adalah apakah aturan pertumbuhan lokal dan material bersama dapat menghasilkan representasi generatif yang efektif untuk kelas objek digital tertentu, sekaligus memungkinkan regenerasi murni dan identik.

Untuk mesin deterministik dan lingkungan bersama yang tetap, terdapat 2^n kemungkinan target sepanjang n bit, sementara resep yang panjangnya kurang dari n bit hanya memiliki paling banyak 2^n − 1 kemungkinan. Karena itu, tidak semua target n bit dapat diregenerasi dari resep yang lebih pendek. Waktu pencarian yang sangat panjang, model seluler, atau evolusi aturan tetap tunduk pada batas informasi ini. Resep yang setara atau lebih besar dari target dapat tetap memenuhi tujuan regenerasi murni apabila memenuhi aturan konstruksi yang ditetapkan.

Fase 2 belum diimplementasikan atau diuji dalam repositori ini. Kebaruan ilmiah kombinasi yang diusulkan masih perlu dikaji. **Repositori ini tetap menjadi arsip Fase 1 hingga V13. Pengembangan Digital Cellular Regeneration direncanakan berlanjut di repositori terpisah, dengan V14 sebagai tahap awal.** Tautan akan ditambahkan saat repositori lanjutan tersedia.
