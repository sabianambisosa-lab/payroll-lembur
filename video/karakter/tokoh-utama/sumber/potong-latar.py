"""Potong latar 36 kartu ekspresi -> tokoh berdiri bebas (PNG transparan) untuk template chibi-stiker.

    pip install onnxruntime opencv-python-headless pillow numpy
    curl -L -o /tmp/isnet-anime.onnx \
        https://github.com/danielgatis/rembg/releases/download/v0.0.0/isnet-anime.onnx
    python3 -I video/karakter/tokoh-utama/sumber/potong-latar.py /tmp/isnet-anime.onnx video/karakter/tokoh-utama [nama ...]
    (tanpa nama = ke-36 ekspresi; dengan nama = hanya ekspresi itu yang diproses ulang)

Masukan: ekspresi/<nama>.png (kartu 570x570 hasil bersihkan.py).
Hasil:   potongan/<nama>.png (618x618, latar transparan, garis putih mengikuti siluet, bagian bawah
         badan memudar), potongan.js (skala per ekspresi untuk template) dan potongan.png (katalog).

Cara kerja (diuji pada ke-36 kartu):
- Model isnet-anime (segmentasi karakter anime, sha256 f15622d8...) dijalankan tiga kali: pada kartu
  apa adanya, dengan bingkai 25% berwarna latar kartu, dan dengan bingkai 25% putih (bingkai di
  atas/kiri/kanan). Bingkai membuat model sadar latar ledakan/cat air itu latar: "cinta" butuh bingkai
  warna latar, "antusias" baru bersih dengan bingkai putih. Hasil akhirnya nilai TERKECIL per piksel,
  karena tiap varian gagal di tempat berbeda (mis. "syok": garis hujan lolos hanya pada versi berbingkai).
- Serpihan efek yang terpisah dari tokoh (kilau, hati kecil, tanda marah) dibuang: hanya potongan
  >= 3% luas potongan terbesar yang dipertahankan. Lubang kecil di dalam tokoh ditutup.
- Garis putih GARIS px mengikuti siluet (gaya stiker potong) menutupi sisa warna latar di tepi.
- Badan tokoh memang terpotong di bawah kartu, jadi FADE bagian bawah dipudarkan; template menaruh
  tokoh menempel di tepi bawah layar sehingga tidak ada garis potong lurus yang terlihat.
- Tiap stiker asli dibingkai berbeda (kepala "menjelaskan" jauh lebih kecil dari "antusias"), jadi
  potongan.js menyimpan skala per ekspresi: tinggi puncak kepala -> dasar badan disamakan ke median
  semua ekspresi (dibatasi 0.85-1.35). Template menskalakan gambar dari titik tengah bawah.
"""
import json
import sys
from pathlib import Path

import cv2
import numpy as np
import onnxruntime as ort
from PIL import Image, ImageDraw, ImageFont

PAD = 24        # ruang untuk garis putih & bayangan di atas/kiri/kanan
GARIS = 7       # tebal garis putih (px, pada kartu 570)
FADE = 0.20     # bagian bawah gambar (proporsi tinggi) yang dipudarkan
MIN_PULAU = 0.03
# sisa properti latar yang menempel ke tokoh dan lolos dari model: poligon (x, y) di kartu 570 px
# menjelaskan: rangka kayu papan tulis = kolom x 361-378 (garis pipi di x 358, rambut sampai x 364),
# dari bawah rambut (y 318) sampai tertutup tangan (y 488); diukur dari nilai piksel kartu.
HAPUS = {'menjelaskan': [[(365, 318), (380, 318), (380, 488), (360, 488), (360, 338), (365, 336)]]}

sess = None


def model_mask(rgb):
    """Probabilitas tokoh (0..1) seukuran rgb, praproses sama dengan rembg isnet-anime."""
    im = rgb.resize((1024, 1024), Image.LANCZOS)
    a = np.asarray(im).astype(np.float32)
    a = a / a.max()
    x = ((a - np.array([0.485, 0.456, 0.406])).transpose(2, 0, 1)[None]).astype(np.float32)
    p = sess.run(None, {'img': x})[0][0, 0]
    p = (p - p.min()) / (p.max() - p.min())
    return np.asarray(Image.fromarray((p * 255).astype(np.uint8)).resize(rgb.size, Image.LANCZOS)).astype(np.float32) / 255


def alpha_tokoh(rgb, bg, nama=''):
    W = rgb.size[0]
    P = W // 4

    def berbingkai(warna):
        big = Image.new('RGB', (W + 2 * P, W + P), warna)
        big.paste(rgb, (P, P))
        return model_mask(big)[P:P + W, P:P + W]

    a = np.minimum.reduce([model_mask(rgb), berbingkai(bg), berbingkai((255, 255, 255))])
    a = np.clip((a - 0.3) / 0.4, 0, 1)            # tepi lebih tegas; sisa transisi ditutup garis putih
    for poli in HAPUS.get(nama, []):
        hapus = np.zeros(a.shape, np.uint8)
        cv2.fillPoly(hapus, [np.array(poli, np.int32)], 1)
        a[hapus > 0] = 0
    biner = (a > 0.5).astype(np.uint8)
    # buang serpihan
    n, lab, st, _ = cv2.connectedComponentsWithStats(biner, connectivity=8)
    if n > 1:
        luas = st[1:, cv2.CC_STAT_AREA]
        simpan = np.isin(lab, [i + 1 for i, s in enumerate(luas) if s >= MIN_PULAU * luas.max()])
        a = a * cv2.dilate(simpan.astype(np.uint8), np.ones((5, 5), np.uint8))
        biner = (a > 0.5).astype(np.uint8)
    # tutup lubang kecil (tidak menyentuh tepi, < 0.3% luas kartu)
    n, lab, st, _ = cv2.connectedComponentsWithStats(1 - biner, connectivity=4)
    for i in range(1, n):
        x, y, w, h, s = st[i]
        if s < 0.003 * W * W and x > 0 and y > 0 and x + w < W and y + h < W:
            a[lab == i] = 1
    return a


def potong(kartu_png):
    rgba = Image.open(kartu_png).convert('RGBA')
    arr = np.asarray(rgba)
    bg = tuple(int(v) for v in np.median(arr[arr[..., 3] > 250][:, :3], axis=0))
    rgb = Image.new('RGB', rgba.size, bg)
    rgb.paste(rgba, (0, 0), rgba)
    W = rgb.size[0]
    a = alpha_tokoh(rgb, bg, Path(kartu_png).stem)

    S = W + 2 * PAD
    A = np.zeros((S, S), np.float32)
    A[PAD:PAD + W, PAD:PAD + W] = a
    C = np.zeros((S, S, 3), np.float32)
    C[PAD:PAD + W, PAD:PAD + W] = np.asarray(rgb)
    # garis putih: siluet dilebarkan, tepinya dihaluskan
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * GARIS + 1, 2 * GARIS + 1))
    garis = cv2.GaussianBlur(cv2.dilate((A > 0.5).astype(np.float32), k), (0, 0), 1.0)
    # bayangan lembut di bawah garis
    bay = cv2.GaussianBlur(np.roll(garis, 6, axis=0), (0, 0), 7) * 0.22
    out_a = garis + (1 - garis) * bay
    out_c = (C * A[..., None] + 255 * (garis - A).clip(0)[..., None] + 0 * bay[..., None])
    out_c = out_c / np.maximum(out_a, 1e-4)[..., None] * (np.maximum(A, garis) > 0)[..., None]
    out_a = np.maximum(out_a, A)
    # pudarkan bagian bawah
    y0, y1 = int(S - PAD - W * FADE), S - PAD
    t = np.clip((np.arange(S) - y0) / (y1 - y0), 0, 1)
    out_a *= (1 - t * t * (3 - 2 * t))[:, None]
    return Image.fromarray(np.dstack([out_c.clip(0, 255), out_a.clip(0, 1) * 255]).astype(np.uint8), 'RGBA')


def tulis_skala(kar):
    out = kar / 'potongan'
    tinggi = {}
    for f in sorted(out.glob('*.png')):
        a = np.asarray(Image.open(f))[..., 3]
        S = a.shape[0]
        atas = int(np.argmax((a > 128).any(axis=1)))
        tinggi[f.stem] = (S - PAD) - atas
    ref = float(np.median(list(tinggi.values())))
    skala = {n: round(float(np.clip(ref / h, 0.85, 1.35)), 3) for n, h in tinggi.items()}
    (kar / 'potongan.js').write_text('// Dibuat oleh sumber/potong-latar.py. Skala per ekspresi agar ukuran kepala sama. Jangan edit manual.\n'
                                     f'window.POTONGAN = {json.dumps(skala)};\n')
    return skala


def main(model, karakter, *hanya):
    global sess
    sess = ort.InferenceSession(model)
    kar = Path(karakter)
    out = kar / 'potongan'
    out.mkdir(exist_ok=True)
    semua = sorted((kar / 'ekspresi').glob('*.png'))
    hasil = []
    for f in semua:
        if hanya and f.stem not in hanya:          # proses ulang sebagian saja; sisanya dibaca dari disk
            hasil.append((f.stem, Image.open(out / f.name)))
            continue
        im = potong(f)
        im.save(out / f.name, optimize=True)
        hasil.append((f.stem, im))
        print(f.stem, end=' ', flush=True)
    # katalog di atas latar pastel supaya garis putih terlihat
    font_path = kar.parents[1] / 'assets/fonts/PlusJakartaSans-800.ttf'
    font = ImageFont.truetype(str(font_path), 22) if font_path.exists() else ImageFont.load_default()
    Wc, Hc = 220, 252
    kat = Image.new('RGB', (Wc * 6, Hc * 6), '#F3E6FA')
    d = ImageDraw.Draw(kat)
    for i, (nama, im) in enumerate(hasil):
        x, y = (i % 6) * Wc, (i // 6) * Hc
        t = im.resize((210, 210), Image.LANCZOS)
        kat.paste(t, (x + 5, y + 4), t)
        d.text((x + Wc / 2, y + 232), nama, fill='#0F172A', font=font, anchor='mm')
    kat.save(kar / 'potongan.png')
    tulis_skala(kar)
    print(f'\nok: {len(hasil)} potongan -> {out}/')


if __name__ == '__main__':
    main(*sys.argv[1:])   # model karakter [nama-ekspresi ...]
