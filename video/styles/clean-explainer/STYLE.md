# Clean Explainer

**Status:** spesifikasi saja, `template.html` belum ada. Template dibuat saat style ini
pertama kali dipakai (lihat SKILL.md bagian "Style tanpa template"), lalu disimpan di folder ini.

Latar terang dengan kartu putih, ikon dan bentuk sederhana, serta gerakan memantul (spring) yang
ramah. Cocok untuk tutorial aplikasi, cara pakai fitur, onboarding karyawan, dan video
penjelasan yang lebih panjang (1–3 menit). Rasanya seperti produk SaaS yang rapi dan tenang.

## Token

| Token | Nilai | Dipakai untuk |
|---|---|---|
| `--bg` | `#F6F7FB` | latar |
| `--card` | `#FFFFFF` + bayangan `0 24px 60px rgba(15,23,42,.10)` | kartu konten |
| `--text` | `#0F172A` | teks utama |
| `--muted` | `#64748B` | teks pendukung |
| `--accent` | `#4F46E5` (indigo) | sorotan, ikon, tombol |
| `--accent2` | `#F59E0B` (amber) | angka, penanda penting |
| `--ok` | `#10B981` | centang / benar |
| Font | Nunito 800 / 600 | judul / isi (huruf membulat, ramah) |
| Sudut | radius 36px (kartu), 999px (chip/tombol) | |

Ukuran huruf: 9:16 → hero 112 / head 84 / body 54; 16:9 → hero 128 / head 92 / body 52.
Zona aman sama dengan neo-kinetic.

## Gerak

- **Masuk kartu:** naik 80px + scale 0.92→1, `back.out(1.4)`, 0.7 dtk.
- **Teks:** per baris (bukan per kata), fade + naik 24px, jeda 0.12 dtk, `power3.out`.
- **Ikon:** muncul dengan `elastic.out(1, 0.6)`, 0.9 dtk. Ikon berupa SVG inline sederhana (garis 6px, ujung membulat).
- **Transisi antaradegan:** kartu lama bergeser ke kiri dan kartu baru masuk dari kanan (push), 0.5 dtk `power3.inOut`.
- **Latar:** dua lingkaran pastel besar (indigo 8%, amber 8%) melayang pelan.

## Tipe adegan

Kontrak dan rumus durasi sama dengan neo-kinetic, ditambah satu tipe:

| `tipe` | Tambahan |
|---|---|
| `judul`, `teks`, `angka`, `daftar`, `cta` | sama dengan neo-kinetic, tetapi tampil di dalam kartu |
| `langkah` | `nomor`, `teks`, `ikon`? → kartu "Langkah 1/2/3" dengan bulatan nomor. Durasi max(3.0, 1.6 + 0.40×kata) |

Item `daftar` memakai ikon centang hijau, bukan titik.
