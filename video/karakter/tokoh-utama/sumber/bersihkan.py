"""Potong lembar stiker 6x6 tokoh utama menjadi 36 kartu ekspresi tanpa label tulisan.

    python3 -I video/karakter/tokoh-utama/sumber/bersihkan.py \
        video/karakter/tokoh-utama/sumber/sheet-asli.png video/karakter/tokoh-utama

Hasil: ekspresi/<nama>.png (570x570, sudut membulat transparan), ekspresi.json, ekspresi.js
(salinan ringkas untuk template), katalog.png.
Butuh: numpy, pillow, opencv-python-headless.

Cara kerja penghapus label (sudah diuji pada sheet-asli.png):
- Huruf label = potongan gelap/biru seukuran huruf yang mulai di 22% atas kartu. Warna huruf hitam
  sama dengan rambut, jadi pemisahnya bentuk & posisi, bukan warna.
- Garis tepi putih label dan garis luar gelap yang menempel rambut ikut dihapus; rambut dilindungi.
- Area bekas label diisi warna latar dari kiri-kanan baris yang sama (bukan inpaint biasa: inpaint
  menarik warna rambut ke atas jadi noda). Kartu berlatar garis hujan diisi median latar per baris.
- Kartu dipersegikan rata bawah: baris tinggi dipotong atasnya, baris pendek latarnya diperpanjang.
"""
import json, sys
from pathlib import Path
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

# (nama file, label asli, kelompok, kapan dipakai) urut baris demi baris seperti di lembar asli
EKSPRESI = [
    ('senang', 'Senang / Bahagia', 'positif', 'kabar baik, berhasil, pembuka ceria'),
    ('tertawa', 'Tertawa / Ngakak', 'positif', 'lucu, lelucon, hal konyol'),
    ('antusias', 'Antusias / Bersemangat', 'positif', 'ajakan, "ayo!", tips penting, semangat'),
    ('lega', 'Lega / Bersyukur', 'positif', 'masalah selesai, terima kasih, untung'),
    ('bangga', 'Bangga / Puas', 'positif', 'pencapaian, hasil bagus, "keren kan?"'),
    ('ramah', 'Ramah / Menyapa', 'positif', 'salam pembuka/penutup, "halo", "sampai jumpa"'),
    ('cinta', 'Cinta / Sayang', 'positif', 'suka sekali, favorit, keluarga'),
    ('menggoda', 'Menggoda / Genit', 'positif', 'iseng, rayuan, pertanyaan menggoda'),
    ('tersipu', 'Tersipu / Malu-malu', 'positif', 'dipuji, malu, salah tingkah'),
    ('gemas', 'Gemas / Memeluk', 'positif', 'imut, menggemaskan, hewan'),
    ('marah', 'Marah / Murka', 'negatif', 'tidak adil, pelanggaran, kesal berat'),
    ('kesal', 'Kesal / Jengkel', 'negatif', 'hal menyebalkan, keluhan ringan'),
    ('mengamuk', 'Mengamuk / Frustrasi', 'negatif', 'sudah tidak tahan, puncak masalah'),
    ('sinis', 'Sinis / Meremehkan', 'negatif', 'mitos, klaim meragukan, "masa sih"'),
    ('sedih', 'Sedih / Kecewa', 'negatif', 'gagal, kabar buruk, kecewa'),
    ('menangis', 'Menangis Deras', 'negatif', 'sangat sedih, rugi besar (dramatis)'),
    ('terharu', 'Terharu', 'positif', 'menyentuh hati, kisah inspiratif'),
    ('pasrah', 'Pasrah / Putus Asa', 'negatif', 'menyerah, tidak ada jalan, capek mental'),
    ('terkejut', 'Terkejut / Kaget', 'kejutan', 'fakta mengejutkan, "ternyata..."'),
    ('syok', 'Syok / Melongo', 'kejutan', 'angka/fakta sangat mengejutkan'),
    ('takut', 'Takut / Panik', 'negatif', 'bahaya, risiko, ancaman'),
    ('cemas', 'Cemas / Keringat Dingin', 'negatif', 'khawatir, tenggat, deg-degan'),
    ('jijik', 'Jijik / Mual', 'negatif', 'menjijikkan, bau, kotor'),
    ('cuek', 'Tidak Tahu / Cuek', 'netral', '"entahlah", tidak peduli, angkat bahu'),
    ('menjelaskan', 'Menjelaskan / Mengajar', 'penjelasan', 'menerangkan, langkah-langkah, fakta, data'),
    ('berpikir', 'Berpikir / Ragu', 'penjelasan', 'pertanyaan, "bagaimana kalau...", menimbang'),
    ('bingung', 'Bingung / Gagal Paham', 'penjelasan', 'membingungkan, rumit, salah paham'),
    ('setuju', 'Setuju / Oke', 'positif', 'benar, setuju, rekomendasi, "oke"'),
    ('menolak', 'Menolak / Tidak Setuju', 'negatif', 'salah, jangan, larangan, mitos dibantah'),
    ('memohon', 'Memohon / Minta Maaf', 'netral', 'maaf, tolong, permohonan'),
    ('tepuk-jidat', 'Tepuk Jidat (Facepalm)', 'negatif', 'kesalahan bodoh, lupa, "aduh"'),
    ('bercanda', 'Bercanda / Meledek', 'positif', 'meledek, bercanda, "kena deh"'),
    ('rahasia', 'Rahasia / Diam', 'netral', 'rahasia, tips tersembunyi, "sst"'),
    ('bosan', 'Bosan / Datar', 'netral', 'membosankan, rutinitas, menunggu'),
    ('lelah', 'Lelah / Mengantuk', 'negatif', 'capek, lembur, kurang tidur'),
    ('pusing', 'Sakit / Pusing', 'negatif', 'sakit kepala, beban pikiran, rumit sekali'),
]
RECT = {'10', '25'}                          # label bercahaya lebar: hapus sekotak penuh (Cinta, Pasrah)
KOLOM = {'22', '25', '31', '33', '45'}       # latar bergaris hujan: isi median latar per baris
TOP, BAND, DIL, S = 0.22, 0.36, 8, 196       # zona label, pelebaran masker, sisi kartu (px asli)
INSET, SKALA, RADIUS = 3, 3, 14              # buang tepi putih kartu, perbesaran, radius sudut (px asli)
ell = lambda r: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))


def grid(img):
    """Batas kotak dari celah putih antarkartu -> [(x0,x1)], [(y0,y1)]."""
    white = img.min(axis=2) > 238
    def isi(frac):
        g, out, i = frac > 0.80, [], 0
        while i < len(g):
            if g[i]:
                j = i
                while j < len(g) and g[j]: j += 1
                out.append((i, j - 1)); i = j
            else: i += 1
        return [(a[1] + 1, b[0] - 1) for a, b in zip(out, out[1:])]
    return isi(white.mean(axis=0)), isi(white.mean(axis=1))


def bersihkan(img, kode):
    h, w = img.shape[:2]
    B, R = img[:, :, 0].astype(int), img[:, :, 2].astype(int)
    dark = img.max(axis=2) < 110
    fill = (dark | ((R < 120) & (B - R > 60))).astype(np.uint8)          # huruf hitam atau biru
    n, lab, st, _ = cv2.connectedComponentsWithStats(fill, connectivity=8)
    glyph = np.zeros((h, w), np.uint8)
    for i in range(1, n):
        x, y, bw, bh, area = st[i]
        if y < TOP * h and y + bh <= BAND * h and bh < 0.16 * h: glyph[lab == i] = 255
    mask = cv2.dilate(glyph, ell(DIL)) > 0
    mask[int(BAND * h) + DIL:, :] = False
    lum, y0 = img.mean(axis=2), int(BAND * h)
    ref = np.median(lum[:y0][(~dark[:y0]) & (lum[:y0] < 250)])          # kecerahan latar di zona label
    zone = np.zeros_like(mask); zone[:y0 + DIL, :] = True
    bright = (lum > ref + 12) & zone                                     # garis tepi/cahaya putih label
    near = cv2.dilate(glyph, ell(DIL + 4)) > 0
    below_white = cv2.dilate(bright.astype(np.uint8), np.ones((7, 3), np.uint8)) > 0
    stroke = dark & (glyph == 0) & near & below_white                    # garis luar gelap yang menempel rambut
    keep = (cv2.dilate((dark & (glyph == 0) & ~stroke).astype(np.uint8), ell(2)) > 0) & ~bright & ~stroke
    mask |= cv2.dilate(stroke.astype(np.uint8), ell(1)) > 0
    ys_, xs_ = np.where(glyph > 0)
    if len(ys_) and kode in RECT:
        rect = np.zeros_like(mask)
        rect[max(0, ys_.min() - 12):min(y0 + DIL, ys_.max() + 12), max(0, xs_.min() - 12):xs_.max() + 13] = True
        n2, lab2, st2, _ = cv2.connectedComponentsWithStats((dark & (glyph == 0)).astype(np.uint8), connectivity=8)
        big = np.isin(lab2, [i for i in range(1, n2) if st2[i][4] >= 150])   # lindungi rambut/garis tubuh saja
        mask |= rect & ~((cv2.dilate(big.astype(np.uint8), ell(2)) > 0) & ~bright)
    mask = (mask | (bright & zone & (cv2.dilate(mask.astype(np.uint8), ell(4)) > 0))) & ~keep
    known = ~mask & ~keep & ~bright
    known[y0 + DIL + 30:, :] = False                                     # sumber warna: latar saja, bukan tubuh
    out = img.astype(float)
    rows = np.where(mask.any(axis=1))[0]
    if kode in KOLOM:
        for y in rows:
            k = known[max(0, y - 4):y + 5]
            if k.sum() >= 10: out[y, mask[y]] = np.median(img[max(0, y - 4):y + 5][k].astype(float), axis=0)
    else:
        for y in rows:
            k = np.where(known[y])[0]
            if len(k) < 2: continue
            xs = np.where(mask[y])[0]
            for ch in range(3): out[y, xs, ch] = np.interp(xs, k, out[y, k, ch])
    soft = cv2.GaussianBlur(out, (0, 0), 2.5)
    m3 = cv2.GaussianBlur(mask.astype(float), (0, 0), 1.0)[..., None]
    out = np.clip(soft * m3 + out * (1 - m3), 0, 255).astype(np.uint8)
    if kode in RECT:
        zt = y0 + DIL
        out[:zt] = np.where(cv2.dilate(mask[:zt].astype(np.uint8), ell(6))[..., None] > 0, cv2.medianBlur(out[:zt], 5), out[:zt])
    # persegi S x S, tokoh rata bawah
    out = out[:, (w - S) // 2:(w - S) // 2 + S] if w >= S else cv2.copyMakeBorder(out, 0, 0, 0, S - w, cv2.BORDER_REPLICATE)
    if h >= S:
        return out[h - S:]
    body = out[22:]; add = S - body.shape[0]                             # buang tepi atas + sudut membulat kartu asli
    row = np.median(body[2:14], axis=0)
    row = np.array([np.median(row[max(0, x - 15):x + 16], axis=0) for x in range(row.shape[0])])   # buang garis efek tipis
    ext = np.concatenate([np.repeat(row[None], add, axis=0), body.astype(float)])
    a = np.clip((np.arange(S) - add) / 16.0, 0, 1)[:, None, None]
    return (row[None] * (1 - a) + ext * a).astype(np.uint8)


def kartu(bgr):
    """Buang tepi putih, perbesar 3x (Lanczos + sedikit tajam), sudut membulat transparan."""
    k = bgr[INSET:S - INSET, INSET:S - INSET]
    big = cv2.resize(k, None, fx=SKALA, fy=SKALA, interpolation=cv2.INTER_LANCZOS4)
    big = cv2.addWeighted(big, 1.4, cv2.GaussianBlur(big, (0, 0), 1.2), -0.4, 0)
    n = big.shape[0]; rr = RADIUS * SKALA
    alpha = Image.new('L', (n * 4, n * 4), 0)
    ImageDraw.Draw(alpha).rounded_rectangle((0, 0, n * 4 - 1, n * 4 - 1), radius=rr * 4, fill=255)
    rgba = Image.fromarray(cv2.cvtColor(big, cv2.COLOR_BGR2RGB)).convert('RGBA')
    rgba.putalpha(alpha.resize((n, n), Image.LANCZOS))
    return rgba


def warna_latar(bgr):
    """Warna latar dominan kartu (untuk latar adegan video): median pita atas, tanpa piksel gelap."""
    top = bgr[4:40, 10:-10].reshape(-1, 3)
    top = top[top.max(axis=1) > 120]
    b, g, r = np.median(top, axis=0).astype(int)
    return f'#{r:02X}{g:02X}{b:02X}'


def main(sheet, outdir):
    img = cv2.imread(str(sheet))
    cols, rows = grid(img)
    assert len(cols) == 6 and len(rows) == 6, f'grid tidak 6x6: {len(cols)} kolom, {len(rows)} baris'
    out = Path(outdir); (out / 'ekspresi').mkdir(parents=True, exist_ok=True)
    data, kartu_all = [], []
    for r, (y0, y1) in enumerate(rows):
        for c, (x0, x1) in enumerate(cols):
            nama, label, kelompok, kapan = EKSPRESI[r * 6 + c]
            bersih = bersihkan(img[y0:y1 + 1, x0:x1 + 1], f'{r}{c}')
            k = kartu(bersih); k.save(out / 'ekspresi' / f'{nama}.png')
            data.append({'nama': nama, 'label': label, 'kelompok': kelompok, 'kapan': kapan,
                         'file': f'ekspresi/{nama}.png', 'warna_latar': warna_latar(bersih)})
            kartu_all.append((nama, k))
    json.dump(data, open(out / 'ekspresi.json', 'w'), ensure_ascii=False, indent=1)
    # salinan ringkas untuk template (halaman file:// tidak bisa fetch JSON)
    ringkas = {e['nama']: {'kelompok': e['kelompok'], 'warna': e['warna_latar']} for e in data}
    (out / 'ekspresi.js').write_text('// Dibuat dari ekspresi.json (file:// tidak bisa fetch JSON). Jangan edit manual.\n'
                                     f'window.EKSPRESI = {json.dumps(ringkas, ensure_ascii=False)};\n')
    # katalog bergambar dengan nama file di bawah tiap kartu
    font_path = Path(__file__).resolve().parents[3] / 'assets/fonts/PlusJakartaSans-800.ttf'
    font = ImageFont.truetype(str(font_path), 22) if font_path.exists() else ImageFont.load_default()
    W, H = 220, 252
    kat = Image.new('RGB', (W * 6, H * 6), 'white'); d = ImageDraw.Draw(kat)
    for i, (nama, k) in enumerate(kartu_all):
        x, y = (i % 6) * W, (i // 6) * H
        t = k.resize((204, 204), Image.LANCZOS); kat.paste(t, (x + 8, y + 8), t)
        d.text((x + W / 2, y + 230), nama, fill='#0F172A', font=font, anchor='mm')
    kat.save(out / 'katalog.png')
    print(f'ok: {len(data)} ekspresi -> {out}/ekspresi/')


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
