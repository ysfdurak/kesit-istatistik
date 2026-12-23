// Şıklar cevabı ele vermesin: konuyu bilmeyen çözücü (yalnız uzunluk, noktalama ve sözcük seçimine bakar)
// soruların kaçını biliyor? Aralık 2026: "bilmeden doğru yapıyorum" geri bildirimi üzerine.
// Sınır, bugünkü ölçümün biraz üstüdür; yeni içerik oranı yükseltirse durur. Sınır yükseltilmez, şık düzeltilir.
const fs = require('node:fs'), path = require('node:path'), assert = require('node:assert/strict');
const { topla } = require('./soru/topla.cjs'), { olc, yaz } = require('./soru/kor-cozucu.cjs');
const kok = path.join(__dirname, '..');
const dosyalar = fs.readdirSync(path.join(kok, 'docs')).filter(f => f.endsWith('.js')).map(f => 'docs/' + f);
const sorular = topla(dosyalar.map(f => path.join(kok, f)));
assert(sorular.length >= 120, 'yalnız ' + sorular.length + ' soru bulundu: toplayıcı içeriği okuyamıyor, denetim geçersiz');
// Uygulama soruları doğru şıkkı 'correct' ile değil ilk sıraya yazarak belirtir; genel toplayıcı onları görmez.
const w = {}; require('node:vm').runInNewContext(fs.readFileSync(path.join(kok, 'docs/content.js'), 'utf8'), { window: w });
const uyg = [...new Map(w.COURSE.lessons.map(l => l.applicationCheck).filter(Boolean).map(q => [q.q, { id: q.q.slice(0, 40), q: q.q, o: q.options, a: 0 }])).values()];
assert(uyg.length >= 25, 'uygulama soruları bulunamadı');
// Vaka ve tanı sorularının doğru şıkkı da hep ilk yazılır; ekrandaki sıra sikSirasi ile türer.
const oku = f => require('node:vm').runInNewContext(fs.readFileSync(path.join(kok, 'docs', f), 'utf8'), { window: w });
['math.js', 'business-content.js', 'business-content-v7.js'].forEach(oku);
const vaka = Object.values(w.BUSINESS_DATA).flatMap(v => v.checks).map(([q, o]) => ({ id: q.slice(0, 40), q, o, a: 0 }));
assert(vaka.length >= 28, 'vaka soruları bulunamadı');
const hepsi = [...w.COURSE.lessons.map(l => ({ id: l.id, q: l.concept.q, o: l.concept.options, a: 0 })), ...uyg, ...vaka];
assert(hepsi.every(x => x.o.length === 4 && new Set(x.o).size === 4), 'her soruda dört ayrı şık olmalı');
const rh = olc(hepsi);
console.log(yaz('Ders, uygulama ve vaka soruları', rh));
assert(rh.kor <= 0.44 && rh.bicim <= 0.32, 'şıklar cevabı ele veriyor');
// Ekrandaki yer: eski sürüm şıkları ders numarasına göre kaydırıyordu, doğru şık C, B, A, C, B, A diye dolaşıyordu.
const yer = w.COURSE.lessons.flatMap(l => [1, 2].map(i => { const o = i === 1 ? l.concept.options : l.applicationCheck.options; return w.sikSirasi(o.length, l.id + '|' + i + '|' + o[0]).indexOf(0); }));
for (let k = 0; k < 4; k++) { const pay = yer.filter(x => x === k).length / yer.length; assert(pay > 0.17 && pay < 0.33, 'doğru şık ' + 'ABCD'[k] + ' yerinde %' + Math.round(100 * pay)); }
for (let ara = 1; ara <= 8; ara++) { const ayni = yer.filter((x, i) => i >= ara && x === yer[i - ara]).length / (yer.length - ara); assert(ayni < 0.4, ara + ' soruda bir aynı yer tekrar ediyor'); }
const ru = olc(uyg);
console.log(yaz('Uygulama soruları', ru));
assert(ru.kor <= 0.55, 'uygulama sorularının şıkları cevabı ele veriyor');
// Bu test eskiden 3'ten az şıklı soruyu saymadan geçiyordu; 60 iki şıklı ve 13 üç şıklı soru böyle gözden kaçtı (Aralık 2026).
const az = [...new Map([...sorular, ...hepsi].map(x => [x.q, x])).values()].filter(x => x.o.length < 4 || new Set(x.o).size < x.o.length);
assert.deepEqual(az.map(x => x.q), [], 'dört ayrı şıkkı olmayan soru var');
const r = olc(sorular);
console.log(yaz('Kesit İstatistik', r));
assert(r.kor <= 0.39, 'şıklar cevabı ele veriyor; en kolaylar:\n' + r.eleVerenler.slice(0, 15).map(x => x.id + ' ' + x.q.slice(0, 80)).join('\n'));
assert(r.enUzun <= 0.45 && r.enKisa <= 0.45, 'doğru şık boyundan anlaşılıyor');
assert(r.ortak <= 0.33, 'öteki şıklarla en çok parça paylaşan şık doğru çıkıyor: yanlışlar ikişerli karşıt düzende yazılmalı');
assert.deepEqual(r.azSik.map(x => x.id + ' ' + x.q.slice(0, 60)), [], 'dört şıkkı olmayan soru var');
