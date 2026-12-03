#!/usr/bin/env node
// Render halaman video (template style + video.js) menjadi MP4 frame-per-frame.
//
//   node video/engine/render.cjs <proyek>/index.html [opsi]
//     --storyboard     hanya buat build/storyboard.png (1 frame per adegan), tanpa video
//     --vo <file>      voice-over; durasi video otomatis mengikuti panjang audio
//     --musik <file>   musik latar (diulang bila pendek, fade out di akhir); `otomatis` = buat musik
//                      orisinal sepanjang video dengan buat-musik.py (build/musik.m4a)
//     --musik-db <n>   level musik relatif ke voice-over dalam LU (default -14); tanpa VO musik -16 LUFS
//     --audio-saja     jangan render gambar: ganti audio MP4 yang sudah ada dengan --vo/--musik (beberapa detik)
//     --fps <n>        default 30
//     --out <file>     default <proyek>/build/<nama-proyek>.mp4
//
// Kontrak halaman (lihat SKILL.md): window.VIDEO, window.READY, window.SIZE,
// window.DUR, window.PLAN, window.CHECK(), window.seek(t) yang TIDAK mengembalikan nilai.
const { chromium } = require('playwright');
const { spawn, spawnSync, execFileSync } = require('node:child_process');
const { once } = require('node:events');
const fs = require('node:fs');
const path = require('node:path');

function args() {
  const a = process.argv.slice(2), o = { fps: 30 };
  for (let i = 0; i < a.length; i++) {
    if (a[i] === '--storyboard' || a[i] === '--audio-saja') o[a[i].slice(2)] = true;
    else if (a[i].startsWith('--')) o[a[i].slice(2)] = a[++i];
    else o.html = path.resolve(a[i]);
  }
  if (!o.html || !fs.existsSync(o.html)) die('pakai: node render.cjs <proyek>/index.html [--storyboard] [--vo f] [--musik f]');
  o.fps = +o.fps;
  o.dir = path.dirname(o.html);
  o.build = path.join(o.dir, 'build');
  o.out = path.resolve(o.out || path.join(o.build, path.basename(o.dir) + '.mp4'));
  for (const k of ['vo', 'musik']) if (o[k] && !(k === 'musik' && o[k] === 'otomatis')) {
    o[k] = path.resolve(o[k]); if (!fs.existsSync(o[k])) die(`file ${k} tidak ada: ${o[k]}`);
  }
  o.musikDb = o['musik-db'] != null ? +o['musik-db'] : -14;
  return o;
}
// Integrated loudness (LUFS, EBU R128) sebuah file audio setelah diubah ke format mix (48 kHz stereo,
// sama dengan rantai filter di bawah; VO mono jadi stereo); null bila senyap.
const FORMAT_MIX = 'aresample=48000,aformat=channel_layouts=stereo';
function lufs(f) {
  const log = spawnSync('ffmpeg', ['-hide_banner', '-nostats', '-i', f, '-af', FORMAT_MIX + ',ebur128', '-f', 'null', '-'], { encoding: 'utf8' }).stderr;
  const m = [...log.matchAll(/I:\s+(-?[\d.]+) LUFS/g)].pop();
  return m && +m[1] > -70 ? +m[1] : null;
}
function die(m) { console.error('GAGAL: ' + m); process.exit(1); }
function durasiAudio(f) {
  return +execFileSync('ffprobe', ['-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f]).toString().trim();
}
function ffmpeg(argv, stdin) {
  const p = spawn('ffmpeg', ['-y', '-loglevel', 'error', ...argv], { stdio: [stdin ? 'pipe' : 'ignore', 'inherit', 'inherit'] });
  const done = new Promise((ok, no) => p.on('close', c => (c === 0 ? ok() : no(new Error('ffmpeg exit ' + c)))));
  return { p, done };
}

async function bukaHalaman(browser, o, size) {
  const page = await browser.newPage({ viewport: size || { width: 1080, height: 1920 } });
  // Semua aset harus lokal. Permintaan ke internet digagalkan agar error muncul cepat, bukan hang.
  await page.route('**/*', r => (/^(file|data|blob):/.test(r.request().url()) ? r.continue() : r.abort()));
  const blocked = [];
  page.on('requestfailed', r => blocked.push(r.url()));
  page.on('pageerror', e => die('error JS di halaman: ' + e.message));
  if (o.voDur) await page.addInitScript(d => { window.VO_DUR = d; }, o.voDur);
  await page.goto('file://' + o.html, { timeout: 15000 });
  await page.waitForFunction(() => window.READY === true, null, { timeout: 15000 })
    .catch(() => die('halaman tidak pernah READY (cek font/aset/video.js). Gagal dimuat: ' + blocked.join(', ')));
  return page;
}

(async () => {
  const o = args();
  fs.mkdirSync(o.build, { recursive: true });
  if (o.vo) o.voDur = durasiAudio(o.vo);
  if (o['audio-saja']) {
    if (!fs.existsSync(o.out)) die('--audio-saja butuh video yang sudah dirender: ' + o.out);
    if (!o.vo && !o.musik) die('--audio-saja butuh --vo dan/atau --musik');
    const videoOnly = path.join(o.build, '_video.mp4');
    fs.copyFileSync(o.out, videoOnly);
    return audioDanSelesai(o, videoOnly, durasiAudio(videoOnly));
  }

  const browser = await chromium.launch();
  // Muat sekali untuk membaca ukuran format, lalu muat ulang dengan viewport yang benar.
  let page = await bukaHalaman(browser, o);
  const size = await page.evaluate(() => ({ width: window.SIZE.w, height: window.SIZE.h }));
  await page.close();
  page = await bukaHalaman(browser, o, size);

  const errors = await page.evaluate(() => window.CHECK());
  if (errors.length) die('cek halaman:\n  - ' + errors.join('\n  - '));
  const DUR = await page.evaluate(() => window.DUR);
  const PLAN = await page.evaluate(() => window.PLAN);

  console.log(`\n${path.basename(o.dir)}  ${size.width}x${size.height}  ${o.fps}fps  total ${DUR.toFixed(2)}s` + (o.voDur ? `  (VO ${o.voDur.toFixed(2)}s)` : ''));
  console.table(PLAN.map(s => ({ no: s.no, tipe: s.tipe, mulai: s.mulai.toFixed(2), durasi: s.durasi.toFixed(2), kata: s.kata, teks: s.teks.slice(0, 48) })));

  const shot = async t => { await page.evaluate(x => { window.seek(x); }, t); return page.screenshot({ type: 'jpeg', quality: 95 }); };

  if (o.storyboard) {
    const tmp = fs.mkdtempSync(path.join(o.build, 'sb-'));
    for (const [i, s] of PLAN.entries()) fs.writeFileSync(path.join(tmp, `f${String(i).padStart(3, '0')}.jpg`), await shot(s.mulai + s.durasi * 0.7));
    await browser.close();
    const cols = Math.min(PLAN.length, 6), rows = Math.ceil(PLAN.length / cols);
    const w = size.width > size.height ? 480 : 300;
    const sb = path.join(o.build, 'storyboard.png');
    await ffmpeg(['-framerate', '1', '-i', path.join(tmp, 'f%03d.jpg'), '-vf', `scale=${w}:-1,tile=${cols}x${rows}:padding=6:color=white`, '-frames:v', '1', sb]).done;
    fs.rmSync(tmp, { recursive: true });
    console.log('storyboard: ' + sb);
    return;
  }

  const n = Math.round(DUR * o.fps);
  const videoOnly = o.vo || o.musik ? path.join(o.build, '_video.mp4') : o.out;
  const enc = ffmpeg(['-f', 'image2pipe', '-framerate', String(o.fps), '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18',
    '-pix_fmt', 'yuv420p', '-movflags', '+faststart', videoOnly], true);
  const t0 = Date.now();
  let posterT = PLAN[0].mulai + PLAN[0].durasi * 0.8, step = Math.max(1, Math.round(n / 10));
  for (let i = 0; i < n; i++) {
    const t = i / o.fps, buf = await shot(t);
    if (Math.abs(t - posterT) < 0.5 / o.fps) fs.writeFileSync(path.join(o.build, 'poster.jpg'), buf);
    if (!enc.p.stdin.write(buf)) await once(enc.p.stdin, 'drain');
    if (i % step === 0) process.stdout.write(`\r  render ${Math.round((i / n) * 100)}%`);
  }
  enc.p.stdin.end();
  await enc.done;
  await browser.close();
  process.stdout.write(`\r  render 100%  (${n} frame, ${((Date.now() - t0) / 1000).toFixed(0)} detik)\n`);
  await audioDanSelesai(o, videoOnly, DUR);
})().catch(e => die(e.stack || e.message));

// Tempel VO/musik ke video (videoOnly dihapus setelahnya), lalu cek durasi akhir.
async function audioDanSelesai(o, videoOnly, DUR) {
  if (o.musik === 'otomatis') {
    o.musik = path.join(o.build, 'musik.m4a');
    const r = spawnSync('python3', ['-I', path.join(__dirname, 'buat-musik.py'), DUR.toFixed(3), o.musik], { encoding: 'utf8' });
    if (r.status !== 0) die('buat-musik.py gagal: ' + (r.stderr || r.stdout));
    process.stdout.write('  ' + r.stdout);
  }
  if (o.vo || o.musik) {
    // VO penuh. Musik diatur ke loudness target (EBU R128): o.musikDb LU di bawah VO, atau -16 LUFS
    // tanpa VO, sehingga file musik keras/pelan apa pun hasilnya sama. Musik fade out 1,5 dtk terakhir.
    // Limiter hanya menahan puncak (tanpa menaikkan level).
    const inputs = ['-i', videoOnly], f = [];
    let idx = 1, vo, mu, gain = 0;
    if (o.vo) { inputs.push('-i', o.vo); vo = idx++; }
    if (o.musik) {
      inputs.push('-stream_loop', '-1', '-i', o.musik); mu = idx++;
      const lm = lufs(o.musik), lv = o.vo ? lufs(o.vo) : null;
      const target = o.vo && lv != null ? lv + o.musikDb : -16;
      gain = lm == null ? -18 : target - lm;
      console.log(`  musik ${lm} LUFS → ${target.toFixed(1)} LUFS (${gain >= 0 ? '+' : ''}${gain.toFixed(1)} dB)` +
        (o.vo ? `, VO ${lv} LUFS, selisih ${o.musikDb} LU` : ''));
    }
    const fadeSt = Math.max(0, DUR - 1.5).toFixed(2);
    if (o.vo) f.push(`[${vo}:a]${FORMAT_MIX},apad[v]`);
    if (o.musik) f.push(`[${mu}:a]${FORMAT_MIX},volume=${gain.toFixed(2)}dB,afade=t=out:st=${fadeSt}:d=1.5[m]`);
    f.push((o.vo && o.musik ? '[v][m]amix=inputs=2:duration=longest:normalize=0' : `[${o.vo ? 'v' : 'm'}]anull`) +
      ',alimiter=limit=0.95:level=false[a]');
    await ffmpeg([...inputs, '-filter_complex', f.join(';'), '-map', '0:v', '-map', '[a]', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k',
      '-t', DUR.toFixed(3), '-movflags', '+faststart', o.out]).done;
    fs.rmSync(videoOnly);
  }

  const real = durasiAudio(o.out);
  const ok = Math.abs(real - DUR) <= 1 / o.fps + 0.05;
  console.log(`${ok ? 'OK' : 'PERINGATAN'}: ${o.out}  durasi ${real.toFixed(2)}s (rencana ${DUR.toFixed(2)}s)  ${(fs.statSync(o.out).size / 1e6).toFixed(1)} MB`);
  if (!ok) process.exit(2);
}
