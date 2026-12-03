---
name: skrip-ke-video
description: Use when the user sends a video script (skrip/naskah) and wants an animated video made from it, or says "buat video", "jadikan video", "animasikan skrip ini", "render ulang video", asks to change a video's duration/format/style, or wants to add or change a saved animation style in video/styles/.
---

# Skrip → Video Animasi

Pengguna **hanya menyiapkan skrip**. Claude langsung mengerjakannya sampai MP4 jadi dan terkirim,
tanpa bertanya di tengah jalan. Hal yang tidak disebut di skrip memakai **default**, dan setiap
asumsi ditulis di laporan akhir supaya pengguna bisa minta revisi.

Prinsip:
1. **Durasi mengikuti skrip.** Durasi dihitung dari jumlah kata per adegan, atau dari jeda di voice-over bila ada suara, bukan ditebak.
2. **Style konsisten.** Pakai `video/styles/<style>/template.html` apa adanya. Yang ditulis per video hanya data `video.js`.
3. **Kata-kata skrip tidak diubah.** Claude hanya memecahnya menjadi layar, memilih tipe adegan, dan menandai sorotan.
4. **Bukti sebelum klaim.** Storyboard diperiksa sebelum render final, dan durasi file dicek setelah render.

## Peta folder

```
.claude/skills/skrip-ke-video/SKILL.md     ← dokumen ini
video/
  engine/    setup.sh · render.cjs · package.json        alat render (Playwright → ffmpeg)
             selaraskan.cjs                               cocokkan adegan dengan jeda voice-over → timing.js
             buat-musik.py                                musik latar orisinal sepanjang video (--musik otomatis)
  styles/    README.md (daftar style + default ⭐)
             <style>/STYLE.md      token, gerak, tipe adegan, rumus durasi
             <style>/template.html implementasi teruji (dipakai ulang)
  karakter/  tokoh-utama/KARAKTER.md  daftar 36 ekspresi + aturan memilih ekspresi
             tokoh-utama/potongan/*.png + potongan.js   tokoh tanpa latar yang dipakai video
             tokoh-utama/ekspresi/*.png · ekspresi.json · ekspresi.js · katalog.png   kartu sumber & data
  skrip/     TEMPLATE.md · skrip-skrip pengguna
  assets/    fonts/ (diunduh setup.sh) · audio/ (musik dari pengguna)
  proyek/<slug>/  skrip.md · video.js · index.html · vo.<ext> + timing.js (bila ada suara)
                  build/ (mp4, poster, storyboard; tidak di-commit)
```

## Default (dipakai bila skrip tidak menyebutkan)

| Pengaturan | Default | Header skrip untuk mengubah |
|---|---|---|
| Format | 9:16, 1080×1920, 30 fps | `format: 16:9` / `1:1` |
| Style | yang bertanda ⭐ di `video/styles/README.md` (saat ini `chibi-stiker`) | `style: <nama-folder>` |
| Tokoh | `tokoh-utama` membawakan video, ekspresi dipilih per adegan | `tokoh: tidak` (video tanpa tokoh → style neo-kinetic) |
| Durasi | otomatis dari skrip | `durasi: 30s` |
| Suara | tanpa suara, kecuali pengguna mengirim file audio bersama skrip | `voiceover: ya` · `musik: ya` (musik orisinal otomatis) · `musik: <file>` |
| Judul/slug | dari `judul:` atau kalimat pertama | `judul: ...` |

Skrip boleh ditempel langsung di chat tanpa header. Format lengkapnya ada di `video/skrip/TEMPLATE.md`.

## Alur kerja (jalankan berurutan, tanpa bertanya)

1. **Setup.** Jalankan sekali per sesi: `bash video/engine/setup.sh`. Hasilnya harus `setup ok`.
2. **Proyek.** Tentukan slug (huruf kecil, tanda hubung, ≤ 40 karakter) lalu buat `video/proyek/<slug>/`. Kalau folder itu sudah ada dan pengguna tidak minta render ulang, tambahkan akhiran `-2`. Simpan skrip asli sebagai `skrip.md`. Kalau pengguna mengirim file voice-over, salin ke `video/proyek/<slug>/vo.<ext>` (ekstensi asli: wav/mp3/m4a/ogg).
3. **Style.** Pakai header `style:`, atau style ⭐ kalau tidak ada. Kalau style itu belum punya `template.html`, kerjakan bagian "Style tanpa template" dulu. Salin `video/styles/<style>/template.html` ke `video/proyek/<slug>/index.html`.
4. **Adegan.** Pecah skrip menjadi adegan (aturannya di bawah) lalu tulis `video/proyek/<slug>/video.js`:
   ```js
   window.VIDEO = {
     judul: 'Kenapa Langit Biru', format: '9:16',   // target: 30  ← hanya bila header durasi diisi
     adegan: [
       { tipe: 'judul', ekspresi: 'antusias', label: 'Tahukah kamu?', teks: 'Kenapa langit warnanya *biru*?' },
       { tipe: 'bicara', ekspresi: 'berpikir', teks: 'Padahal cahaya matahari itu sebenarnya *putih*.' },
       { tipe: 'angka', ekspresi: 'terkejut', angka: 6, awalan: '±', akhiran: '×', teks: 'birunya lebih kuat terhambur daripada *merah*' },
       { tipe: 'reaksi', ekspresi: 'syok', teks: 'Pantas di\nmana-mana *biru*!' },
       { tipe: 'daftar', ekspresi: 'menjelaskan', judul: 'Saat matahari rendah:', item: ['Jalur cahaya lebih panjang', 'Birunya habis terhambur'] },
       { tipe: 'cta', ekspresi: 'senang', teks: 'Ikuti untuk *fakta seru* lainnya!', tombol: 'Ikuti' },
     ],
   };
   ```
   Field setiap tipe adegan tercantum di `STYLE.md` style yang dipakai. Contoh lengkap: `video/proyek/contoh-langit/` (chibi-stiker) dan `video/proyek/contoh-lembur/` (neo-kinetic, tanpa tokoh).
   **Kalau ada voice-over**, lanjutkan dengan menyelaraskan adegan ke suara:
   ```
   node video/engine/selaraskan.cjs video/proyek/<slug> video/proyek/<slug>/vo.<ext>
   ```
   Alat ini mencari jeda di audio lalu menulis `timing.js`, sehingga setiap adegan berganti tepat di jeda antarkalimat. Periksa tabel yang dicetaknya: kolom `mulai` harus masuk akal untuk teks tiap adegan. Arti pesan yang mungkin muncul:
   - Kolom `jeda` menunjukkan panjang jeda yang dipakai di awal tiap adegan. Batas antarparagraf biasanya 0,5–1,5 dtk; kalau ada batas antarparagraf yang hanya ±0,2 dtk, kemungkinan batas itu jatuh di koma tengah kalimat. Periksa teks adegannya.
   - `CATATAN: tidak ada jeda yang cocok di awal adegan N`: wajar bila adegan N adalah potongan dari paragraf yang sama dengan adegan sebelumnya. Kalau adegan N adalah awal paragraf baru, jedanya tidak terbaca: jalankan ulang dengan `--jeda -30` (untuk audio yang berdesis atau berlatar bising).
   - `PERINGATAN: adegan N kurang dari 1,2 dtk`: gabungkan adegan N dengan tetangganya di `video.js`, lalu jalankan ulang.
   Setiap kali jumlah adegan di `video.js` berubah, `selaraskan.cjs` **wajib** dijalankan ulang. Render akan gagal kalau jumlahnya tidak cocok.
5. **Storyboard.** Jalankan `node video/engine/render.cjs video/proyek/<slug>/index.html --storyboard`, lalu **buka `build/storyboard.png` dengan Read** dan periksa checklist storyboard. Kalau ada yang salah, perbaiki `video.js` dan ulangi. Kalau render menolak (pesan `GAGAL: cek halaman`), ikuti pesannya, misalnya memecah adegan yang terlalu panjang.
6. **Render final.** Jalankan `node video/engine/render.cjs video/proyek/<slug>/index.html [--vo video/proyek/<slug>/vo.<ext>] [--musik otomatis | --musik video/assets/audio/<f>]`. Kecepatannya sekitar 11 frame/detik, jadi video 60 detik butuh ±3 menit. Untuk video di atas 60 detik, jalankan di background. Render dianggap berhasil hanya kalau baris terakhirnya `OK: ... durasi X (rencana X)`.
7. **Kirim.** Gunakan SendUserFile dengan `[build/<slug>.mp4, build/poster.jpg]`.
8. **Laporan.** Tulis sesuai format di bawah.
9. **Simpan.** Commit `skrip.md`, `video.js`, dan `index.html` proyek, beserta `vo.<ext>` dan `timing.js` bila ada (folder `build/` diabaikan git), lalu push ke branch kerja. Kalau file suara lebih dari 10 MB, kompres dulu: `ffmpeg -i vo.wav -c:a aac -b:a 160k vo.m4a`, lalu pakai `vo.m4a` untuk selaraskan dan render.

## Memecah skrip menjadi adegan

- **Unit dasar:** satu paragraf (dipisah baris kosong) = satu adegan. Paragraf yang melebihi batas kata dipecah di batas kalimat atau koma. Adegan hasil pecahan (kedua dan seterusnya) diberi `lanjut: true` supaya penyelaras suara tahu batasnya hanya jeda pendek antarkalimat.
- **Batas kata per adegan:** 9:16 dan 1:1 ≤ 12 kata; 16:9 ≤ 18 kata.
- **Memilih tipe:**

  | Isi kalimat | `tipe` |
  |---|---|
  | Kalimat pertama / pembuka | `judul` (`label` = judul video atau topik 1–3 kata yang **ada di skrip**) |
  | Ada angka kunci: "x kali", %, Rp, jumlah, tahun | `angka` (angkanya tampil besar, kalimatnya jadi `teks`) |
  | Menyebut 2–5 hal berurutan (koma, titik dua, atau bullet) | `daftar` |
  | Kalimat terakhir berupa ajakan | `cta` (`tombol` = frasa ajakan 2–5 kata dari skrip) |
  | Selain itu | `teks` (di style bertokoh namanya `bicara`) |

- **Ekspresi tokoh** (style dengan tokoh): setiap adegan wajib punya `ekspresi`. Cara memilihnya ada di `video/karakter/tokoh-utama/KARAKTER.md` bagian "Memilih ekspresi per adegan". Kalimat seru pendek ("Hah?!", "Wah!") jadi tipe `reaksi`.
- **Petunjuk dalam kurung siku** dari pengguna: `[durasi: 5s]` → `dur: 5`; `[visual: angka]` → paksa tipe tersebut; `[ekspresi: terkejut]` → paksa ekspresi; `[tanpa sorotan]` → tanpa `*`. Petunjuk ini tidak ikut tampil di layar.
- **Sorotan:** pakai tanda `*...*` dari pengguna. Kalau tidak ada, pilih 1–2 kata kunci per adegan (kata benda atau angka intinya).
- **Kata tetap utuh:** semua kata skrip muncul, dengan urutan yang sama. Yang boleh hanya memindahkan sebagian kata ke `label`, `judul` daftar, atau `tombol`, mengubah enumerasi menjadi `item`, dan menulis angka sebagai `angka` di samping kalimatnya.

## Durasi

- Template menghitung durasi tiap adegan dari jumlah kata. Patokannya ±0,4 detik per kata (≈150 kata/menit) ditambah waktu animasi; rumus per tipe ada di `STYLE.md`. Tabel rencananya dicetak `render.cjs` sebelum render.
- **Dengan voice-over:** durasi tiap adegan diambil dari `timing.js` (hasil `selaraskan.cjs`), yaitu dari jeda ke jeda di audio, sehingga gambar berganti bersamaan dengan kalimatnya. Total video = panjang audio + 0,6 detik. Tanpa `timing.js`, semua durasi rumus diskalakan proporsional ke panjang audio (cadangan, kurang pas).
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

- **Voice-over (cara utama): pengguna membuat suaranya sendiri di Google AI Studio** lalu mengirim file audio bersama skrip yang sama persis. Langkah yang diberikan ke pengguna:
  1. Buka aistudio.google.com → **Generate speech** → mode **Single-speaker**, pilih suara.
  2. Instruksi gaya: *"Bacakan dalam bahasa Indonesia dengan ceria dan ekspresif. Beri jeda sejenak di antara setiap paragraf."*
  3. Tempel skrip dengan satu paragraf per adegan dan baris kosong di antaranya (tanpa header dan tanpa petunjuk `[...]`), lalu Run dan unduh audionya.
  4. Kirim file audio + teks skripnya ke Claude.

  Jeda antarparagraf itulah yang dipakai `selaraskan.cjs` untuk menentukan kapan adegan berganti. Rekaman suara sendiri (HP, mic) juga bisa diproses dengan cara yang sama, asalkan ada jeda ±0,5 detik antarparagraf.
- **Teks di layar vs ucapan:** teks yang tampil harus sama dengan yang diucapkan (aturan "kata tetap utuh"). Kalau sebuah adegan menampilkan angka yang dibaca panjang (mis. "Rp2.500.000"), isi `ucapan: 'dua juta lima ratus ribu rupiah'` di adegan itu agar penyelaras menghitung katanya dengan benar.
- **Musik latar:** dipakai bila pengguna meminta musik (header `musik:`, atau revisi "tambah musik"). Untuk mengganti musik video yang sudah jadi, tambahkan `--audio-saja`: gambar tidak dirender ulang, hanya audionya (beberapa detik).
  - Pengguna mengirim file musik → simpan di `video/assets/audio/`, render dengan `--musik video/assets/audio/<f>`. Pakai hanya musik yang hak pakainya dimiliki pengguna.
  - Pengguna tidak mengirim file → `--musik otomatis`. `render.cjs` memanggil `buat-musik.py` untuk menyintesis lagu ceria orisinal (marimba, petikan senar, bass, perkusi ringan; ±100 BPM) yang panjangnya pas dengan video dan ditutup akor akhir, disimpan di `build/musik.m4a`. Tidak ada sampel/rekaman pihak lain, jadi aman dari klaim hak cipta. Hasilnya deterministik, jadi file musiknya tidak perlu di-commit. Butuh `numpy`.
  - Level diatur otomatis lewat loudness (EBU R128): musik 14 LU di bawah VO (`--musik-db -10` lebih keras, `-18` lebih pelan), atau -16 LUFS tanpa VO. File musik keras/pelan apa pun hasilnya sama. Musik diulang bila lebih pendek dari video dan memudar di 1,5 detik terakhir; limiter menahan puncak.
  - Setelah render, baris `musik ... LUFS → ... LUFS` di log menunjukkan level yang dipakai.
- **Tanpa audio:** ini default kalau pengguna tidak mengirim suara. Di laporan, tawarkan `musik: ya`, atau sarankan pengguna menambah musik dari pustaka lagu aplikasi sosmednya (bebas klaim hak cipta).
- **Suara otomatis langsung dari Claude (TTS lewat API):** belum aktif. Host Gemini API (`generativelanguage.googleapis.com`) bisa dijangkau dari environment ini, tetapi belum ada API key. Kalau pengguna ingin Claude yang membuat suaranya, mereka harus menambahkan key sendiri di pengaturan environment (Network secrets, host `generativelanguage.googleapis.com`, header `x-goog-api-key`). Jangan pernah meminta pengguna menempel API key di chat. Host model suara lain (huggingface.co, ElevenLabs, OpenAI) diblokir jaringan.
- Jangan diam-diam membuat video tanpa suara kalau pengguna meminta suara: katakan apa yang kurang.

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
| `window.TIMING` | opsional, dari `timing.js` (`<script src="timing.js">` setelah `video.js`): `{ durasi: [...] }` per adegan. Bila panjangnya sama dengan jumlah adegan, durasi ini dipakai menggantikan rumus; bila beda, `CHECK()` gagal |
| `window.VO_DUR` | disuntikkan `render.cjs` saat `--vo`: panjang audio (detik); total video = `VO_DUR + 0.6` |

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
| `timing.js punya N durasi tapi video.js punya M adegan` | adegan diubah setelah `selaraskan.cjs` dijalankan | jalankan ulang `selaraskan.cjs` |
| Adegan berganti sebelum/sesudah kalimatnya diucapkan | jeda di audio tidak terdeteksi (audio berisik atau jeda terlalu pendek) | ulangi `selaraskan.cjs` dengan `--jeda -30` bila jeda tidak terbaca karena desis, atau `--jeda -40` bila jeda palsu di tengah kalimat terbaca; kalau tetap meleset, minta pengguna membuat ulang audio dengan jeda antarparagraf |
| Kata terpotong jadi dua baris ("mana-" / "mana") | kata ber-tanda-hubung dipenggal browser | template chibi-stiker sudah memakai `white-space: nowrap` per kata; terapkan juga di template baru |
| Adegan bergeser ±2 dtk dari suaranya | penyelaras memilih jeda koma di tengah kalimat karena tempo baca tiap paragraf berbeda | `selaraskan.cjs` sudah sangat mengutamakan jeda panjang; pastikan adegan pecahan paragraf diberi `lanjut: true` |
| Gerak tokoh tertinggal di posisi aneh sepanjang adegan | tween GSAP berantai `.to().to()` tanpa posisi waktu ditaruh di akhir timeline | beri setiap tween posisi waktu eksplisit |
| Judul panjang ditolak "tidak muat" | ukuran huruf ditaruh di elemen anak, padahal `fit()` mengecilkan elemen pembungkus | ukuran huruf di pembungkus, anak memakai `em` |

## Format laporan akhir

```
✅ Video selesai: video/proyek/<slug>/build/<slug>.mp4 (file terlampir)
9:16 · chibi-stiker · 36,4 detik · 9 adegan · voice-over (adegan diselaraskan ke jeda suara)

| # | Tipe | Ekspresi | Mulai | Durasi | Teks |
|---|------|----------|-------|--------|------|
| 1 | judul | antusias | 0,0 | 3,7 | Kenapa langit warnanya biru? |
| … |

Asumsi: <setiap default atau pilihan yang Claude ambil sendiri, satu baris per asumsi>
Untuk revisi, balas misalnya: "adegan 3 ekspresinya marah", "adegan 3 lebih lama", "ganti ke 16:9", "tanpa tokoh", "tambah musik".
```

## Revisi

- Untuk merevisi, ubah `video.js` proyek lalu render ulang. Jangan menulis ulang dari nol.
- Perubahan tampilan yang hanya untuk satu video dilakukan di `index.html` proyek. Perubahan yang harus berlaku untuk semua video berikutnya dilakukan di `video/styles/<style>/` (template dan `STYLE.md` bersamaan), dan hanya kalau pengguna memintanya.
