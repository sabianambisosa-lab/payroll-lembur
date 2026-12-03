# Tokoh Utama

Tokoh utama semua video. Setiap video dibawakan oleh tokoh ini, dan ekspresinya berganti
mengikuti nada skrip. Gambar tokoh juga menjadi **referensi gaya animasi** (lihat
`video/styles/chibi-stiker/STYLE.md`).

- **Nama tokoh:** belum ditentukan (folder: `tokoh-utama`)
- **Penampilan:** chibi gaya anime (kepala besar, ±2 kepala tinggi), rambut hitam tebal disisir ke samping, mata cokelat, kemeja kerja abu-abu kebiruan berkerah dan berkancing.
- **Sumber:** `sumber/sheet-asli.png` (lembar stiker 6×6 dari pengguna, 1254×1254 px)
- **Aset yang dipakai video:** `potongan/<nama>.png`, 36 tokoh tanpa latar (618×618 px, garis putih tipis mengikuti siluet, bagian bawah badan memudar) + `potongan.js` (skala per ekspresi agar ukuran kepala sama). Katalog: `potongan.png`
- **Kartu sumber:** `ekspresi/<nama>.png`, 36 kartu 570×570 px berlatar pastel, tanpa label tulisan. Katalog: `katalog.png`
- **Data:** `ekspresi.json` (nama, label asli, kelompok, kapan dipakai, warna latar kartu) dan salinannya `ekspresi.js` untuk template

## Daftar ekspresi

| Nama file | Label asli | Kapan dipakai |
|---|---|---|
| `senang` | Senang / Bahagia | kabar baik, berhasil, pembuka ceria |
| `tertawa` | Tertawa / Ngakak | lucu, lelucon, hal konyol |
| `antusias` | Antusias / Bersemangat | ajakan, "ayo!", tips penting, semangat |
| `lega` | Lega / Bersyukur | masalah selesai, terima kasih, untung |
| `bangga` | Bangga / Puas | pencapaian, hasil bagus, "keren kan?" |
| `ramah` | Ramah / Menyapa | salam pembuka/penutup, "halo", "sampai jumpa" |
| `cinta` | Cinta / Sayang | suka sekali, favorit, keluarga |
| `menggoda` | Menggoda / Genit | iseng, rayuan, pertanyaan menggoda |
| `tersipu` | Tersipu / Malu-malu | dipuji, malu, salah tingkah |
| `gemas` | Gemas / Memeluk | imut, menggemaskan, hewan |
| `marah` | Marah / Murka | tidak adil, pelanggaran, kesal berat |
| `kesal` | Kesal / Jengkel | hal menyebalkan, keluhan ringan |
| `mengamuk` | Mengamuk / Frustrasi | sudah tidak tahan, puncak masalah |
| `sinis` | Sinis / Meremehkan | mitos, klaim meragukan, "masa sih" |
| `sedih` | Sedih / Kecewa | gagal, kabar buruk, kecewa |
| `menangis` | Menangis Deras | sangat sedih, rugi besar (dramatis) |
| `terharu` | Terharu | menyentuh hati, kisah inspiratif |
| `pasrah` | Pasrah / Putus Asa | menyerah, tidak ada jalan, capek mental |
| `terkejut` | Terkejut / Kaget | fakta mengejutkan, "ternyata..." |
| `syok` | Syok / Melongo | angka/fakta sangat mengejutkan |
| `takut` | Takut / Panik | bahaya, risiko, ancaman |
| `cemas` | Cemas / Keringat Dingin | khawatir, tenggat, deg-degan |
| `jijik` | Jijik / Mual | menjijikkan, bau, kotor |
| `cuek` | Tidak Tahu / Cuek | "entahlah", tidak peduli, angkat bahu |
| `menjelaskan` | Menjelaskan / Mengajar | menerangkan, langkah-langkah, fakta, data |
| `berpikir` | Berpikir / Ragu | pertanyaan, "bagaimana kalau...", menimbang |
| `bingung` | Bingung / Gagal Paham | membingungkan, rumit, salah paham |
| `setuju` | Setuju / Oke | benar, setuju, rekomendasi, "oke" |
| `menolak` | Menolak / Tidak Setuju | salah, jangan, larangan, mitos dibantah |
| `memohon` | Memohon / Minta Maaf | maaf, tolong, permohonan |
| `tepuk-jidat` | Tepuk Jidat (Facepalm) | kesalahan bodoh, lupa, "aduh" |
| `bercanda` | Bercanda / Meledek | meledek, bercanda, "kena deh" |
| `rahasia` | Rahasia / Diam | rahasia, tips tersembunyi, "sst" |
| `bosan` | Bosan / Datar | membosankan, rutinitas, menunggu |
| `lelah` | Lelah / Mengantuk | capek, lembur, kurang tidur |
| `pusing` | Sakit / Pusing | sakit kepala, beban pikiran, rumit sekali |

## Memilih ekspresi per adegan

1. Kalau skrip memberi petunjuk `[ekspresi: nama]`, pakai itu.
2. Kalau tidak ada petunjuk, baca nada kalimatnya lalu pilih dari kolom "Kapan dipakai". Pola umum:
   - **Pembuka:** `ramah`, `antusias`, atau `senang`
   - **Isi penjelasan:** `menjelaskan` dan `berpikir`, diselingi reaksi
   - **Fakta mengejutkan:** `terkejut` atau `syok`
   - **Kesalahan umum:** `tepuk-jidat` atau `menolak`
   - **Penutup/ajakan:** `antusias`, `setuju`, atau `ramah`
3. Jangan memakai ekspresi yang sama lebih dari 2 adegan berturut-turut, kecuali skrip sengaja menekankannya. Variasi ekspresi adalah sumber "gerak" utama video ini.
4. Ekspresi yang terlalu dramatis (`menangis`, `mengamuk`, `jijik`) hanya dipakai kalau kalimatnya memang sekuat itu.

## Aturan konsistensi

- Gambar tokoh **tidak diubah**: tidak diberi warna baru, tidak dicerminkan (belahan rambut jadi terbalik), dan tidak digambar ulang dengan AI tanpa persetujuan pengguna.
- Tokoh tampil **berdiri bebas tanpa kotak/kartu** (permintaan pengguna): potongan tanpa latar yang menempel di tepi bawah layar. Jangan kembali memakai kartu persegi.
- **Membuat ulang potongan** (setelah `ekspresi/` berubah): unduh model `isnet-anime.onnx` lalu jalankan `sumber/potong-latar.py` (cara lengkap ada di docstring-nya). Periksa `potongan.png`; sisa latar yang menempel ke tokoh dihapus lewat daftar `HAPUS` di skrip itu, lalu proses ulang ekspresi itu saja dengan menambahkan namanya di akhir perintah.
- **Menambah ekspresi:** buat gambar baru dengan gaya yang sama, letakkan dalam lembar 6×6, lalu jalankan `python3 -I video/karakter/tokoh-utama/sumber/bersihkan.py <lembar.png> video/karakter/tokoh-utama` dan setelah itu `potong-latar.py`. Daftar `EKSPRESI` dan pengaturan per kartu (`RECT`, `KOLOM`) di `bersihkan.py` khusus untuk `sheet-asli.png`, jadi sesuaikan dulu untuk lembar baru.
- **Versi lebih tajam di masa depan:** tiap stiker asli hanya ±209 px, jadi tokoh di video sedikit lembut. Kalau pengguna menyediakan gambar ekspresi beresolusi lebih besar (apalagi yang sudah transparan), simpan sebagai `potongan/<nama>.png` dengan nama yang sama; template tidak perlu diubah.
