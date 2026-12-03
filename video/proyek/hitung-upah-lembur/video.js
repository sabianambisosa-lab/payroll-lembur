// Dibuat dari skrip.md. Style: chibi-stiker. Durasi tiap adegan dari timing.js (jeda di vo.wav).
// `ucapan` = kalimat yang dibacakan, dipakai selaraskan.cjs bila berbeda dari teks di layar.
window.VIDEO = {
  judul: 'Menghitung Upah Lembur',
  format: '9:16',
  adegan: [
    { tipe: 'judul', ekspresi: 'senang', label: 'Upah lembur', teks: 'Menghitung upah lembur karyawan sekarang *nggak perlu ribet*!',
      ucapan: 'Menghitung upah lembur karyawan sekarang nggak perlu ribet!' },
    { tipe: 'bicara', ekspresi: 'menjelaskan', teks: 'Karena setiap jam lembur punya *tarif yang berbeda*.' },
    { tipe: 'angka', ekspresi: 'menjelaskan', angka: 1.5, akhiran: '×', teks: 'Untuk *jam pertama*, upah lembur dibayar 1,5 kali upah sejam.',
      ucapan: 'Untuk jam pertama, upah lembur dibayar satu setengah kali upah sejam.' },
    { tipe: 'angka', ekspresi: 'antusias', angka: 2, akhiran: '×', teks: 'Untuk *jam berikutnya*, dibayar 2 kali upah sejam.' },
    { tipe: 'bicara', ekspresi: 'berpikir', teks: 'Lalu, bagaimana cara menghitung *upah sejam*?' },
    { tipe: 'angka', ekspresi: 'menjelaskan', lanjut: true, angka: 173, awalan: '÷', teks: '*Gaji bulanan* dibagi 173.',
      ucapan: 'Gaji bulanan dibagi seratus tujuh puluh tiga.' },
    { tipe: 'daftar', ekspresi: 'setuju', judul: 'Yang perlu kamu siapkan adalah:', item: ['Gaji pokok', 'Jumlah jam lembur', 'Hari kerja atau hari libur'],
      ucapan: 'Yang perlu kamu siapkan adalah gaji pokok, jumlah jam lembur, dan hari kerja atau hari libur.' },
    { tipe: 'cta', ekspresi: 'antusias', teks: 'Biar aplikasi yang *menghitung*.', tombol: 'Coba Payroll Lembur sekarang!' },
  ],
};
