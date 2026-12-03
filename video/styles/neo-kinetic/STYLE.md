# Neo Kinetic (default)

**Status:** siap pakai. `template.html` sudah teruji untuk 9:16, 16:9 dan 1:1.
**Contoh hasil:** `video/proyek/contoh-lembur/`

Tipografi kinetik di latar gelap. Kata muncul satu per satu dari balik "masker", angka penting
dihitung naik, dan latar punya cahaya lembut yang bergerak pelan. Style ini cocok untuk
Reels/TikTok/Shorts, tips singkat, edukasi, dan promo fitur. Kekuatannya ada di teks besar yang
mudah dibaca di HP walau suara dimatikan.

## Token

| Token | Nilai | Dipakai untuk |
|---|---|---|
| `--bg` | `#0B1120` | latar (navy gelap) |
| `--text` | `#F1F5F9` | teks utama |
| `--muted` | `#94A3B8` | teks pendukung (`sub`) |
| `--accent` | `#22D3EE` (cyan) | kata sorotan, label, bar, tombol, titik daftar |
| `--accent2` | `#A3E635` (lime) | angka besar & sorotan di caption angka |
| Font | Plus Jakarta Sans 800 / 500 | judul & teks / teks pendukung |

Ukuran huruf per format (px):

| Format | Kanvas | hero | head | body | label | Zona aman (atas / bawah / samping) |
|---|---|---|---|---|---|---|
| 9:16 | 1080×1920 | 128 | 100 | 62 | 38 | 250 / 420 / 96 |
| 16:9 | 1920×1080 | 150 | 112 | 64 | 34 | 120 / 120 / 180 |
| 1:1 | 1080×1080 | 116 | 88 | 54 | 30 | 120 / 120 / 110 |

Teks yang terlalu panjang otomatis dikecilkan (paling kecil 55%). Kalau tetap tidak muat,
render gagal dengan pesan "pecah jadi 2 adegan".

## Gerak

- **Masuk:** tiap kata naik dari balik masker (`yPercent 115→0`, 0.7–0.8 dtk, `power4.out`, jeda antarkata 0.05–0.07 dtk).
- **Aksen:** bar memanjang `expo.out`; angka & tombol muncul dengan `back.out(1.8)`; angka dihitung naik 1.2 dtk (`power2.out`), format Indonesia (koma desimal).
- **Selama adegan:** isi membesar pelan 1.00→1.03 (efek kamera mendekat).
- **Keluar:** naik 60px sambil memudar, 0.35 dtk `power2.in`, lalu langsung ganti adegan (tanpa crossfade).
- **Latar:** dua cahaya (cyan & lime) bergeser pelan sepanjang video, ditambah grid tipis yang bergerak ke bawah.

## Tipe adegan (isi `video.js`)

| `tipe` | Field | Dipakai untuk | Durasi otomatis (dtk) |
|---|---|---|---|
| `judul` | `teks`, `label`? | kalimat pembuka / judul | max(2.6, 1.4 + 0.38×kata) |
| `teks` | `teks`, `sub`? | satu gagasan / kalimat | 1.2 + 0.40×kata, dibatasi 2.2–7 |
| `angka` | `angka`, `teks`, `label`?, `awalan`?, `akhiran`?, `desimal`? | angka, persen, rupiah, statistik | max(3.0, 2.0 + 0.38×kata) |
| `daftar` | `item[]`, `judul`? | 2–5 poin berurutan | 1.0 + 0.38×kata judul + Σ(0.55 + 0.38×kata item) |
| `cta` | `teks`, `tombol`? | penutup / ajakan | max(3.2, 1.8 + 0.40×kata) |

- Semua adegan bisa diberi `dur: 4.5` untuk mengunci durasi secara manual.
- Di `teks`, `*kata*` diberi warna aksen. Sorotan boleh lebih dari satu kata (`*tanpa ribet*.`). `\n` membuat baris baru.
- `angka` contoh: `{ tipe:'angka', angka: 2500000, awalan:'Rp', teks:'rata-rata lembur per bulan' }` → "Rp2.500.000".

## Aturan isi agar tetap bagus

- Satu layar = satu gagasan. Maksimal ±12 kata per adegan untuk 9:16 dan ±18 kata untuk 16:9.
- Sorot 1–2 kata kunci per adegan, jangan lebih.
- `tombol` cukup 2–5 kata.
- `label` berupa 1–3 kata. Label selalu ditulis huruf kapital semua.
