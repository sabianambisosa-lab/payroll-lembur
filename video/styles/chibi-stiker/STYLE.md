# Chibi Stiker (default)

**Status:** spesifikasi saja, `template.html` belum ada. Template dibuat saat style ini pertama
kali dipakai (lihat SKILL.md bagian "Style tanpa template"), lalu disimpan di folder ini.

**Referensi gaya:** lembar stiker tokoh utama (`video/karakter/tokoh-utama/sumber/sheet-asli.png`).
Semua keputusan visual di bawah ini diturunkan dari gambar itu.

Video dibawakan oleh tokoh chibi. Tokoh tampil sebagai kartu stiker besar yang "hidup": memantul,
bergoyang, dan berganti ekspresi mengikuti kalimat. Isi skrip muncul di balon kata. Latar video
berganti warna pastel mengikuti emosi ekspresi yang sedang tampil, dan efek komik (kilau, hati,
tetes keringat, garis kaget) melayang di sekitarnya. Rasanya seperti stiker chat yang bercerita.

## Ciri visual dari referensi

- **Tokoh:** chibi anime ±2 kepala, garis tepi gelap tebal, pewarnaan lembut, pipi merona.
- **Latar:** cat air pastel dengan tepi lembut, satu warna per emosi.
- **Efek komik:** kilau ✦ kuning, hati merah, tetes keringat biru, tanda marah 💢 merah, garis kaget, garis hujan untuk sedih, "?", "!!", "ZZZ", balon "…".
- **Tulisan:** huruf tebal membulat, gelap, dengan garis tepi putih tebal (seperti label stiker aslinya).

## Token

| Token | Nilai | Dipakai untuk |
|---|---|---|
| `--ink` | `#1F2433` | teks, garis balon kata |
| `--paper` | `#FFFDF8` | isi balon kata, kartu daftar |
| `--stroke` | `#FFFFFF`, 10px | garis tepi teks judul (gaya label stiker) |
| `--accent` | `#3B82F6` (biru label "Sedih") | sorotan kata, nomor |
| `--pop` | `#F59E0B` (kuning kilau) | angka besar, kilau |
| `--love` | `#EF4444` | hati, tanda marah, tanda ✕ |
| Latar adegan | `warna_latar` ekspresi di `ekspresi.json` | berganti mengikuti ekspresi |
| Font | Nunito 800 / 600 | judul & balon / teks kecil |

Kelompok warna latar (dari `ekspresi.json`):

| Kelompok | Contoh | Warna |
|---|---|---|
| Positif hangat | senang, bangga, bercanda | `#FDEDAC`, `#FDE6B8`, `#FDF3B5` |
| Positif sejuk | tertawa, lega, ramah, setuju | `#BDD9FC`, `#C2DCFA`, `#C9E4FD`, `#E1ECFD` |
| Cinta/malu | cinta, gemas, tersipu | `#FDC8DE`, `#FDD2D7`, `#FCBFB6` |
| Marah | marah, mengamuk | `#FCC4B4`, `#FC9B86` |
| Sedih/cemas | sedih, pasrah, cemas, takut | `#C1C6E6`, `#C1C1D2`, `#D3D9F1`, `#CFDAF3` |
| Penjelasan | menjelaskan, bingung, rahasia | `#F7E1BC`, `#FDE6B1`, `#F1DABA` |

## Tata letak

| Format | Kartu tokoh | Balon kata | Zona aman (atas / bawah / samping) |
|---|---|---|---|
| 9:16 (1080×1920) | lebar 760, tengah, tepi bawah di y≈1420 | di atas kartu, lebar maks 900, ekor menunjuk ke tokoh | 250 / 420 / 70 |
| 16:9 (1920×1080) | tinggi 760, sisi kiri | di kanan, lebar maks 900 | 80 / 80 / 120 |
| 1:1 (1080×1080) | lebar 600, kiri bawah | kanan atas | 70 / 70 / 70 |

- Kartu tokoh diberi bayangan lembut (`0 30px 60px rgba(31,36,51,.18)`) dan garis putih 12px, seperti stiker yang ditempel.
- Latar video = warna ekspresi + tekstur cat air halus (gradien radial dua titik) + efek komik yang melayang.

## Gerak

- **Tokoh masuk (adegan pertama):** dari bawah, `scale 0.6→1.06→1`, `back.out(1.7)`, 0.6 dtk.
- **Ganti ekspresi:** kartu lama mengecil (scale 0.92, 0.1 dtk), gambar diganti, lalu kartu memantul ke 1.04→1 (`back.out(3)`, 0.25 dtk). Bersamaan muncul ledakan kecil 6–8 kilau dari belakang kartu.
- **Diam/bernapas:** selama adegan, kartu naik-turun 8px dan miring ±1.5°, siklus 2.4 dtk `sine.inOut`. Gerak diam ini harus tetap ada, supaya tokoh tidak pernah benar-benar beku.
- **Aksen per kelompok ekspresi:**
  - `kejutan`: getar cepat (x ±10px, 6 kali dalam 0.3 dtk) lalu zoom 1.08.
  - Marah: getar ±6px berulang pelan.
  - Sedih: kartu turun 20px, latar sedikit gelap, garis hujan jatuh.
  - Positif: lompat kecil (y −30px), kilau berputar.
  - `penjelasan`: kartu miring sedikit ke arah balon kata.
- **Balon kata:** muncul dari ekor ke arah tokoh (`scale 0→1`, `back.out(2)`, 0.35 dtk), lalu kata-katanya muncul satu per satu (jeda 0.04 dtk). Kata `*sorotan*` berwarna `--accent` dan memantul sekali.
- **Pergantian adegan:** balon lama mengecil ke ekornya, latar bergeser warna (crossfade 0.4 dtk), dan ekspresi berganti. Kartu tokoh tidak keluar layar di antara adegan; hanya ekspresinya yang berubah.
- **Penutup:** tokoh `ramah` atau `antusias` melambai (kartu goyang ±4° dua kali), lalu tombol CTA muncul.

## Tipe adegan

Kontrak sama dengan neo-kinetic (lihat SKILL.md). Setiap adegan punya field `ekspresi` (nama file
di `ekspresi.json`) yang wajib diisi.

| `tipe` | Field | Tampilan | Durasi otomatis (dtk) |
|---|---|---|---|
| `bicara` | `teks`, `ekspresi` | tokoh + balon kata (tipe paling sering) | 1.0 + 0.40×kata, dibatasi 2.2–7 |
| `reaksi` | `teks` (1–3 kata seru), `ekspresi` | tokoh besar di tengah + kata seru raksasa bergaris putih ("HAH?!") | max(1.6, 1.0 + 0.4×kata) |
| `judul` | `teks`, `label`?, `ekspresi` | judul besar bergaya label stiker di atas tokoh | max(2.6, 1.4 + 0.38×kata) |
| `angka` | `angka`, `teks`, `awalan`?, `akhiran`?, `ekspresi` | angka besar `--pop` dihitung naik di samping tokoh | max(3.0, 2.0 + 0.38×kata) |
| `daftar` | `item[]`, `judul`?, `ekspresi` | kartu kertas berisi poin di samping tokoh (`menjelaskan`) | seperti neo-kinetic |
| `cta` | `teks`, `tombol`?, `ekspresi` | tokoh melambai + tombol | max(3.2, 1.8 + 0.40×kata) |

## Jangan

- Jangan menampilkan dua tokoh sekaligus atau mencerminkan gambar tokoh.
- Jangan menaruh teks di atas wajah tokoh.
- Jangan ganti ekspresi lebih cepat dari 1.2 dtk sekali, karena penonton butuh waktu membaca wajahnya.
