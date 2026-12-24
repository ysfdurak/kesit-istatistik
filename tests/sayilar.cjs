// Belgede ve İngilizce turda yazan sayılar içerikten sayılır (denetim KIS-05: README 360 görev diyordu, 363 vardı).
// Çalıştırma: node tests/sayilar.cjs
const assert = require('node:assert/strict'), fs = require('node:fs'), path = require('node:path'), vm = require('node:vm');
const kok = path.resolve(__dirname, '..'), oku = f => fs.readFileSync(path.join(kok, f), 'utf8');
const w = {}; w.window = w; vm.createContext(w);
for (const f of ['docs/content.js', 'docs/ders-alistirma.js', 'docs/ecosystem-data-v9.js', 'docs/v9-content.js']) vm.runInContext(oku(f), w);
const K = w.KesitV9Content, gorevler = Object.values(w.KESIT_DERS_ALISTIRMA.dersler);
const S = { ders: w.COURSE.lessons.length, modul: w.COURSE.modules.length, gorev: gorevler.reduce((n, g) => n + g.length, 0), enAz: Math.min(...gorevler.map(g => g.length)),
  vaka: w.KESIT_ECOSYSTEM.cases.length, hata: K.MISTAKES.length, mulakat: Object.values(K.INTERVIEW).flat().length };
const BEKLENEN = {
  'README.md': [`${S.modul} modülde ${S.ders} ders`, `en az ${S.enAz} uygulamalı görev (toplam ${S.gorev})`, `${S.vaka} vaka`, `${S.hata} sık hata ve ${S.mulakat} mülakat sorusu`, `${S.ders} lessons in ${S.modul} modules`, `${S.hata} common mistakes and ${S.mulakat} interview questions`],
  'docs/PROJE.md': [`${S.modul} modül, ${S.ders} ders`, `${S.gorev} görev`, `${S.vaka} vaka`],
  'docs/en-tour.js': [`${S.ders} lessons in ${S.modul} modules`],
};
for (const [f, l] of Object.entries(BEKLENEN)) for (const x of l) assert.ok(oku(f).includes(x), `${f}: "${x}" yazmıyor (içerikten sayılan)`);
console.log(`Sayılar: ${JSON.stringify(S)}; ${Object.values(BEKLENEN).flat().length} ifade içerikle aynı.`);
