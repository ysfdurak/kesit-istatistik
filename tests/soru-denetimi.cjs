// Şıklar cevabı ele vermesin: konuyu bilmeyen çözücü (yalnız uzunluk, noktalama ve sözcük seçimine bakar)
// soruların kaçını biliyor? Aralık 2026: "bilmeden doğru yapıyorum" geri bildirimi üzerine.
// Sınır, bugünkü ölçümün biraz üstüdür; yeni içerik oranı yükseltirse durur. Sınır yükseltilmez, şık düzeltilir.
const fs = require('node:fs'), path = require('node:path'), assert = require('node:assert/strict');
const { topla } = require('./soru/topla.cjs'), { olc, yaz } = require('./soru/kor-cozucu.cjs');
const kok = path.join(__dirname, '..');
const dosyalar = fs.readdirSync(path.join(kok, 'docs')).filter(f => f.endsWith('.js')).map(f => 'docs/' + f);
const sorular = topla(dosyalar.map(f => path.join(kok, f)));
assert(sorular.length >= 120, 'yalnız ' + sorular.length + ' soru bulundu: toplayıcı içeriği okuyamıyor, denetim geçersiz');
const r = olc(sorular);
console.log(yaz('Kesit İstatistik', r));
assert(r.kor <= 0.58, 'şıklar cevabı ele veriyor; en kolaylar:\n' + r.eleVerenler.slice(0, 15).map(x => x.id + ' ' + x.q.slice(0, 80)).join('\n'));
assert(r.enUzun <= 0.45 && r.enKisa <= 0.45, 'doğru şık boyundan anlaşılıyor');
