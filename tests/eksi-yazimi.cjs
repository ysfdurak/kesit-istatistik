'use strict';
// Eksi yazımları (ortak kural K3 eki, 27 Aralık 2026): alıştırma cevabı "−1.250" -1,25 okunuyordu. İki cevap kutusunun okuyucusu da sınanır.
// Beklenenler elle; iade-raporu.json toplamları pandas ile, metne çevrilmeden önceki doğru tutarlardan.
const fs = require('node:fs'), vm = require('node:vm'), assert = require('node:assert/strict'), path = require('node:path');
const kok = path.join(__dirname, '..'), json = f => JSON.parse(fs.readFileSync(path.join(__dirname, f), 'utf8'));
const ctx = {console, Math, Date, JSON, Number, String, Object, Array, Set, Map, Intl, localStorage: {getItem: () => null, setItem() {}}};
ctx.window = ctx; ctx.globalThis = ctx;
ctx.document = {addEventListener() {}, querySelector: () => null, querySelectorAll: () => []};
vm.createContext(ctx);
for (const f of ['kesit-kayit.js', 'kesit-tekrar.js', 'content.js', 'math.js', 'analysis-engine.js', 'ecosystem-data-v9.js', 'v9-content.js', 'v9-app.js', 'ders-alistirma.js', 'v10-alistirma.js']) vm.runInContext(fs.readFileSync(path.join(kok, 'docs', f), 'utf8'), ctx, {filename: f});
const V9 = ctx.KesitV9._test.parseNum, V10 = ctx.KesitV10.sayi, Y = json('eksi-yazimlari.json'), I = json('iade-raporu.json');
// v10'da tek noktalı "1.250" bilerek ondalıktır (0.123 yazılabilsin); binlik okuma cevaba göre ayrıca denenir (tur 2)
const tekNokta = s => /^\D*\d{1,3}\.\d{3}\D*$/.test(s);
let hata = 0; const dene = (f, ad) => { try { f(); } catch (e) { hata++; console.log('HATA', ad, String(e.message).split('\n')[0]); } };
for (const [y, d] of Y.eksi) {
  dene(() => assert.equal(V9(y) + 0, d + 0), 'v9 ' + y);
  dene(() => assert.equal(V10(y) + 0, (tekNokta(y) ? d / 1000 : d) + 0), 'v10 ' + y);
}
// Boşluklu binlik ve yüzde (denetim, 27 Aralık 2026): eksi düzeltmesi bunları reddetmeye başlamıştı
for (const [y, d] of [['−1 250', -1250], ['− 1 250,50', -1250.5], ['−1\u00a0250', -1250], ['−1\u202f250,5', -1250.5], ['−12 345 678', -12345678], ['1 250-', -1250], ['(1 250)', -1250], ['–1 250', -1250], ['- 1 250', -1250], ['1 250', 1250],
  ['−5 %', -5], ['%−5', -5], ['% −5', -5], ['−%5', -5], ['−% 5', -5], ['−5%', -5], ['−5\u00a0%', -5], ['5- %', -5], ['(5 %)', -5], ['-%12,5', -12.5], ['−1 250 %', -1250], ['5 %', 5]])
  for (const [ad, f] of [['v9', V9], ['v10', V10]]) dene(() => assert.equal(f(y), d), ad + ' ' + y);
for (const y of Y.degil) for (const [ad, f] of [['v9', V9], ['v10', V10]]) dene(() => assert.ok(Number.isNaN(f(y))), ad + ' ' + y);
for (const [ad, f] of [['v9', V9], ['v10', V10]]) {
  const t = I.satirlar.map(s => f(s[2])), top = a => Math.round(a.reduce((x, y) => x + y, 0) * 100) / 100;
  if (ad === 'v9') { dene(() => assert.equal(top(t), I.toplam), ad + ' toplam'); dene(() => assert.equal(top(t.filter(x => x < 0)), I.iade), ad + ' iade'); }
  else dene(() => assert.ok(t.every((x, i) => Number.isFinite(x) && (x < 0) === /[-(–−]/.test(I.satirlar[i][2]))), ad + ' işaret');
}
if (hata) { console.log(hata + ' HATA'); process.exit(1); }
console.log(`eksi yazımları: ${Y.eksi.length} doğru, ${Y.degil.length} farklı, ${I.satirlar.length} satırlık iade raporu tamam`);
