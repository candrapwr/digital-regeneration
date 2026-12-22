# Peta Base64 V7

**Hasil utama**  
Resep bertingkat memperkecil instruksi V6 pada tiga dari empat sampel utama. Hasil terkecil untuk CSV dan JPEG berasal dari struktur isi masing-masing file. Pada teks lisensi, potongan teks yang sudah ada di dalam kamus font memberi tambahan penghematan 358 byte. Empat sampel acak independen berukuran 1 MiB tetap lebih hemat dikirim langsung.

## Coba contoh yang sudah disertakan

Letakkan `peta_base64_v7.py` dan `contoh_lisensi.p64` di folder yang sama. Jalankan dari folder itu dengan Python 3.8 atau lebih baru. Skrip berperan sebagai program pemulih sekaligus kamus. Pertahankan isi skrip persis seperti saat diunduh, termasuk akhir barisnya.

```bash
python3 peta_base64_v7.py pulihkan contoh_lisensi.p64 peta_base64_v7.py hasil.txt
```

Resep **9.705 byte** menghasilkan `hasil.txt` sepanjang **35.149 byte**, yaitu teks GNU GPL versi 3 dari sistem pengujian. Saya membandingkan hasilnya dengan sumber memakai `cmp`. Isinya identik. Untuk memeriksa hasil di macOS, gunakan `shasum -a 256 hasil.txt`. Di Linux, gunakan `sha256sum hasil.txt`.

| File | SHA-256 |
|---|---|
| `hasil.txt` | `3972dc9744f6499f0f9b2dbf76696f2ae7ad8af9b23dde66d6af86c9dfb36986` |
| `peta_base64_v7.py` | `94c4d0e05be62c7535332234ffc683e1c9e728edb6394960852825e900442e8c` |
| `contoh_lisensi.p64` | `af9c5ffac9ea645d2c889b0a54fd342d364f54cb166ae7c22d1e4c61235edc16` |

## Uji file sendiri

Di komputer pengirim, ganti `data.csv` dengan nama file apa pun. Perintah pertama menguji dan membandingkan metode. Perintah kedua langsung membuat paket sehingga Anda bisa melewati perintah pertama.

```bash
python3 peta_base64_v7.py uji data.csv peta_base64_v7.py --banding
python3 peta_base64_v7.py buat data.csv peta_base64_v7.py kirim.p64 --hanya-hemat
```

Kirim `kirim.p64` jika program membuatnya. Jika program menyatakan resep dilewati, kirim file asli. Di komputer penerima, jalankan perintah berikut dengan nama keluaran yang belum digunakan.

```bash
python3 peta_base64_v7.py pulihkan kirim.p64 peta_base64_v7.py hasil.csv
```

Kedua komputer juga bisa memakai file lain sebagai kamus. Ganti argumen kedua setelah `buat` dan `pulihkan` dengan nama kamus yang sama isinya. Nama dan lokasi file boleh berbeda. Kesamaan versi OS saja belum menjamin bahwa isinya identik.

| Opsi saat membuat atau menguji | Fungsi |
|---|---|
| `--tahap-v6` | Bandingkan resep V6 dengan pemampatan ulang instruksi dan tabel V6. |
| `--peta` | Batasi pencarian ke metode berbasis kamus, termasuk jalur V6. |
| `--banding` | Tampilkan ukuran terbaik per kelompok dan metode yang dipilih. |
| `--lanjut lama.p64` | Verifikasi dan pakai kembali satu resep P64B sampai P64F untuk masukan dan kamus yang sama. Lebar blok lain tidak dicari ulang. |
| `--cepat` | Lewati pemindaian virtual V6 dan kurangi jumlah variasi. |
| `--blok 4 8 48` | Pilih lebar blok Base64. Angka ini juga merupakan pengaturan bawaan. |
| `--hanya-hemat` | Khusus `buat`. Tulis paket jika ukurannya lebih kecil dari file asli. |

Perintah `python3 peta_base64_v7.py demo` menjalankan pengujian kecil tanpa file tambahan. Pustaka standar cukup. NumPy opsional mempercepat pemindaian kamus besar. Program membaca file ke memori dan membatasi ukuran masing-masing file asli dan kamus ke 64 MiB secara bawaan. Indeks pemetaan bisa memerlukan RAM beberapa kali lebih besar. Opsi `--maks-mib` mengatur batas ukuran file.

## Hasil pengujian utama

Semua angka dalam byte. Dua salinan kamus font identik disimpan di direktori A dan B pada satu mesin Linux. Program pengirim dan penerima dijalankan sebagai proses terpisah. Python 3.12.16 dipakai untuk pengujian. Penerima berjalan tanpa paket Python tambahan. Keempat hasil pemulihan lulus perbandingan byte demi byte dengan file asli.

| File | Asli | V6 | V6 setelah pemampatan bertingkat¹ | V7 terbaik | Hemat dari asli |
|---|---:|---:|---:|---:|---:|
| Stocks.csv | 67.924 | 37.519 | 23.143 | **8.428** | 87,59% |
| Teks GPL-3 | 35.149 | 21.397 | 10.062 | **9.349** | 73,40% |
| china.jpg | 196.653 | 196.278 | 195.692 | **170.048** | 13,53% |
| Acak dari OS | 1.048.576 | 1.048.613 | 1.048.613 | 1.048.609 | Bertambah 33 byte |

¹ Nilai minimum di antara resep awal, pemampatan ulang resep utuh dan pemisahan kanal instruksi untuk blok 4, 8 dan 48 karakter. Kolom ini memilih lebar blok berdasarkan ukuran akhir. Pada sampel acak, resep awal V6 tetap yang terkecil di jalur tersebut. V7 menyimpan byte asli dengan header saat semua kompresor gagal menghemat.

Seluruh ukuran paket mencakup header 33 byte, alamat, tabel, parameter, koreksi, data yang harus ditulis langsung dan bit pengisi. Biaya protokol jaringan, program dan kamus yang sudah tersedia di kedua komputer tidak masuk dalam ukuran paket.

**Biaya awal juga penting.** Dengan skrip sebagai kamus, tiga file terstruktur berukuran total 299.726 byte menjadi 188.181 byte dalam mode cepat. Jika penerima juga harus mengunduh skrip 119.983 byte sekali, total pengiriman pertama menjadi 308.164 byte atau 8.438 byte lebih besar. Biaya skrip itu hilang dari pengiriman berikutnya selama versinya tetap sama.

## Dari mana penghematannya?

### Daftar alamat dan resep berlapis

Kamus dan target pada jalur pemetaan dibaca sebagai Base64 tanpa tanda pengisi di akhir. Satu jalur memberi nomor pada simbol berdasarkan posisi pertama di kamus. Jalur lain mengurutkan jendela 8 bit dari 6 bit simbol pertama dan 2 bit simbol berikutnya. Nilai yang belum muncul dilengkapi dengan urutan baku. Penggantian nama simbol saja memiliki biaya informasi yang sama. Penghematan muncul saat urutan indeks atau instruksi dapat diprediksi.

V7 memisahkan indeks blok, penanda, parameter dan data literal V6. Ia mencoba indeks biasa, urutan menurut isi blok, selisih indeks dan pengemasan ulang literal. Salah satu cabang mengganti pasangan berulang dengan kode yang belum dipakai, lalu menguji pemampatan kembali atas tabel dan kodenya. Jalur lain memakai DEFLATE, BZip2, LZMA atau prediksi berdasarkan konteks sebelumnya (PPM). Setiap langkah membawa parameter pemulihannya sendiri.

| Percobaan pada Stocks.csv | Sebelum tahap lanjutan | Sesudah tahap lanjutan |
|---|---:|---:|
| Blok 4 | 37.519 | 32.652 |
| Blok 8 | 67.524 | 23.370 |
| Blok 48 | 67.960 | 23.143 |

Blok 48 menyimpan hampir seluruh data sebagai literal. Keuntungannya terutama berasal dari prediksi pola literal yang sudah dikemas ulang. Memilih resep V6 yang terkecil sejak awal akan melewatkan hasil akhir terbaik. Pada teks lisensi, dua tingkat tabel pasangan disusul LZMA menghasilkan 11.183 byte. Prediksi indeks teks masih lebih kecil.

Setiap cabang berhenti bila pilihan lanjutan yang diuji tidak memperkecil paket, dengan batas pengaman 32 lapisan. Pencarian memakai sekumpulan metode, ukuran dan parameter terbatas. Angka di sini adalah hasil terbaik yang ditemukan dalam percobaan ini.

### Pengaruh kamus

| Metode pada teks GPL-3 | Ukuran paket |
|---|---:|
| Indeks simbol Base64 6 bit dengan PPM | 13.359 |
| Indeks jendela 8 bit dengan PPM dan contoh teks kamus font | 9.608 |
| Teks ditata ulang, indeks 8 bit dan PPM tanpa contoh teks kamus font | 9.707 |
| Konfigurasi yang sama dengan contoh 4.096 byte dari teks dalam kamus font | **9.349** |
| Skrip V7 sebagai kamus, pencarian lengkap berbasis kamus | 9.705 |

Pada dua baris yang hanya berbeda dalam pemakaian contoh teks kamus font, manfaat terukurnya **358 byte**. Beberapa font memuat keterangan dan teks lisensi yang memiliki frasa serupa. Kamus font ini tidak sepenuhnya independen dari bahasa target. Contoh 4.096 byte dibangun ulang secara lokal dari kamus. Paket hanya mencatat pilihan model dan jumlah contoh. Pada data independen, manfaat yang sama tidak terjamin.

### Angka CSV dan koefisien JPEG

- **CSV.** Sebanyak 3.325 angka desimal pada contoh ini bisa ditulis kembali persis dari bilangan biner 32 bit. V7 menyimpan selisih per kolom, memilih skala per segmen, serta mengodekan jarak antartanggal untuk 524 tanggal. Angka yang penulisan aslinya tidak dapat dipulihkan persis tetap disimpan sebagai teks.
- **JPEG.** Untuk JPEG baseline yang didukung, V7 memodelkan koefisien berdasarkan blok tetangga. Penerima menyusun kembali simbol Huffman, metadata dan bit pengisi. File JPEG hasil pemulihan identik sampai byte terakhir. JPEG dengan struktur lain masih dapat memakai metode umum.

Kedua metode khusus ini menghasilkan ukuran yang sama saat kamus font diganti dengan skrip. Sumber penghematan utamanya adalah struktur internal file.

## Sampel tambahan

Pengujian mode cepat memakai kamus font yang sama. Semua hasil pulih identik.

| Sampel | Asli | Paket | Hemat |
|---|---:|---:|---:|
| GPL-2 | 17.984 | 5.566 | 69,05% |
| flower.jpg | 142.987 | 118.604 | 17,05% |
| msft.csv | 3.211 | 996 | 68,98% |
| logo2.png | 22.279 | 22.088 | 0,86% |
| Tiga file acak baru, masing-masing | 1.048.576 | 1.048.609 | Bertambah 33 byte |

Sampel berasal dari data contoh Matplotlib dan scikit-learn, teks lisensi sistem, serta byte acak dari OS. Kamus utama memakai 16.777.216 byte pertama dari gabungan 46 font TrueType lokal keluarga DejaVu, Liberation dan Open Sans. File unik diurutkan berdasarkan SHA-256 sebelum digabung. Sidik SHA-256 kamus pengujian adalah `6cae428974d04a41b1ebec2bf9b372c6686e6fb062644730b518d15bb8fe5023`. Perbedaan isi font di komputer lain dapat mengubah hasil.

Pengujian juga memulihkan 24 paket dari versi sebelumnya. Program menolak kamus yang salah, paket terpotong yang diuji dan resep lama yang isinya tidak sesuai. Skrip menggunakan penanda kamus dan CRC32 untuk memeriksa konsistensi. Gunakan sumber paket yang Anda percaya.

## Mengapa pencarian yang lebih lama tetap ada batasnya?

Tetapkan satu kamus dan satu program penerima. Setiap resep yang berhasil harus menunjuk satu hasil yang pasti. File sepanjang satu byte punya 256 kemungkinan isi. Resep yang lebih pendek hanya punya satu kemungkinan, yaitu kosong.

Untuk file sepanjang n byte ada 256ⁿ kemungkinan. Seluruh resep dengan panjang kurang dari n byte hanya berjumlah (256ⁿ − 1) / 255, termasuk resep kosong. Menambah waktu pencarian bisa membantu menemukan pola yang terlewat, tetapi jumlah resep pendek tetap sama. Jika pengirim memilih kamus, parameter atau petunjuk tambahan berdasarkan target, informasi untuk menentukan pilihan itu juga harus dihitung.
