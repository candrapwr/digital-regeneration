# DRT V12 · Satu alamat mengikuti rumus

[Beranda](../README.md) · [English summary](../README.en.md#v12-results) · [Data lengkap](v12.csv) · [Program](../drt_v12.py) · [Pengukuran](../tools/benchmark_v12.py)

**Bisakah satu alamat diprediksi bila alamat lainnya boleh dipilih bebas?** Bisa, tetapi umumnya hanya untuk beberapa langkah. Pada data acak 1 MiB dengan blok 1×4, V11-B menemukan lima barisan yang mencakup 15 blok ketika kedua alamat harus mengikuti rumus. V12 menemukan 95.649 barisan yang mencakup 287.130 blok ketika hanya alamat wallpaper yang mengikuti rumus. Penerima tetap perlu mengetahui pasangan yang tepat untuk setiap langkah.

## Ke mana perginya biaya resep?

Berikut perhitungan untuk data acak 1×4 dengan bahan asli dan mode b3. Terdapat 349.526 blok. Dari 95.649 barisan yang dipakai, 95.466 memiliki panjang tiga dan 183 memiliki panjang empat. Alamat wallpaper bergerak pada 287.094 blok. Sisa 36 blok yang masuk rumus memakai langkah nol.

| Isi paket | Byte |
|---|---:|
| Header dan data pemeriksaan | 107 |
| Letak, panjang serta dua alamat awal setiap barisan B | 359.433 |
| 287.130 alamat pasangan A × 15 bit, dibulatkan ke byte | 538.369 |
| Pasangan biasa untuk 62.396 blok lainnya | 209.576 |
| **Total** | **1.107.485** |

Ada dua cara membaca hasil ini. Pertama, rumus menghindari penyimpanan satu alamat secara terpisah pada setiap langkah sesudah dua alamat awal. Kedua, banyak rumus kecil perlu dibatasi dan ditempatkan. Tanpa pemadatan catatan letak dan panjang, paket b3 memerlukan 1.178.476 byte, lebih besar dari 1.169.811 byte pada V11-B. Setelah catatan dipadatkan, b3 menghemat 70.991 byte dan menjadi 5,33% lebih kecil dari V11-B untuk 1×4. Ukuran paket masih 5,62% di atas ukuran file asli. Setiap selisih biaya pemadatan catatan telah diperiksa terhadap percobaan tanpa pemadatan catatan.

**82,15% adalah proporsi blok yang memiliki satu alamat dalam barisan terpilih.** Angka itu termasuk dua alamat awal yang disimpan secara eksplisit. Untuk 95.649 barisan, jumlah alamat B yang benar-benar dihitung setelah dua alamat awal adalah 287.130 − 2 × 95.649 = **95.832**. Penerima juga masih menggunakan kedua bahan untuk membentuk seluruh isi.

## Hasil empat sampel historis

Seluruh ukuran di tabel adalah byte paket lengkap. A berarti font dan B berarti wallpaper. Huruf menunjukkan sisi yang mengikuti rumus. Angka 3 dan 4 menyatakan panjang minimum barisan yang disimpan.

| Target | Blok | plain | a3 | b3 | a4 | b4 | Terpilih |
|---|---|---:|---:|---:|---:|---:|---|
| Stocks.csv | 2×2 | 70.163 | 72.645 | 72.274 | 70.137 | 70.112 | b4 |
| GPL-3 | 2×2 | 39.267 | 37.972 | 37.580 | 39.270 | 39.265 | b3 |
| china.jpg | 2×2 | 219.615 | 210.953 | 208.236 | 219.670 | 219.677 | b3 |
| Acak OS | 2×2 | 1.169.799 | 1.121.345 | 1.107.507 | 1.169.786 | 1.169.728 | b3 |
| Stocks.csv | 1×4 | 55.837 | 68.581 | 70.746 | 56.181 | 56.725 | plain |
| GPL-3 | 1×4 | 28.331 | 36.067 | 37.147 | 28.457 | 28.398 | plain |
| china.jpg | 1×4 | 219.227 | 210.787 | 208.118 | 219.412 | 219.412 | b3 |
| Acak OS | 1×4 | 1.169.811 | 1.121.773 | 1.107.485 | 1.169.786 | 1.169.753 | b3 |

Jika ukuran minimum dipilih dari dua bentuk blok pada tiap versi, foto turun dari 219.227 menjadi 208.118 byte dan acak turun dari 1.169.799 menjadi 1.107.485 byte. CSV dan GPL-3 tetap 55.837 dan 28.331 byte dengan plain 1×4. Pemilihan antar-bentuk dilakukan dalam laporan. Perintah `buat` memilih mode dalam satu bentuk yang ditentukan pengguna.

Sebagai pembanding, [V9](v9.csv) menghasilkan 198.665 byte untuk foto dan 1.058.197 byte untuk acak. Keduanya masih lebih kecil daripada V12. V9 menggunakan alfabet tetap, sedangkan di sini setiap blok dibentuk dengan penjumlahan dua blok lokal.

### Setelah simbol kedua bahan diacak

| Target | Blok | plain | a3 | b3 | a4 | b4 | Terpilih |
|---|---|---:|---:|---:|---:|---:|---|
| Stocks.csv | 2×2 | 71.291 | 72.657 | 72.004 | 71.397 | 71.471 | plain |
| GPL-3 | 2×2 | 39.387 | 37.965 | 37.497 | 39.391 | 39.389 | b3 |
| china.jpg | 2×2 | 219.655 | 210.869 | 208.244 | 219.708 | 219.713 | b3 |
| Acak OS | 2×2 | 1.169.951 | 1.121.531 | 1.107.497 | 1.169.969 | 1.169.883 | b3 |
| Stocks.csv | 1×4 | 59.456 | 70.096 | 71.430 | 59.521 | 59.900 | plain |
| GPL-3 | 1×4 | 29.087 | 36.510 | 37.161 | 29.265 | 29.238 | plain |
| china.jpg | 1×4 | 219.191 | 210.704 | 208.032 | 219.374 | 219.380 | b3 |
| Acak OS | 1×4 | 1.169.739 | 1.121.501 | 1.107.485 | 1.169.744 | 1.169.624 | b3 |

Pada data acak 1×4, ukuran terbaik tetap 1.107.485 byte walaupun pasangan dipilih kembali setelah pengacakan. Pada foto 1×4, selisihnya hanya 86 byte. Ini belum menunjukkan keuntungan khusus susunan asli font dan wallpaper. Hasil juga dipengaruhi besar tabel, jumlah pasangan yang tersedia dan pemadatan alamat.

### Empat kontrol buatan

| Target | Blok | plain | a3 | b3 | a4 | b4 | Terpilih |
|---|---|---:|---:|---:|---:|---:|---|
| predict_a | 1×4 | 13.851 | 7.283 | 13.894 | 7.283 | 13.851 | a3 |
| predict_b | 1×4 | 13.627 | 13.661 | 7.795 | 13.627 | 7.795 | b3 |
| both | 1×4 | 13.855 | 7.283 | 7.795 | 7.283 | 7.795 | a3 |
| neither | 1×4 | 13.723 | 13.763 | 13.760 | 13.723 | 13.723 | plain |

Pada predict_a, satu rumus memuat 4.096 blok. Penerima masih membutuhkan 7.168 byte untuk alamat B, ditambah delapan byte aturan dan 107 byte header. Pada predict_b, pasangan A memerlukan 7.680 byte karena satu alamat memakai 15 bit. Pada both, kedua alamat sebenarnya mengikuti aturan. [V11-B](hasil_v11b.md) mencapai 119 byte pada target tersebut. V12 sengaja menyimpan satu sisi secara eksplisit, sehingga paketnya kembali menjadi 7.283 byte. V12 tidak menggantikan metode dua rumus jika kedua sisi teratur.

Penguji menjalankan 4 kontrol × 5 mode dan 4 sampel historis × 2 bentuk × 2 susunan × 5 mode. **Seluruh 100 keluaran identik byte demi byte.** Setiap paket dipulihkan oleh proses Python baru di direktori sementara dengan paket dan kedua bahan, tanpa argumen target. Penguji membandingkan hasilnya dengan target. Ini simulasi pengirim dan penerima pada satu mesin, tanpa isolasi sistem operasi. Pengujian pada dua mesin fisik masih terbuka.

## Apa yang dicari?

Dua komputer memiliki salinan bahan A dan B yang identik. Tabel dan penjumlahan mengikuti [V10-D](hasil_v10d.md). A berisi hingga 32.768 blok berbeda, B hingga 16.384. Tiap blok keluaran dibentuk dari empat simbol Base64 dengan penjumlahan per sel modulo 64. Bentuk 1×4 mengambil empat simbol sebaris. Bentuk 2×2 mengambil dua simbol dari masing-masing dua baris bersebelahan. Urutan blok target tetap.

Untuk setiap blok, pengirim mengumpulkan semua pasangan alamat yang tepat. Bila satu blok tidak memiliki pasangan, program menolak membuat resep. Bila semua blok dapat dibentuk, pencari menguji dua arah secara terpisah.

- **Prediksi A** memakai rumus `A(n) = awal + n × langkah`. B bebas dipilih dari tabel dengan syarat hasilnya persis cocok. Setiap B disimpan 14 bit.
- **Prediksi B** memakai rumus yang sama pada B. Setiap A disimpan 15 bit.
- Karena isi tiap tabel sudah dibuang duplikatnya, satu alamat dan blok target menentukan paling banyak satu pasangan pada sisi lain. Penerima tidak memiliki target untuk menghitung pasangan itu sehingga pengirim masih harus mencatatnya.

Pencari mencoba setiap pilihan pada dua posisi pertama untuk menentukan langkah. Ia memeriksa berapa lama barisan itu dapat dilanjutkan dengan pasangan yang sah. Langkah boleh negatif, positif atau nol. Alamat tidak berputar. Pencari mengambil barisan terpanjang mulai dari posisi saat ini, minimal tiga blok, dan memilih yang pertama bila seri. Ia kemudian melanjutkan setelah barisan tersebut. Jika tidak ada barisan, satu pasangan biasa dipakai. Strategi ini bisa melewatkan barisan yang lebih menguntungkan mulai dari posisi berikutnya.

## Lima cara menyimpan hasil

| Mode | Isi |
|---|---|
| plain | Pasangan pertama per blok dengan format biaya V10-D dan V11-B tanpa rumus |
| a3 atau b3 | Semua barisan yang ditemukan untuk sisi A atau B, panjang minimal tiga |
| a4 atau b4 | Hasil pencarian yang sama, lalu barisan tiga blok dibuang dan posisinya kembali memakai pasangan pertama |

Mode otomatis `best` mengambil paket terkecil. Urutan pemecah seri adalah plain, a3, b3, a4, b4. Satu paket hanya memprediksi satu sisi. Posisi di luar barisan tetap memakai alamat dari kedua bahan. Tidak ada literal target, koreksi per sel atau data pengganti ketika pencarian gagal.

Untuk kontrol historis, penguji mencocokkan SHA-256 target, kedua bahan dan paket plain terhadap [CSV V11-B](v11b.csv). Untuk pemeriksaan paket plain saja, penanda format empat byte dikembalikan ke D11B. Paket terbaik V11-B pada seluruh konfigurasi historis tersebut adalah plain. Perbandingan dilakukan pada target, bentuk dan susunan bahan yang sama.

## Biaya yang dihitung

Ukuran paket lengkap adalah **107 + rule_bytes + partner_bytes + remaining_bytes**. Angka 107 mencakup penanda D12S, bentuk, mode, panjang asli dan tiga SHA-256. Sidik target dipakai hanya untuk pemeriksaan hasil. Kedua bahan dan program diasumsikan sudah tersedia sehingga biaya awal penyediaannya tidak masuk ukuran paket.

- `rule_bytes` mencakup jumlah barisan, jarak antarrumus, panjang dan dua alamat awal tiap barisan untuk menghitung langkah. Dua alamat awal disimpan masing-masing 15 bit untuk A atau 14 bit untuk B.
- Jarak dan panjang dikodekan bersama sebagai bilangan panjang variabel. Untuk panjang enam atau lebih, satu bilangan tambahan menyimpan kelebihan panjang. Daftar jumlah, jarak dan panjang dipadatkan dengan zlib tingkat 9 hanya bila hasil beserta penanda panjangnya lebih kecil. Kolom `layout_saved` mencatat penghematan bersih ini dan sudah diperhitungkan dalam `rule_bytes`.
- `partner_bytes` mencakup alamat bebas untuk **setiap** blok di dalam rumus, termasuk dua blok pertama. Seluruh alamat bebas dikemas berurutan lalu dibulatkan ke byte penuh pada akhir aliran.
- `remaining_bytes` mencakup pasangan di luar rumus dengan format terkecil yang dipilih V10-D, yaitu pengemasan 29 bit atau pemadatan dua deret indeks dengan zlib, bzip2 atau LZMA.

Kolom `predicted` menghitung blok yang salah satu alamatnya ditentukan rumus. `moving` mengabaikan barisan dengan langkah nol. `longest` adalah panjang barisan terpanjang yang dipakai. Kolom `delta_plain` bernilai positif bila paket lebih besar dari plain. Angka cakupan rumus tidak menunjukkan berapa persen informasi target yang hilang atau dihemat.

## Reproduksi dan batas uji

[Demo mandiri](../README.md#menjalankan-drt-v12) memakai dua bahan buatan sepanjang 24.576 byte dengan NumPy `default_rng` dan seed 1101 serta 1102. Indeks bebas memakai seed 1201. Target `predict_a` memakai A naik satu dari 4.000 dan B acak, sedangkan `predict_b` memakai B turun satu dari 6.000 dan A acak. Target `both` memakai kedua barisan dan `neither` memakai kedua deret acak. Keempatnya sengaja dibangun dari bahan yang tersedia dan panjangnya 12.288 byte. Deret alamat acak ini berbeda dari sampel byte acak OS 1 MiB.

Pengukuran historis memakai [arsip V10-D](hasil_v10d.md#menjalankan-kembali), yang tidak disertakan. Empat sampel dan pengacakan tunggal dengan seed 7103 dan 7109 dipertahankan untuk perbandingan. Pengacakan dilakukan pada simbol bahan sebelum tabel dibangun. Keempat target sudah dikenal ketika metode dirancang. Hasilnya bersifat eksploratif. Pemadatan catatan jarak dan panjang ditambahkan setelah melihat banyak barisan pendek.

```bash
python3 -m unittest discover -s tests -p 'test_drt_v12.py' -v
python3 tools/benchmark_v12.py > kontrol.csv
python3 tools/benchmark_v12.py --archive /path/arsip --wallpaper /path/wallpaper.png > hasil.csv
```

Lingkungan uji menggunakan Linux, Python 3.12.16, NumPy 2.3.5 dan kompiler C++17. Pengirim mengompilasi pencari [C++](../tools/v11b_search.cpp) dengan mode `--single` saat menjalankannya. Pemanggilan tanpa opsi tetap menjalankan pencarian V11-B. Batas ukuran target 8 MiB, bahan masing-masing 64 MiB dan satu batch 4 juta blok. Pengirim menyimpan semua pasangan untuk blok yang diminta, sehingga memori dan waktu pencarian bisa besar.

Untuk file sendiri, gunakan nama keluaran baru. Pilih `--mode a3` atau `--mode b3` untuk memaksa salah satu arah. Opsi `--shuffle` mengaktifkan kontrol pengacakan bahan. Audit mencetak satu baris JSON untuk setiap barisan yang dipakai dan diakhiri ringkasan.

```bash
python3 drt_v12.py buat target.bin font.bin wallpaper.png resep.d12 --shape 1x4 --mode best
python3 drt_v12.py audit resep.d12 font.bin wallpaper.png
python3 drt_v12.py pulihkan resep.d12 font.bin wallpaper.png hasil.bin
cmp target.bin hasil.bin
```
