# Editorial Bold

**Status:** spesifikasi saja, `template.html` belum ada. Template dibuat saat style ini
pertama kali dipakai (lihat SKILL.md bagian "Style tanpa template"), lalu disimpan di folder ini.

Gaya majalah atau poster Swiss: kontras tinggi hitam/krem/merah, huruf kondensed raksasa,
grid tegas, dan potongan cepat. Cocok untuk pengumuman, promo, fakta mengejutkan, hook 3 detik
pertama, dan konten yang ingin terasa berani.

## Token

| Token | Nilai | Dipakai untuk |
|---|---|---|
| `--bg` | `#F2EDE4` (krem kertas) | latar adegan terang |
| `--ink` | `#111111` | teks & latar adegan gelap (selang-seling) |
| `--accent` | `#E63946` (merah) | sorotan, blok warna, garis |
| Font judul | Anton 400, huruf kapital, `line-height .9` | hero/head |
| Font isi | Inter 500 / 700 | body, label |
| Garis | 8px solid `--ink` | pembatas grid |

Ukuran huruf: 9:16 → hero 190 / head 130 / body 52; 16:9 → hero 220 / head 150 / body 50.
Adegan berselang-seling antara latar krem dan latar hitam.

## Gerak

- **Masuk:** blok warna menyapu layar (`clip-path inset` 100%→0, 0.45 dtk `expo.inOut`), lalu teks muncul di belakangnya.
- **Teks hero:** per baris, geser dari bawah dengan masker, 0.5 dtk `expo.out`, jeda 0.08 dtk.
- **Sorotan:** kata `*...*` mendapat blok merah di belakangnya yang memanjang dari kiri (`scaleX` 0→1).
- **Transisi:** potongan keras (tanpa fade). Sesekali wipe merah penuh layar 0.4 dtk di antara bagian besar.
- **Ritme:** lebih cepat dari style lain. Faktor durasi 0.9× rumus neo-kinetic, minimal 1.8 dtk per adegan.

## Tipe adegan

Kontrak sama dengan neo-kinetic (`judul`, `teks`, `angka`, `daftar`, `cta`), ditambah:

| `tipe` | Tambahan |
|---|---|
| `kutipan` | `teks`, `sumber`? → tanda kutip raksasa merah + teks besar. Durasi 1.4 + 0.40×kata |
