// Projenin dışarıda yazılan sayıları (ysfdurak.com ve Kesit ana sayfası) buradan okunur: sayilar.json. Sayılar içerikten çıkar, elle yazılmaz.
//   node tools/sayilar.cjs            sayilar.json'ı yazar
//   node tools/sayilar.cjs --kontrol  dosya ya da belgedeki sayı içerikten gerideyse durur (CI)
// Anlatım: https://github.com/ysfdurak/ysfdurak.com/blob/main/docs/SAYILAR.md
const fs = require('node:fs'), path = require('node:path'), vm = require('node:vm');
const kok = path.join(__dirname, '..'), oku = (f) => fs.readFileSync(path.join(kok, f), 'utf8');
const tr = (n) => n.toLocaleString('tr-TR'), en = (n) => n.toLocaleString('en-US');

function say() {
  const w = {}; w.window = w; vm.createContext(w);
  for (const f of ['docs/content.js', 'docs/ders-alistirma.js', 'docs/ecosystem-data-v9.js']) vm.runInContext(oku(f), w, { filename: f });
  return { modul: w.COURSE.modules.length, ders: w.COURSE.lessons.length, gorev: Object.values(w.KESIT_DERS_ALISTIRMA.dersler).reduce((n, g) => n + g.length, 0), vaka: w.KESIT_ECOSYSTEM.cases.length };
}

// Belgede yazan hâli: sayı değişince belge de değişsin
const belge = (s) => ({
  'README.md': [`${tr(s.modul)} modülde ${tr(s.ders)} ders`, `(toplam ${tr(s.gorev)})`],
  'docs/en-tour.js': [`(${en(s.gorev)} in total)`], // tur 360 diyordu, 363 vardı (2 Ocak 2027)
});

(async () => {
  const s = await say(), metin = JSON.stringify(s, null, 2) + '\n';
  for (const [k, n] of Object.entries(s)) if (!Number.isInteger(n) || n < 1) throw new Error(`${k}: sayılamadı (${n})`);
  if (!process.argv.includes('--kontrol')) { fs.writeFileSync(path.join(kok, 'sayilar.json'), metin); console.log(metin.trim()); return; }
  const hata = [];
  if (oku('sayilar.json') !== metin) hata.push('sayilar.json içerikten geride: node tools/sayilar.cjs');
  for (const [f, l] of Object.entries(belge(s))) for (const x of l) if (!oku(f).includes(x)) hata.push(`${f}: "${x}" yazmıyor (içerikten sayılan)`);
  if (hata.length) { console.error(hata.join('\n')); process.exit(1); }
  console.log('Sayılar içerikle aynı: ' + JSON.stringify(s));
})();
