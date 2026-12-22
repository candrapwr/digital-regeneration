# Riwayat dan posisi penelitian

[Beranda](../README.md) · [English](HISTORY.md) · 22 Desember 2026

## Pertanyaan awal

Bisakah dua komputer membentuk objek digital identik dari elemen lokal yang sama? Dalam proyek ini, identik berarti seluruh byte isi file sama. Pengirim mencari deskripsi yang bisa dijalankan oleh mesin penerima. Pertanyaan lanjutannya adalah berapa banyak informasi yang masih perlu dikirim ketika bahan tertentu sudah tersedia.

## Enam percobaan awal

Catatan berikut merangkum eksplorasi awal penggagas. Angka pada tahap ini merupakan pengamatan awal. Pengukuran yang diarsipkan secara sistematis dimulai pada seri Resep64.

1. Memecah dan menyusun file kembali mempertahankan isinya. Jumlah byte seluruh kepingan tetap sama.
2. Menanam seluruh data dalam skrip memindahkan biaya ke skrip.
3. Aturan pengulangan pola dan pemotongan ekor menghasilkan contoh sekitar 1 MB dari skrip 979 byte.
4. Base64 memberi alfabet 64 simbol untuk pemetaan posisi. Pengodean sendiri menambah panjang sekitar sepertiga.
5. Dua mesin dengan generator dan bibit 12345 yang sama menghasilkan data yang sama. Percobaan itu belum memberi cara menemukan bibit pendek untuk file sebarang.
6. Menunjuk bagian kamus dengan posisi dan panjang membutuhkan 12 byte dalam contoh awal. Format paket berikutnya ikut menghitung header, penanda kamus dan koreksi.

## Perkembangan program

| Tahap | Perubahan yang dicoba | Pelajaran |
|---|---|---|
| [Resep64 V1](../legacy/resep64.py) | Kelompokkan baris berdasarkan frekuensi simbol dan simpan nomor susunan. | Empat A dan empat B masih memiliki 70 urutan. Jumlah saja tidak menentukan posisi. |
| [Resep64 V2](../legacy/resep64_v2.py) | Cari pola geometris pada Base64 dan kirim koreksi. | Pola diagonal 1 MiB memakai 19 byte. Mengubah 13.981 simbol menaikkan biaya menjadi 27.940 byte. |
| [Resep64 V3](../legacy/resep64_v3.py) | Pisahkan koreksi, pilih metode per blok, susun ulang arsip dan gunakan acuan lama. | Biaya koreksi turun menjadi 25.123 byte. Pada 12 sampel, ukuran total 5.436.951 menjadi 2.955.074 byte. Selisih terhadap kompresor standar terbaik per file hanya 26.451 byte. |
| [Kamus OS](../legacy/kamus_os.py) | Tukar indeks isi file, gabungkan sumber yang sama secara deterministik dan rujuk blok biner. | Alamat pendek masih harus menutup biaya penanda dan data literal. Indeks dapat mengungkap keberadaan file yang dikenal. |
| [Peta V1](../legacy/peta_base64.py) | Ubah target dan kamus ke Base64, lalu cari alamat langsung dan deret. | Pada CSV, 84,74% blok empat simbol cocok. Paket terbaik yang tercatat tetap lebih besar dari sumber. |
| [Peta V2](../legacy/peta_base64_v2.py) | Pertimbangkan beberapa alamat, langkah linear, tabel dan kode pendek. | Biaya pemetaan CSV turun ke 43.218 byte. |
| [Peta V3](../legacy/peta_base64_v3.py) | Tambahkan pola kuadrat, modular, geometris, rekursif dan kisi. | Tambahan rumus membantu beberapa urutan. Hasil CSV utama tidak berubah. |
| [Peta V4](../legacy/peta_base64_v4.py) | Izinkan deret yang hampir tepat, lalu pulihkan selisihnya. | Koreksi bermanfaat bila bagian yang sama cukup panjang. |
| [Peta V5](../legacy/peta_base64_v5.py) | Transformasi nilai simbol dengan aritmetika modulo 64. | Pada JPEG utama, hasil membaik satu byte. |
| [Peta V6](../legacy/peta_base64_v6.py) | Cari 6.144 kombinasi susunan, arah, rotasi dan pergeseran. | Tabel virtual membantu blok CSV berulang. |
| [Peta V7](../peta_base64_v7.py) | Pisahkan alamat, parameter dan literal. Bandingkan beberapa lapisan, prediksi konteks, model angka CSV dan simbol JPEG. | Jalur terbaik berubah bersama isi file. Resep tahap pertama yang paling pendek belum tentu menang di akhir. |

## Hasil historis dalam byte

| Paket | CSV | GPL-3 | JPEG | Acak |
|---|---:|---:|---:|---:|
| Asli | 67.924 | 35.149 | 196.653 | 1.048.576 |
| Kamus OS | 67.064 | 32.156 | 202.495 | 1.081.151 |
| Peta V1 | 69.032 | 32.986 | 200.472 | 1.070.452 |
| Peta V2 | 43.218 | 22.454 | 196.319 | 1.048.613 |
| Peta V3 | 43.218 | 22.451 | 196.319 | 1.048.613 |
| Peta V4 | 43.218 | 22.431 | 196.319 | 1.048.613 |
| Peta V5 | 43.218 | 22.431 | 196.318 | 1.048.613 |
| Peta V6 | 37.519 | 21.397 | 196.278 | 1.048.613 |
| Peta V7 | 8.428 | 9.349 | 170.048 | 1.048.609 |

Sumber ukuran adalah [32 paket historis](../reports/history.csv). Nama versi menunjukkan program yang memilih paket. Jika format sebelumnya menang, versi baru bisa tetap menghasilkan format lama. Lebar blok dan metode yang dicoba berubah antarversi. Perbandingan ini mendokumentasikan perjalanan proyek. Efek satu metode perlu diukur dengan pengaturan lain yang tetap.

## Percobaan susunan bahan

Target 4.096 byte dibuat dari posisi 1.536 dalam kamus sintetis 8.192 byte. Ketiga kamus memiliki jumlah kemunculan yang sama untuk setiap nilai byte. Dalam setiap percobaan, pengirim dan penerima memakai pasangan kamus yang identik. Target tetap sama selama percobaan.

| Isi kamus | Posisi cocok dari 4.096 | Paket | Pulih |
|---|---:|---:|---|
| Rentang persis | 4.096 | 35 byte | Identik |
| 41 pertukaran dengan bagian awal | 4.055 | 169 byte | Identik |
| Seluruh kamus diacak | 9 | 4.129 byte | Identik |

[Data](../reports/control.csv) · [Skrip](../tools/experiment.py)

Ketiga kamus memiliki bahan yang sama. Urutannya mengubah biaya pemberian petunjuk. Ini satu contoh terkontrol, sehingga hasilnya belum dapat digeneralisasi ke seluruh file. Percobaan tersebut menggunakan generator deterministik dan terpisah dari sampel acak OS.

## Batas dan tahap berikutnya

Untuk satu kamus dan satu program penerima tetap, setiap resep harus menentukan satu hasil. Terdapat 256ⁿ kemungkinan file n byte, sedangkan jumlah semua resep yang lebih pendek hanya (256ⁿ − 1) / 255. Karena itu, jaminan resep yang lebih kecil bagi setiap file tidak mungkin. Kamus yang dipilih khusus setelah melihat target juga membawa biaya informasi.

**Posisi terakhir** adalah pembuktian kelayakan rekonstruksi lokal dengan beberapa keluarga resep. Pertanyaan terbuka mencakup manfaat tambahan kamus yang benar-benar independen, biaya komputasi dan RAM, amortisasi biaya awal, serta perilaku pada perangkat berbeda. Penelitian lanjutan dapat membandingkan kamus kosong secara konseptual, kamus terkait, dan kamus acak dengan mesin dan batas waktu yang setara. Gunakan korpus terpisah dari data yang dipakai untuk memilih parameter. Usulan ini belum dijalankan dalam proyek.

## Karya terkait

- [rsync](https://rsync.samba.org/tech_report/node2.html) menyusun kembali file dengan rujukan ke blok yang tersedia dan data tambahan.
- [VCDIFF, RFC 3284](https://www.rfc-editor.org/rfc/rfc3284.html) menjelaskan operasi ADD, COPY dan RUN.
- [Compression in the Presence of Shared Data](https://patents.google.com/patent/US6832264B1/en) membahas file sistem bersama sebagai acuan dan pengodean daftar rujukan.
- [Kompleksitas Kolmogorov bersyarat](https://home.work.caltech.edu/pub/Li2006dcomplex.pdf) berkaitan dengan deskripsi terpendek saat informasi tambahan tersedia. V7 hanya mencari kandidat dalam metode yang diimplementasikan.
