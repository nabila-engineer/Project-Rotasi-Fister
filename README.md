# Project Rotasi Fister — Pintu dengan Penutup Otomatis

Tugas Fisika Terapan (Fister), Teknik Instrumentasi, Fakultas Vokasi ITS.
Materi: **Dinamika Rotasi**.

**Judul.** Pengaruh Tetapan Redaman, Kekakuan Pegas, dan Massa Daun Pintu
terhadap Waktu Menutup dan Energi Benturan pada Pintu Berpenutup Otomatis

**Penyusun.** Gracia Decha Putri (2042261127) dan Nabila Zahira (2042261100)
**Dosen pengampu.** Ahmad Radhy, S.Si., M.Si.

---

## Ringkasan

Simulasi gerak menutup daun pintu yang dikendalikan penutup otomatis
(*door closer*). Neraca torsi pada sumbu engsel memberi

```
I * theta'' + c * theta' + k * theta = 0
```

dengan `I = (1/3) m w^2` momen inersia daun pintu terhadap engsel, `k` kekakuan
pegas penutup, dan `c` tetapan redaman hidraulik. Persamaan itu diselesaikan
dengan Runge-Kutta orde empat dan dibandingkan dengan penyelesaian tertutup pada
ketiga rezim redaman.

---

## Kebutuhan perangkat lunak

| Perangkat | Versi | Keterangan |
|---|---|---|
| Python | 3.8 atau lebih baru | **tanpa pustaka tambahan**, hanya `csv`, `math`, `pathlib` |
| Gnuplot | 5.2 atau lebih baru | memerlukan terminal `pngcairo` |
| LaTeX | TeX Live 2021 atau lebih baru | `pdflatex`, kelas `IEEEtran`, paket `mathptmx`, `tikz`, `booktabs`, `tabularx`, `listings` |

---

## Cara menjalankan

Jalankan ketiganya berurutan dari folder proyek.

```bash
# 1. Simulasi: mencetak seluruh angka verifikasi dan menulis CSV ke data/
python simulasi.py

# 2. Grafik: membaca CSV dan menulis lima PNG ke grafik/
gnuplot grafik.gp

# 3. Naskah: jalankan dua kali agar rujukan silang dan nomor halaman rapi
pdflatex paper.tex
pdflatex paper.tex
```

Berkas PNG sudah disertakan, sehingga `paper.tex` dapat langsung dikompilasi
tanpa menjalankan langkah 1 dan 2 terlebih dahulu.

---

## Struktur berkas

```
Project-Rotasi-Fister/
├── README.md
├── simulasi.py                      program utama, memuat model dan uji
├── grafik.gp                        skrip visualisasi Gnuplot
├── paper.tex                        naskah LaTeX, kelas IEEEtran satu kolom
├── paper.pdf                        naskah hasil kompilasi, kelas IEEEtran (11 halaman)
├── data/
│   ├── redaman_Nms.csv              skenario 1
│   ├── kekakuan_Nm.csv              skenario 2
│   ├── massa_kg.csv                 skenario 3
│   ├── riwayat_sudut.csv            theta(t) untuk tiga tetapan redaman
│   └── riwayat_kecepatan.csv        omega(t) untuk tiga tetapan redaman
└── grafik/
    ├── riwayat_sudut.png            Gambar 2
    ├── riwayat_kecepatan.png        Gambar 3
    ├── redaman_waktu_energi.png     Gambar 4
    ├── kekakuan_waktu.png           Gambar 5 kiri
    └── massa_energi.png             Gambar 5 kanan
```

---

## Mengubah parameter

Seluruh parameter ada sebagai konstanta di bagian atas `simulasi.py`:

```python
MASSA_KG = 30.0                # massa daun pintu, kg
LEBAR_M = 0.90                 # lebar daun pintu dari engsel, m
KEKAKUAN_NM = 20.0             # tetapan pegas penutup, N m/rad
REDAMAN_NMS = 30.0             # tetapan redaman, N m s/rad
SUDUT_AWAL_DERAJAT = 90.0      # sudut buka awal
SUDUT_TUTUP_DERAJAT = 2.0      # ambang saat lidah kunci bekerja
LENGAN_GAGANG_M = 0.80         # jarak gagang dari engsel
```

Tingkat tiap skenario diatur pada tupel `SKENARIO` di bagian bawah berkas.

Catatan: uji nomor 1 mengunci `inersia()` pada 8,1000 kg m^2, yang berlaku untuk
`MASSA_KG = 30` dan `LEBAR_M = 0.90`. Sesuaikan nilai acuan pada `assert`
tersebut bila parameter memang sengaja diubah.

---

## Keluaran yang diharapkan

`python simulasi.py` pada parameter bawaan mencetak:

```
Verifikasi lulus.
  Momen inersia pintu        : 8.1000 kg m^2
  Torsi pegas pada 90 derajat: 31.4159 N m
  Frekuensi alami            : 1.571348 rad/s
  Nisbah redaman             : 1.178511 (redaman lebih)
  Waktu menutup              : 4.7878 s
  Kecepatan sudut saat tutup : 0.030435 rad/s
  Laju gagang saat tutup     : 0.024348 m/s
  Energi benturan            : 0.003751 J
  Galat maksimum RK4         : 2.176e-12 rad
  Simpangan energi tanpa redaman: 6.076e-14
```

Bila angka-angka itu tidak muncul sama persis, berarti ada parameter yang
berubah atau ada kekeliruan penyuntingan.

---

## Uji konsistensi yang dijalankan program

Keenam uji berikut berjalan otomatis setiap kali `simulasi.py` dieksekusi.

1. **Momen inersia** batang homogen terhadap tepi, `I = (1/3) m w^2 = 8,1000`.
2. **Syarat awal** — `theta(0) = 90 derajat` dan `theta'(0) = 0`.
3. **Kesetimbangan** — torsi nol saat pintu tertutup dan diam.
4. **Runge-Kutta terhadap penyelesaian tertutup** — galat maksimum sekitar
   `2,2e-12` rad.
5. **Kekekalan energi** — pada kasus tanpa redaman (`c = 0`), besaran
   `E = 0,5 I omega^2 + 0,5 k theta^2` harus tetap. Simpangannya sekitar
   `6,1e-14`. Uji ini tidak memakai penyelesaian tertutup sama sekali, sehingga
   dapat menangkap kekeliruan tanda atau pembagian yang lolos dari uji lain.
6. **Hubungan skala** — analisis dimensi memberi `t = sqrt(I/k) f(zeta)`,
   sehingga pangkat efektif waktu menutup memenuhi `p_I - p_k = 1` dan
   `p_I + p_k + p_c = 0`. Program menghitung ketiga pangkat itu secara numerik
   dengan beda tengah lalu memeriksa kedua kesamaannya. Uji ini menguji
   hubungan antar hasil, bukan nilai mutlaknya, sehingga tetap berlaku meskipun
   parameter acuan diubah.

Program juga mencetak anggaran ketidakpastian waktu menutup menurut kaidah GUM,
yang angkanya dipakai pada Tabel 4 naskah.

---

## Catatan batas model

- Tetapan redaman dianggap tetap; pada perangkat nyata viskositas minyak peredam
  turun ketika suhu naik, sehingga pintu yang sama menutup lebih cepat pada
  siang hari.
- Lengan penghubung penutup otomatis nyata membuat lengan torsi efektif berubah
  terhadap sudut, sehingga `k` dan `c` efektif tidak benar-benar tetap.
- Mekanisme *latch speed*, yang sengaja mengurangi redaman pada beberapa derajat
  terakhir, tidak dimodelkan.
- Gesekan kering pada engsel diabaikan.
- Model berlaku sampai daun pintu pertama kali mencapai ambang penutupan. Pada
  kasus redaman kurang, kurva yang menembus sudut nol tidak terjadi pada pintu
  nyata karena daun pintu sudah membentur kusen; bagian itu harus dibaca sebagai
  ukuran kerasnya benturan.
