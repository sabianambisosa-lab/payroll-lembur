# Pustaka Style Video

Style tersimpan untuk dipakai ulang. Setiap style ada di foldernya sendiri:

- `STYLE.md`: token (warna, font, ukuran), aturan gerak, dan tipe adegan.
- `template.html`: implementasi yang sudah teruji. Kalau file ini ada, isinya dipakai apa adanya agar setiap video konsisten.

| Style | Status | Cocok untuk | Format terbaik |
|---|---|---|---|
| **chibi-stiker** ⭐ default | spesifikasi | semua video yang dibawakan tokoh utama (`video/karakter/tokoh-utama/`) | 9:16 |
| neo-kinetic | siap pakai | tipografi kinetik tanpa tokoh: tips singkat, promo fitur | 9:16, 16:9 |
| clean-explainer | spesifikasi | tutorial aplikasi, onboarding, penjelasan panjang | 16:9 |
| editorial-bold | spesifikasi | pengumuman, promo, fakta mengejutkan, hook | 9:16 |

## Kenapa style-style ini

**chibi-stiker** adalah gaya utama yang dipilih pengguna. Gayanya diturunkan dari lembar stiker
tokoh utama, sehingga tokoh dan dunia videonya terlihat satu kesatuan.

Tiga style lainnya adalah gaya motion graphics berbasis teks, yang dipakai bila video tidak memakai tokoh:

1. **Tipografi kinetik (neo-kinetic).** Video sosmed sebagian besar ditonton tanpa suara, jadi teks besar yang bergerak adalah "suaranya". Latar gelap dengan satu aksen menyala terlihat modern dan menonjol di feed.
2. **Explainer datar/kartu (clean-explainer).** Gaya standar video produk SaaS. Tenang, mudah diikuti untuk materi bertahap.
3. **Editorial/Swiss (editorial-bold).** Kontras ekstrem dan potongan cepat, cocok untuk menahan jempol pada 3 detik pertama.

## Menambah atau mengubah style

- **Style baru:** buat `video/styles/<nama-baru>/STYLE.md` dengan bagian yang sama seperti style lain (Token, Gerak, Tipe adegan), buat `template.html` yang memenuhi kontrak di SKILL.md, uji dengan storyboard, lalu tambahkan barisnya ke tabel di atas.
- **Mengganti default:** pindahkan tanda ⭐ di tabel. Claude membaca default dari tabel ini.
- **Mengubah style yang sudah dipakai:** ubah `template.html` dan `STYLE.md` bersamaan. Video lama tidak ikut berubah karena setiap proyek menyimpan salinan template sendiri.
- **Warna brand saja:** cukup ganti token warna `--accent`/`--accent2` di template dan catat di STYLE.md. Tidak perlu membuat style baru.
