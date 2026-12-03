---
name: skrip-ke-video
description: Use when the user sends a video script (skrip/naskah) and wants an animated video made from it, or says "buat video", "jadikan video", "animasikan skrip ini", "render ulang video", asks to change a video's duration/format/style, or wants to add or change a saved animation style in video/styles/.
---

# Skrip → Video Animasi

Pengguna **hanya menyiapkan skrip**. Claude langsung mengerjakannya sampai MP4 jadi dan terkirim,
tanpa bertanya di tengah jalan. Hal yang tidak disebut di skrip memakai **default**, dan setiap
asumsi ditulis di laporan akhir supaya pengguna bisa minta revisi.

Prinsip:
1. **Durasi mengikuti skrip.** Durasi dihitung dari jumlah kata per adegan (atau dari panjang voice-over), bukan ditebak.
2. **Style konsisten.** Pakai `video/styles/<style>/template.html` apa adanya. Yang ditulis per video hanya data `video.js`.
3. **Kata-kata skrip tidak diubah.** Claude hanya memecahnya menjadi layar, memilih tipe adegan, dan menandai sorotan.
4. **Bukti sebelum klaim.** Storyboard diperiksa sebelum render final, dan durasi file dicek setelah render.

## Peta folder

```
.claude/skills/skrip-ke-video/SKILL.md     ← dokumen ini
video/
  engine/    setup.sh · render.cjs · package.json        alat render (Playwright → ffmpeg)
  styles/    README.md (daftar style + default ⭐)
             <style>/STYLE.md      token, gerak, tipe adegan, rumus durasi
             <style>/template.html implementasi teruji (dipakai ulang)
  karakter/  tokoh-utama/KARAKTER.md  daftar 36 ekspresi + aturan memilih ekspresi
             tokoh-utama/ekspresi/*.png · ekspresi.json · katalog.png
  skrip/     TEMPLATE.md · skrip-skrip pengguna
  assets/    fonts/ (diunduh setup.sh) · audio/ (VO & musik dari pengguna)
  proyek/<slug>/  skrip.md · video.js · index.html · build/ (mp4, poster, storyboard; tidak di-commit)
```

## Default (dipakai bila skrip tidak menyebutkan)

| Pengaturan | Default | Header skrip untuk mengubah |
|---|---|---|
| Format | 9:16, 1080×1920, 30 fps | `format: 16:9` / `1:1` |
| Style | yang bertanda ⭐ di `video/styles/README.md` (saat ini `chibi-stiker`) | `style: <nama-folder>` |
| Tokoh | `tokoh-utama` membawakan video, ekspresi dipilih per adegan | `tokoh: tidak` (video tanpa tokoh → style neo-kinetic) |
| Durasi | otomatis dari skrip | `durasi: 30s` |
| Suara | tanpa voice-over, tanpa musik | `voiceover: <file>` · `musik: <file>` |
| Judul/slug | dari `judul:` atau kalimat pertama | `judul: ...` |

Skrip boleh ditempel langsung di chat tanpa header. Format lengkapnya ada di `video/skrip/TEMPLATE.md`.

## Alur kerja (jalankan berurutan, tanpa bertanya)

1. **Setup.** Jalankan sekali per sesi: `bash video/engine/setup.sh`. Hasilnya harus `setup ok`.
2. **Proyek.** Tentukan slug (huruf kecil, tanda hubung, ≤ 40 karakter) lalu buat `video/proyek/<slug>/`. Kalau folder itu sudah ada dan pengguna tidak minta render ulang, tambahkan akhiran `-2`. Simpan skrip asli sebagai `skrip.md`.
3. **Style.** Pakai header `style:`, atau style ⭐ kalau tidak ada. Kalau style itu belum punya `template.html`, kerjakan bagian "Style tanpa template" dulu. Salin `video/styles/<style>/template.html` ke `video/proyek/<slug>/index.html`.
4. **Adegan.** Pecah skrip menjadi adegan (aturannya di bawah) lalu tulis `video/proyek/<slug>/video.js`:
   ```js
   window.VIDEO = {
     judul: 'Cara Hitung Lembur', format: '9:16',   // target: 30  ← hanya bila header durasi diisi
     adegan: [
       { tipe: 'judul', label: 'Cara Hitung Lembur', teks: 'Hitung lembur karyawan *tanpa ribet*.' },
       { tipe: 'angka', label: 'Jam pertama', angka: 1.5, akhiran: '×', teks: 'dibayar 1,5 kali *upah sejam*' },
       { tipe: 'daftar', judul: 'Yang perlu kamu siapkan:', item: ['Gaji pokok', 'Jumlah jam lembur'] },
       { tipe: 'cta', teks: 'Biar aplikasi yang *menghitung*.', tombol: 'Coba sekarang' },
     ],
   };
   ```
   Field setiap tipe adegan tercantum di `STYLE.md` style yang dipakai. Contoh lengkap ada di `video/proyek/contoh-lembur/`.
5. **Storyboard.** Jalankan `node video/engine/render.cjs video/proyek/<slug>/index.html --storyboard`, lalu **buka `build/storyboard.png` dengan Read** dan periksa checklist storyboard. Kalau ada yang salah, perbaiki `video.js` dan ulangi. Kalau render menolak (pesan `GAGAL: cek halaman`), ikuti pesannya, misalnya memecah adegan yang terlalu panjang.
6. **Render final.** Jalankan `node video/engine/render.cjs video/proyek/<slug>/index.html [--vo video/assets/audio/<f>] [--musik video/assets/audio/<f>]`. Kecepatannya sekitar 11 frame/detik, jadi video 60 detik butuh ±3 menit. Untuk video di atas 60 detik, jalankan di background. Render dianggap berhasil hanya kalau baris terakhirnya `OK: ... durasi X (rencana X)`.
7. **Kirim.** Gunakan SendUserFile dengan `[build/<slug>.mp4, build/poster.jpg]`.
8. **Laporan.** Tulis sesuai format di bawah.
9. **Simpan.** Commit `skrip.md`, `video.js`, dan `index.html` proyek (folder `build/` diabaikan git), lalu push ke branch kerja.

## Memecah skrip menjadi adegan

- **Unit dasar:** satu paragraf (dipisah baris kosong) = satu adegan. Paragraf yang melebihi batas kata dipecah di batas kalimat atau koma.
- **Batas kata per adegan:** 9:16 dan 1:1 ≤ 12 kata; 16:9 ≤ 18 kata.
- **Memilih tipe:**

  | Isi kalimat | `tipe` |
  |---|---|
  | Kalimat pertama / pembuka | `judul` (`label` = judul video atau topik 1–3 kata yang **ada di skrip**) |
  | Ada angka kunci: "x kali", %, Rp, jumlah, tahun | `angka` (angkanya tampil besar, kalimatnya jadi `teks`) |
  | Menyebut 2–5 hal berurutan (koma, titik dua, atau bullet) | `daftar` |
  | Kalimat terakhir berupa ajakan | `cta` (`tombol` = frasa ajakan 2–5 kata dari skrip) |
  | Selain itu | `teks` |

- **Ekspresi tokoh** (style dengan tokoh): setiap adegan wajib punya `ekspresi`. Cara memilihnya ada di `video/karakter/tokoh-utama/KARAKTER.md` bagian "Memilih ekspresi per adegan". Kalimat seru pendek ("Hah?!", "Wah!") jadi tipe `reaksi`.
- **Petunjuk dalam kurung siku** dari pengguna: `[durasi: 5s]` → `dur: 5`; `[visual: angka]` → paksa tipe tersebut; `[ekspresi: terkejut]` → paksa ekspresi; `[tanpa sorotan]` → tanpa `*`. Petunjuk ini tidak ikut tampil di layar.
- **Sorotan:** pakai tanda `*...*` dari pengguna. Kalau tidak ada, pilih 1–2 kata kunci per adegan (kata benda atau angka intinya).
- **Kata tetap utuh:** semua kata skrip muncul, dengan urutan yang sama. Yang boleh hanya memindahkan sebagian kata ke `label`, `judul` daftar, atau `tombol`, mengubah enumerasi menjadi `item`, dan menulis angka sebagai `angka` di samping kalimatnya.

## Durasi

- Template menghitung durasi tiap adegan dari jumlah kata. Patokannya ±0,4 detik per kata (≈150 kata/menit) ditambah waktu animasi; rumus per tipe ada di `STYLE.md`. Tabel rencananya dicetak `render.cjs` sebelum render.
- **Dengan voice-over:** semua durasi diskalakan proporsional sehingga total video = panjang audio + 0,6 detik. Dengan begitu panjang video pasti sama dengan suaranya.
- **Dengan `durasi: Ns`:** isi `target: N` di `video.js`, maka durasi diskalakan ke N detik. Render menolak target yang terlalu pendek untuk dibaca (skala < 0,7). Kalau ditolak, beri tahu pengguna berapa detik minimal yang dibutuhkan.
- **Batas platform** (cukup disebut di laporan, tidak memblokir): Shorts ≤ 60 dtk, TikTok/Reels paling efektif ≤ 60–90 dtk.

## Checklist storyboard

- [ ] Tidak ada teks terpotong atau terlalu dekat ke tepi. Pada 9:16 tidak ada teks di 250 px teratas dan 420 px terbawah (tertutup UI Reels/TikTok).
- [ ] Isi dan urutan adegan sama dengan skrip; tidak ada kata yang hilang atau bertambah.
- [ ] Sorotan 1–2 per adegan dan jatuh pada kata yang tepat.
- [ ] Ekspresi tokoh cocok dengan nada kalimat, dan tidak ada ekspresi yang sama lebih dari 2 adegan berturut-turut.
- [ ] Angka tampil dengan format Indonesia (koma desimal, titik ribuan, `Rp` tanpa spasi).
- [ ] Tidak ada adegan kosong, dan tidak ada dua adegan berturut-turut yang tampak identik.

## Audio

- **Voice-over rekaman sendiri:** pengguna menaruh file di `video/assets/audio/` lalu render dengan `--vo`. Durasi video otomatis mengikuti audio.
- **Musik latar:** `--musik`. Volumenya otomatis 0,12 bila ada VO dan 0,35 bila tanpa VO, diulang kalau lebih pendek dari video, dan memudar di 1,5 detik terakhir. Pakai hanya musik yang hak pakainya dimiliki pengguna.
- **Tanpa audio:** ini default. Untuk sosmed, sarankan pengguna menambah musik dari pustaka lagu aplikasinya (bebas klaim hak cipta).
- **Suara otomatis (TTS):** belum tersedia di environment ini karena host model suara (huggingface.co) diblokir jaringan. Kalau pengguna meminta TTS, ajukan penambahan host itu lewat pengaturan environment, pasang Piper (punya suara `id_ID`), hasilkan `vo.wav`, lalu render dengan `--vo`. Jangan diam-diam membuat video tanpa suara kalau pengguna meminta suara.

## Style tanpa template

Untuk style yang `STYLE.md`-nya berstatus "spesifikasi saja":
1. Salin `video/styles/neo-kinetic/template.html` sebagai titik awal (kontrak dan auto-fit-nya sudah benar). Ganti token CSS, `@font-face`, pembangun adegan, dan geraknya sesuai `STYLE.md`. Kalau font baru, tambahkan ke `setup.sh`.
2. Uji dengan salinan `video/proyek/contoh-lembur/video.js`: storyboard 9:16 dan 16:9 harus lolos checklist.
3. Simpan sebagai `video/styles/<style>/template.html`, ubah Status di `STYLE.md` menjadi "siap pakai", dan perbarui tabel di `video/styles/README.md`.
4. Setelah itu baru render video pengguna.

**Style baru dari permintaan pengguna** ("buat style seperti …", "pakai warna brand saya"): buat folder kebab-case baru berisi `STYLE.md` dengan bagian Token, Gerak, dan Tipe adegan, lalu kerjakan langkah 1–4 di atas. Ambil prinsip gayanya saja (palet, ritme, jenis gerak); jangan menyalin persis aset atau identitas brand milik pihak lain.

## Kontrak template (wajib untuk setiap `template.html`)

| Global | Isi |
|---|---|
| `window.VIDEO` | data dari `video.js` (dimuat lewat `<script src="video.js">`) |
| `window.READY` | `true` setelah font termuat dan timeline selesai dibangun |
| `window.SIZE` | `{ w, h }` sesuai format |
| `window.DUR` | total detik |
| `window.PLAN` | `[{ no, tipe, mulai, durasi, kata, teks }]` |
| `window.CHECK()` | array pesan error (font gagal, teks tidak muat, target terlalu pendek); kosong = lolos |
| `window.seek(t)` | pindah ke detik `t`; **tidak boleh mengembalikan nilai** |

- Semua aset dimuat dari disk lewat path relatif `../../engine/node_modules/...` dan `../../assets/fonts/...`. Tidak boleh ada URL `http(s)`.
- Semua gerak ada di satu timeline GSAP yang di-pause. Jangan pakai CSS animation, `setTimeout`, `Date.now`, atau `Math.random`, supaya setiap frame identik saat dirender ulang.

## Masalah yang pernah terjadi

| Gejala | Penyebab | Solusi |
|---|---|---|
| Render diam saja tanpa error | `window.seek` mengembalikan timeline GSAP, lalu Playwright macet menserialisasinya | `window.seek = t => { tl.seek(t, false); }` |
| Render macet saat memuat halaman | halaman memuat Google Fonts/CDN, sedangkan Chromium headless tidak lewat proxy | aset lokal lewat `setup.sh`; `render.cjs` memblokir URL non-file supaya gagal cepat |
| `GAGAL: font ... gagal dimuat` | file font belum diunduh di sesi ini | `bash video/engine/setup.sh` |
| `EPIPE` di akhir render | output `render.cjs` di-pipe ke `head` | jangan memotong stdout; simpan ke file log bila perlu |
| Teks tertutup tombol TikTok/Reels | teks masuk area atas/bawah | patuhi zona aman di `STYLE.md` (template sudah menerapkannya) |

## Format laporan akhir

```
✅ Video selesai: video/proyek/<slug>/build/<slug>.mp4 (file terlampir)
9:16 · neo-kinetic · 32,8 detik · 7 adegan · tanpa suara

| # | Tipe | Mulai | Durasi | Teks |
|---|------|-------|--------|------|
| 1 | judul | 0,0 | 4,4 | Hitung lembur karyawan tanpa ribet. |
| … |

Asumsi: <setiap default atau pilihan yang Claude ambil sendiri, satu baris per asumsi>
Untuk revisi, balas misalnya: "adegan 3 lebih lama", "ganti ke 16:9", "pakai style editorial-bold", "tambah musik".
```

## Revisi

- Untuk merevisi, ubah `video.js` proyek lalu render ulang. Jangan menulis ulang dari nol.
- Perubahan tampilan yang hanya untuk satu video dilakukan di `index.html` proyek. Perubahan yang harus berlaku untuk semua video berikutnya dilakukan di `video/styles/<style>/` (template dan `STYLE.md` bersamaan), dan hanya kalau pengguna memintanya.
