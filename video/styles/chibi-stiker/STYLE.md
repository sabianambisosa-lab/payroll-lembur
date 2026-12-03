# Chibi Stiker (default)

**Status:** siap pakai. `template.html` sudah teruji untuk 9:16, 16:9 dan 1:1, dengan dan tanpa voice-over.
**Contoh hasil:** `video/proyek/contoh-langit/`

**Referensi gaya:** lembar stiker tokoh utama (`video/karakter/tokoh-utama/sumber/sheet-asli.png`).
Semua keputusan visual di bawah ini diturunkan dari gambar itu.

Video dibawakan oleh tokoh chibi. Tokoh tampil sebagai kartu stiker besar yang "hidup": memantul,
bernapas, dan berganti ekspresi mengikuti kalimat. Isi skrip muncul di balon kata. Latar video
berganti warna pastel mengikuti emosi ekspresi yang sedang tampil, dan efek komik (kilau, hati,
garis hujan, garis kaget, tanda tanya) muncul di sekitarnya. Rasanya seperti stiker chat yang bercerita.

## Ciri visual dari referensi

- **Tokoh:** chibi anime ±2 kepala, garis tepi gelap tebal, pewarnaan lembut, pipi merona.
- **Latar:** pastel lembut, satu warna per emosi, ditambah dua cahaya putih samar yang bergeser pelan.
- **Efek komik:** kilau ✦ kuning, hati merah, tanda marah merah, garis kaget, garis hujan untuk sedih, "?".
- **Tulisan:** huruf tebal membulat, gelap, dengan garis tepi putih tebal (seperti label stiker aslinya).

## Token

| Token | Nilai | Dipakai untuk |
|---|---|---|
| `--ink` | `#1F2433` | teks, garis balon kata |
| `--paper` | `#FFFDF8` | isi balon kata |
| garis tepi judul | putih, 8,5% ukuran huruf | judul & kata seru (gaya label stiker) |
| `--accent` | `#3B82F6` (biru label "Sedih") | sorotan kata di balon, label, nomor daftar, tombol |
| `--pop` | `#F59E0B` (kuning kilau) | angka besar, sorotan di judul & kata seru |
| Latar adegan | `warna_latar` ekspresi di `ekspresi.json` | crossfade 0,45 dtk saat ekspresi berganti |
| Font | Nunito 800 / 600 | semua teks |

Kelompok warna latar (dari `ekspresi.json`):

| Kelompok | Contoh | Warna |
|---|---|---|
| Positif hangat | senang, bangga, bercanda | `#FDEDAC`, `#FDE6B8`, `#FDF3B5` |
| Positif sejuk | tertawa, lega, ramah, setuju | `#BDD9FC`, `#C2DCFA`, `#C9E4FD`, `#E1ECFD` |
| Cinta/malu | cinta, gemas, tersipu | `#FDC8DE`, `#FDD2D7`, `#FCBFB6` |
| Marah | marah, mengamuk | `#FCC4B4`, `#FC9B86` |
| Sedih/cemas | sedih, pasrah, cemas, takut | `#C1C6E6`, `#C1C1D2`, `#D3D9F1`, `#CFDAF3` |
| Penjelasan | menjelaskan, bingung, rahasia | `#F7E1BC`, `#FDE6B1`, `#F1DABA` |

## Tata letak (px)

| Format | Kartu tokoh (x, y, sisi) | Area balon kata (x, y, lebar × tinggi) | Huruf balon | Zona aman (atas / bawah) |
|---|---|---|---|---|
| 9:16 (1080×1920) | 200, 820, 680 → tepi bawah 1500 | 70, 250, 940 × 520, di atas kartu, ekor ke bawah | 68 | 250 / 420 |
| 16:9 (1920×1080) | 150, 210, 660, sisi kiri | 880, 90, 920 × 900, di kanan, ekor ke kiri | 66 | 90 / 90 |
| 1:1 (1080×1080) | 315, 570, 450 | 60, 60, 960 × 480, di atas kartu | 54 | 60 / 60 |

- Kartu tokoh berupa kartu putih bersudut bulat dengan bayangan lembut, seperti stiker yang ditempel.
- Teks yang terlalu panjang otomatis dikecilkan (paling kecil 55%). Kata tidak pernah dipenggal. Kalau tetap tidak muat, render gagal dengan pesan "pecah jadi 2 adegan".

## Gerak

- **Tokoh masuk (awal video):** dari bawah, `scale 0.5→1`, `back.out(1.7)`, 0,6 dtk. Kartu tidak pernah keluar layar sampai video selesai.
- **Ganti ekspresi:** kartu mengecil ke 0,9 (0,1 dtk), gambar diganti, lalu memantul kembali ke 1 (`back.out(3.2)`, 0,38 dtk). Adegan berurutan dengan ekspresi sama tidak memantul.
- **Bernapas:** sepanjang video kartu naik-turun 12px (siklus 2,4 dtk) dan miring ±1,5° (siklus 3,4 dtk), `sine.inOut`. Tokoh tidak pernah benar-benar diam.
- **Suasana per ekspresi** (efek + aksen gerak, ditentukan otomatis dari nama/kelompok ekspresi):

  | Suasana | Ekspresi | Efek di sekitar kartu | Aksen kartu |
  |---|---|---|---|
  | ceria | kelompok `positif` lainnya | 7 kilau berdenyut | lompat kecil 46px lalu memantul |
  | cinta | cinta, gemas, tersipu | 6 hati naik pelan | naik-turun lembut |
  | marah | marah, mengamuk, kesal | 3 tanda marah berdenyut | getar ±7px |
  | sedih | sedih, menangis, pasrah, cemas, takut, lelah | garis hujan jatuh | turun 28px |
  | kejut | terkejut, syok, kelompok `kejutan` | garis kaget meledak | getar cepat lalu zoom 1,06 |
  | tanya | bingung, berpikir | dua "?" bergoyang | miring −4° |
  | jelas | menjelaskan, kelompok `penjelasan` | 3 kilau | naik sedikit (miring ke balon di 16:9) |
  | netral | lainnya | — | angguk kecil |

- **Balon kata:** muncul dari arah ekornya (`scale 0→1`, `back.out(2)`, 0,38 dtk), lalu kata-katanya meletup satu per satu. Kata `*sorotan*` berwarna `--accent`.
- **Pergantian adegan:** isi lama mengecil ke arah tokoh sambil memudar (0,25 dtk); latar dan ekspresi berganti bersamaan dengan isi baru.
- **Angka:** dihitung naik dari 0 selama 1,1 dtk (`power2.out`), format Indonesia (koma desimal, titik ribuan).
- **Penutup (`cta`):** kartu bergoyang ±5° dua kali (melambai), tombol meletup lalu berdenyut.

## Tipe adegan

Kontrak sama dengan style lain (lihat SKILL.md). Setiap adegan **wajib** punya `ekspresi` (nama di
`video/karakter/tokoh-utama/ekspresi.json`). Render gagal kalau nama ekspresinya tidak ada.

| `tipe` | Field | Tampilan | Durasi otomatis (dtk) |
|---|---|---|---|
| `bicara` | `teks` | balon kata berisi kalimat (tipe paling sering) | 1.0 + 0.40×kata, dibatasi 2.2–7 |
| `reaksi` | `teks` (1–5 kata seru) | kata seru raksasa bergaris putih, miring, tanpa balon | max(1.6, 1.0 + 0.40×kata) |
| `judul` | `teks`, `label`? | judul besar bergaya label stiker, label berupa pil biru | max(2.6, 1.4 + 0.38×kata) |
| `angka` | `angka`, `teks`, `awalan`?, `akhiran`?, `desimal`? | balon berisi angka besar `--pop` yang dihitung naik + keterangan | max(3.0, 2.0 + 0.38×kata) |
| `daftar` | `item[]`, `judul`? | balon berisi poin bernomor yang muncul bergantian | 1.0 + 0.38×kata judul + Σ(0.55 + 0.38×kata item) |
| `cta` | `teks`, `tombol`? | balon + tombol pil, tokoh melambai | max(3.2, 1.8 + 0.40×kata) |

- Semua adegan bisa diberi `dur: 4.5` untuk mengunci durasi secara manual.
- Dengan voice-over, durasi tiap adegan diambil dari `timing.js` (lihat SKILL.md bagian Audio) dan rumus di atas tidak dipakai.
- Field `ucapan` (opsional) berisi kalimat yang diucapkan di adegan itu bila berbeda jauh dari yang tampil (mis. angka "Rp2.500.000" dibaca "dua juta lima ratus ribu rupiah"). Hanya dipakai penyelaras suara untuk menghitung kata.
- `\n` di `teks` membuat baris baru.

## Jangan

- Jangan menampilkan dua tokoh sekaligus atau mencerminkan gambar tokoh.
- Jangan menaruh teks di atas wajah tokoh.
- Jangan ganti ekspresi lebih cepat dari 1,2 dtk sekali, karena penonton butuh waktu membaca wajahnya.
- Jangan memakai ekspresi yang sama lebih dari 2 adegan berturut-turut (kecuali `menjelaskan` di bagian penjelasan yang panjang).
