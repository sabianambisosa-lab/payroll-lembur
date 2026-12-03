#!/usr/bin/env bash
# Siapkan semua aset LOKAL yang dibutuhkan render (aman dijalankan berulang).
# Chromium headless tidak lewat proxy, jadi halaman video tidak boleh memuat
# apa pun dari internet: GSAP dan font diunduh ke disk di sini.
set -euo pipefail
cd "$(dirname "$0")"

command -v ffmpeg >/dev/null || { echo "ffmpeg tidak ada"; exit 1; }
node -e "require('playwright')" 2>/dev/null || { echo "playwright tidak ada"; exit 1; }

[ -f node_modules/gsap/dist/gsap.min.js ] || npm install --silent --no-audit --no-fund
python3 -c "import numpy" 2>/dev/null || echo "peringatan: numpy tidak ada, --musik otomatis tidak bisa dipakai (pip install numpy)"

FONTS=../assets/fonts
mkdir -p "$FONTS"

# get_font "Nama Family" "berat1 berat2 ..." -> assets/fonts/NamaFamily-<berat>.ttf
get_font() {
  local fam="$1" q="${1// /+}" w out url
  for w in $2; do
    out="$FONTS/${fam// /}-$w.ttf"
    [ -s "$out" ] && continue
    url=$(curl -fsS "https://fonts.googleapis.com/css2?family=$q:wght@$w" | grep -o 'https://[^)]*\.ttf' | head -1)
    [ -n "$url" ] || { echo "font $fam $w tidak ditemukan"; exit 1; }
    curl -fsS -o "$out" "$url"
  done
}

# Font semua style terdaftar (lihat video/styles/*/STYLE.md)
get_font "Plus Jakarta Sans" "500 800"
get_font "Nunito" "600 800"
get_font "Anton" "400"
get_font "Inter" "500 700"

echo "setup ok: $(ls "$FONTS" | wc -l) font, gsap $(node -p "require('./node_modules/gsap/package.json').version")"
