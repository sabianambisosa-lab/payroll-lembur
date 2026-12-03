#!/usr/bin/env node
// Cocokkan voice-over dengan adegan: tiap adegan berganti tepat di jeda antarkalimat.
//
//   node video/engine/selaraskan.cjs video/proyek/<slug> <file-audio> [--jeda -35]
//
// Menulis <proyek>/timing.js berisi window.TIMING = { durasi: [...] } yang dibaca template.
// Cara kerja: ffmpeg silencedetect mencari semua jeda; target tiap batas adegan = proporsi
// kumulatif jumlah kata x panjang bicara; lalu dipilih jeda (berurutan) yang dekat dengan target
// dan panjang (jeda antarparagraf), lewat pemrograman dinamis. Adegan yang memotong paragraf yang
// sama dengan adegan sebelumnya diberi `lanjut: true` di video.js.
const { execFileSync, spawnSync } = require('node:child_process');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');

const die = m => { console.error('GAGAL: ' + m); process.exit(1); };
const [dirArg, audioArg, ...rest] = process.argv.slice(2);
if (!dirArg || !audioArg) die('pakai: node selaraskan.cjs <folder-proyek> <file-audio> [--jeda -35]');
const dir = path.resolve(dirArg), audio = path.resolve(audioArg);
const noise = rest[0] === '--jeda' ? +rest[1] : -35;
if (!fs.existsSync(path.join(dir, 'video.js'))) die('video.js tidak ada di ' + dir);
if (!fs.existsSync(audio)) die('audio tidak ada: ' + audio);

// --- adegan & jumlah kata yang diucapkan (field `ucapan` bila ada, selain itu teks yang tampil) ---
const ctx = { window: {} };
vm.runInNewContext(fs.readFileSync(path.join(dir, 'video.js'), 'utf8'), ctx);
const A = ctx.window.VIDEO.adegan;
const hitung = s => (s || '').replace(/\*/g, '').split(/\s+/).filter(Boolean).length;
const kata = A.map(a => a.ucapan ? hitung(a.ucapan)
  : hitung([a.label, a.teks, a.sub, a.judul, ...(a.item || []), a.tombol].filter(Boolean).join(' ')));
if (kata.some(k => k === 0)) die('ada adegan tanpa kata; isi field `ucapan` atau `teks`');

// --- jeda di audio ---
const total = +execFileSync('ffprobe', ['-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', audio]).toString();
const log = spawnSync('ffmpeg', ['-i', audio, '-af', `silencedetect=noise=${noise}dB:d=0.18`, '-f', 'null', '-'], { encoding: 'utf8' }).stderr;
const sil = [];
for (const m of log.matchAll(/silence_start: ([\d.]+)[\s\S]*?silence_end: ([\d.]+)/g)) {
  const s = { a: +m[1], b: +m[2] }, prev = sil[sil.length - 1];
  if (prev && s.a - prev.b < 0.1) prev.b = s.b;   // jeda yang terpotong desah/klik kecil = satu jeda
  else sil.push(s);
}
const mulaiBicara = sil.length && sil[0].a < 0.05 ? sil[0].b : 0;
const akhirBicara = sil.length && sil[sil.length - 1].b > total - 0.05 ? sil[sil.length - 1].a : total;
const kandidat = sil.filter(s => s.a > mulaiBicara + 0.3 && s.b < akhirBicara - 0.3).map(s => ({ t: (s.a + s.b) / 2, d: s.b - s.a }));

// --- target batas adegan ---
const N = A.length, sum = kata.reduce((x, y) => x + y, 0);
let cum = 0;
const target = kata.slice(0, -1).map(k => (cum += k, mulaiBicara + (cum / sum) * (akhirBicara - mulaiBicara)));

// Tiap batas memilih satu jeda (berurutan waktu, tiap jeda sekali pakai) ATAU "titik perkiraan"
// (target itu sendiri, biaya tetap) bila di sekitarnya memang tidak ada jeda. Tanpa opsi ini satu
// batas tanpa jeda menggeser semua batas sesudahnya ke jeda yang salah.
// Biaya jeda = jarak ke target / SIGMA + ln(1.2 / panjang jeda). Target dari proporsi kata bisa meleset
// ±2 dtk (tempo baca tiap paragraf berbeda), jadi panjang jeda yang paling menentukan: jeda antarparagraf
// (0.5–1.5 dtk) mengalahkan jeda koma di tengah kalimat (±0.2 dtk) walau jeda koma lebih dekat ke target.
// Adegan bertanda `lanjut: true` (potongan dari paragraf yang sama dengan adegan sebelumnya) hanya
// berharap jeda pendek antarkalimat, jadi bobot panjang jedanya kecil dan titik perkiraan lebih murah.
const SIGMA = 1.5, MIN_ADEGAN = 0.6;
const pendekJeda = d => Math.log(1.2 / Math.min(Math.max(d, 0.05), 1.2));
let batas = [], perkiraan = [], jedaDipakai = [];
if (N > 1) {
  const opsi = target.map((tg, k) => {
    const lanjut = !!A[k + 1].lanjut, w = lanjut ? 0.3 : 1, tanpa = lanjut ? 1.2 : 2.5;
    return [...kandidat.map((c, j) => ({ t: c.t, j, biaya: Math.abs(c.t - tg) / SIGMA + w * pendekJeda(c.d) })),
      { t: tg, j: -1, biaya: tanpa }];
  });
  const dp = opsi.map(o => o.map(() => ({ biaya: Infinity, dari: -1 })));
  opsi[0].forEach((o, i) => { if (o.t > mulaiBicara + MIN_ADEGAN) dp[0][i].biaya = o.biaya; });
  for (let k = 1; k < N - 1; k++) {
    opsi[k].forEach((o, i) => {
      opsi[k - 1].forEach((p, h) => {
        const ok = o.t - p.t >= MIN_ADEGAN && (o.j < 0 || p.j < 0 || o.j > p.j);
        const b = dp[k - 1][h].biaya + o.biaya;
        if (ok && b < dp[k][i].biaya) dp[k][i] = { biaya: b, dari: h };
      });
    });
  }
  const akhir = dp[N - 2].map(x => x.biaya), min = Math.min(...akhir);
  if (min === Infinity) {   // adegan terlalu rapat (< MIN_ADEGAN): pakai proporsi kata saja
    batas = target; perkiraan = target.map((_, k) => k + 1);
  } else {
    let i = akhir.indexOf(min);
    batas = new Array(N - 1);
    for (let k = N - 2; k >= 0; k--) {
      const o = opsi[k][i]; batas[k] = o.t; jedaDipakai[k] = o.j < 0 ? null : kandidat[o.j].d; if (o.j < 0) perkiraan.push(k + 1);
      i = dp[k][i].dari;
    }
    perkiraan.sort((a, b) => a - b);
  }
}

const ekor = 0.6;
const titik = [0, ...batas, total + ekor];
const durasi = titik.slice(1).map((t, i) => +(t - titik[i]).toFixed(3));
fs.writeFileSync(path.join(dir, 'timing.js'),
  `// Dibuat oleh selaraskan.cjs dari ${path.basename(audio)} (${total.toFixed(2)} dtk). Jangan edit manual.\n` +
  `window.TIMING = ${JSON.stringify({ audio: path.basename(audio), total: +total.toFixed(3), durasi })};\n`);

console.log(`audio ${total.toFixed(2)} dtk, bicara ${mulaiBicara.toFixed(2)}–${akhirBicara.toFixed(2)}, ${kandidat.length} jeda ditemukan, ${N} adegan`);
console.table(A.map((a, i) => ({ no: i + 1, mulai: titik[i].toFixed(2), durasi: durasi[i].toFixed(2), kata: kata[i],
  jeda: i === 0 ? '' : jedaDipakai[i - 1] == null ? 'perkiraan' : jedaDipakai[i - 1].toFixed(2),
  teks: String(a.ucapan || a.teks || a.judul || '').replace(/\*/g, '').slice(0, 40) })));
if (perkiraan.length) console.log(`CATATAN: tidak ada jeda yang cocok di awal adegan ${perkiraan.map(k => k + 1).join(', ')}; titiknya diperkirakan dari jumlah kata. ` +
  `Wajar bila satu paragraf dipecah jadi beberapa adegan; kalau terjadi di antara paragraf, minta audio dengan jeda antarparagraf.`);
const pendek = durasi.map((d, i) => d < 1.2 ? i + 1 : 0).filter(Boolean);
if (pendek.length) console.log(`PERINGATAN: adegan ${pendek.join(', ')} kurang dari 1,2 dtk; pertimbangkan menggabungnya.`);
console.log('ditulis: ' + path.join(dir, 'timing.js'));
