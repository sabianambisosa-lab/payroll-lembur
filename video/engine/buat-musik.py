"""Musik latar orisinal untuk video, disintesis dari nol (tanpa sampel/rekaman), jadi bebas hak cipta.

    python3 -I video/engine/buat-musik.py <durasi-detik> <keluaran.m4a|.wav> [--bpm 100]
    (biasanya tidak dipanggil langsung: render.cjs --musik otomatis memanggilnya dengan durasi video)

Lagu ceria ringan untuk video penjelasan: progresi C – G – Am – F, ±100 BPM.
- marimba berarpeggio (melodi utama), petikan senar di ketukan 2 & 4, bass lembut,
  kick + jentik jari pelan, shaker, pad hangat, sedikit gema.
- Birama 1 hanya marimba + pad, birama 2 shaker masuk, birama 3 dst. lengkap; separuh kedua
  pola marimba berubah supaya tidak monoton.
- Panjangnya pas dengan video: tempo digeser sedikit agar birama terakhir selesai EKOR detik sebelum
  akhir, lalu ditutup akor C yang berdering (render.cjs memudarkan 1,5 dtk terakhir).
- Keseimbangan antarinstrumen diatur dari RMS tiap instrumen (dB relatif ke marimba), bukan
  dari telinga, jadi hasilnya stabil. Deterministik: durasi sama = file sama.
- Hanya puncaknya yang dinormalisasi (-1 dBFS); level akhir di video diatur render.cjs
  (relatif terhadap voice-over).
Butuh numpy dan ffmpeg.
"""
import subprocess
import sys

import numpy as np

SR = 44100
EKOR = 1.6
rng = np.random.default_rng(7)

# (nada bass, voicing akor) dengan voice leading halus
AKOR = [(48, [60, 64, 67]),   # C
        (43, [59, 62, 67]),   # G
        (45, [57, 60, 64]),   # Am
        (41, [57, 60, 65])]   # F
# level tiap instrumen (dB RMS relatif ke marimba)
LEVEL = {'marimba': 0, 'bass': -5, 'petik': -6, 'pad': -11, 'kick': -10, 'jentik': -14, 'shaker': -20}
GEMA = -13  # dB kirim ke gema


def mtof(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def waktu(d):
    return np.arange(int(d * SR)) / SR


def naik(t, a):
    return np.minimum(1.0, t / a)


def fconv(x, h):
    n = len(x) + len(h) - 1
    N = 1 << (n - 1).bit_length()
    y = np.fft.irfft(np.fft.rfft(x, N) * np.fft.rfft(h, N), N)[:n]
    o = (len(h) - 1) // 2
    return y[o:o + len(x)]


def lowpass(x, fc, taps=255):
    n = np.arange(taps) - (taps - 1) / 2
    h = np.sinc(2 * fc / SR * n) * np.hamming(taps)
    return fconv(x, h / h.sum())


def highpass(x, fc):
    return x - lowpass(x, fc)


# ---------- instrumen (mono) ----------
def marimba(m, v):
    f, t = mtof(m), waktu(1.5)
    x = (np.sin(2 * np.pi * f * t) * np.exp(-t * (2.2 + f / 260))
         + 0.28 * np.sin(2 * np.pi * 3.93 * f * t) * np.exp(-t * 15)
         + 0.06 * np.sin(2 * np.pi * 9.8 * f * t) * np.exp(-t * 45))
    return v * x * naik(t, 0.002)


def petik(m, v, d):
    """Senar dipetik (aditif: harmonik tinggi meluruh lebih cepat), diredam setelah d detik."""
    f, t = mtof(m), waktu(d + 0.12)
    x = np.zeros_like(t)
    for h in range(1, 14):
        if h * f > 8000:
            break
        x += np.sin(np.pi * h * 0.2) / h * np.sin(2 * np.pi * h * f * t + h) * np.exp(-t * (2 + 2.5 * h))
    return v * x * naik(t, 0.003) * np.exp(-t * 3) * np.clip((d + 0.12 - t) / 0.12, 0, 1)


def bass(m, v, d):
    f, t = mtof(m), waktu(d + 0.06)
    x = np.sin(2 * np.pi * f * t) + 0.4 * np.sin(4 * np.pi * f * t) + 0.15 * np.sin(6 * np.pi * f * t)
    env = naik(t, 0.008) * np.exp(-t * 2.2) * np.clip((d + 0.06 - t) / 0.06, 0, 1)
    return v * np.tanh(1.4 * x * env)


def kick(v):
    t = waktu(0.4)
    f = 48 + 85 * np.exp(-t * 28)
    return v * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 11) * naik(t, 0.001)


def jentik(v):
    t = waktu(0.2)
    n = highpass(lowpass(rng.standard_normal(len(t)), 3800, 63), 1300)
    return v * n * naik(t, 0.0015) * np.exp(-t * 42)


def shaker(v):
    t = waktu(0.1)
    n = highpass(rng.standard_normal(len(t)), 6500)
    return v * n * naik(t, 0.014) * np.exp(-t * 50)


def pad(nada, d):
    t = waktu(d + 0.7)
    x = np.zeros_like(t)
    for m in nada:
        for det in (-0.08, 0.08):                 # dua suara sedikit sumbang = hangat & lebar
            f = mtof(m) * 2 ** (det / 12)
            for h in range(1, 7):
                x += np.sin(2 * np.pi * h * f * t + 3 * h + 40 * det) / h ** 1.6
    return x * naik(t, 0.4) * np.clip((d + 0.7 - t) / 0.7, 0, 1)


# ---------- aransemen ----------
def susun(durasi, bpm):
    bar0 = 240.0 / bpm
    N = max(4, round((durasi - EKOR) / bar0))
    bar = (durasi - EKOR) / N
    beat, e = bar / 4, bar / 8
    n = int(durasi * SR)
    stem = {k: np.zeros((2, n)) for k in LEVEL}

    def taruh(nama, t0, sig, pan=0.0):
        i = int(round(t0 * SR))
        if i >= n:
            return
        sig = sig[:n - i]
        stem[nama][0, i:i + len(sig)] += sig * np.sqrt(0.5 * (1 - pan))
        stem[nama][1, i:i + len(sig)] += sig * np.sqrt(0.5 * (1 + pan))

    POLA_A = [0, 2, 1, 2, 3, 2, 1, 2]
    POLA_B = [3, 2, 1, 0, 1, 2, 3, 2]
    for b in range(N):
        t0 = b * bar
        akar, vo = AKOR[b % 4]
        nada = vo + [vo[0] + 12]
        penuh = b >= 2
        pola = POLA_B if N // 2 <= b < N // 2 + 4 else POLA_A
        for k, idx in enumerate(pola):                       # marimba, satu oktaf di atas voicing
            v = (1.0 if k == 0 else 0.8 if k % 2 == 0 else 0.62) * (0.8 if b == 0 else 1)
            taruh('marimba', t0 + k * e, marimba(nada[idx] + 12, v), pan=(-0.25 if k % 2 else 0.25))
        taruh('pad', t0, pad(vo, bar))
        if b >= 1:
            for k in range(8):
                taruh('shaker', t0 + k * e, shaker(0.9 if k % 2 else 0.45), pan=-0.4)
        if not penuh:
            continue
        taruh('bass', t0, bass(akar, 1.0, beat * 1.5))
        taruh('bass', t0 + 2 * beat, bass(akar, 0.85, beat * 0.9))
        taruh('bass', t0 + 7 * e, bass(akar + 7, 0.6, e * 0.9))
        taruh('kick', t0, kick(1.0))
        taruh('kick', t0 + 2 * beat, kick(0.75))
        for kb in (1, 3):
            taruh('jentik', t0 + kb * beat, jentik(1.0), pan=0.1)
            for j, m in enumerate(nada):                      # strum turun
                taruh('petik', t0 + kb * beat + j * 0.012, petik(m, 1.0, beat * 0.55), pan=0.35)
        for j, m in enumerate(reversed(nada)):                # strum naik pelan di "and" ketukan 4
            taruh('petik', t0 + 7 * e + j * 0.010, petik(m, 0.55, e * 0.8), pan=0.35)

    # penutup: akor C berdering
    tA = N * bar
    akar, vo = AKOR[0]
    nada = vo + [vo[0] + 12]
    for j, m in enumerate(nada):
        taruh('marimba', tA + j * 0.02, marimba(m + 12, 0.9), pan=(-0.2 + 0.13 * j))
        taruh('petik', tA + j * 0.015, petik(m, 1.0, EKOR), pan=0.35)
    taruh('pad', tA, pad(vo, EKOR))
    taruh('bass', tA, bass(akar, 1.0, EKOR))
    taruh('kick', tA, kick(0.9))
    return stem, N, 240.0 / bar


def ir_gema(sec=1.3):
    t = waktu(sec)
    ir = [lowpass(rng.standard_normal(len(t)) * np.exp(-t * 5.0), 5500) for _ in range(2)]
    for x in ir:
        x[:int(0.018 * SR)] = 0
    return [x / np.sqrt(np.sum(x ** 2)) for x in ir]


def campur(stem):
    def rms(x):
        a = x[np.abs(x) > 1e-4]
        return np.sqrt(np.mean(a ** 2)) if a.size else 1.0
    ref = rms(stem['marimba'])
    for k in stem:
        stem[k] *= ref / rms(stem[k]) * 10 ** (LEVEL[k] / 20)
    kering = sum(stem.values())
    kirim = (stem['marimba'] + stem['petik'] + stem['jentik'] + stem['pad']).mean(axis=0)
    gema = np.array([fconv(kirim, h) for h in ir_gema()]) * 10 ** (GEMA / 20)
    mix = kering + gema
    mix -= mix.mean(axis=1, keepdims=True)
    return mix / np.max(np.abs(mix)) * 10 ** (-1 / 20)


def main(durasi, keluar, *opsi):
    durasi = float(durasi)
    bpm = float(opsi[opsi.index('--bpm') + 1]) if '--bpm' in opsi else 100.0
    if durasi < 6:
        sys.exit('GAGAL: durasi musik minimal 6 detik')
    stem, N, bpm_nyata = susun(durasi, bpm)
    mix = campur(stem).T.astype(np.float32)
    kodek = ['-c:a', 'pcm_s16le'] if keluar.endswith('.wav') else ['-c:a', 'aac', '-b:a', '192k']
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-',
                    *kodek, keluar], input=mix.tobytes(), check=True)
    print(f'musik: {keluar}  {durasi:.2f} dtk, {N} birama + akor penutup, {bpm_nyata:.1f} BPM')


if __name__ == '__main__':
    if len(sys.argv) < 3:
        sys.exit('pakai: python3 -I buat-musik.py <durasi-detik> <keluaran.m4a|.wav> [--bpm 100]')
    main(*sys.argv[1:])
