'use strict';
// NIST Statistical Reference Datasets (StRD): sonuçları NIST'in onayladığı veri setleri. Veri ve sonuç başkasının.
// https://www.itl.nist.gov/div898/strd/ · Norris (regresyon), Michelso, NumAcc3-4 (ortalama ve sapma), SiRstv (varyans analizi)
global.window = global;
require('../docs/math.js');
require('../docs/analysis-engine.js');
const assert = require('assert');
const S = global.Stats, E = global.AnalysisEngine;
let n = 0;
const yakin = (ad, x, onay, hane) => { n++; assert.ok(Math.abs(x - onay) <= Math.abs(onay) * 10 ** -hane, `${ad}: ${x}, NIST ${onay}`); };
// y x
const NORRIS = `
  0.1 0.2 338.8 337.4 118.1 118.2 888.0 884.6 9.2 10.1 228.1 226.5 668.5 666.3 998.5 996.3 449.1 448.6 778.9 777.0
  559.2 558.2 0.3 0.4 0.1 0.6 778.1 775.5 668.8 666.9 339.3 338.0 448.9 447.5 10.8 11.6 557.7 556.0 228.3 228.1 998.0
  995.8 888.8 887.6 119.6 120.2 0.3 0.3 0.6 0.3 557.6 556.8 339.3 339.1 888.0 887.2 998.5 999.0 778.9 779.0 10.2 11.1
  117.6 118.3 228.9 229.2 668.4 669.1 449.2 448.9 0.2 0.5`.trim().split(/\s+/).map(Number);
const NY = NORRIS.filter((_, i) => i % 2 === 0), NX = NORRIS.filter((_, i) => i % 2);
assert.equal(NX.length, 36);
const MICHELSO = `
  299.85 299.74 299.90 300.07 299.93 299.85 299.95 299.98 299.98 299.88 300.00 299.98 299.93 299.65 299.76 299.81
  300.00 300.00 299.96 299.96 299.96 299.94 299.96 299.94 299.88 299.80 299.85 299.88 299.90 299.84 299.83 299.79
  299.81 299.88 299.88 299.83 299.80 299.79 299.76 299.80 299.88 299.88 299.88 299.86 299.72 299.72 299.62 299.86
  299.97 299.95 299.88 299.91 299.85 299.87 299.84 299.84 299.85 299.84 299.84 299.84 299.89 299.81 299.81 299.82
  299.80 299.77 299.76 299.74 299.75 299.76 299.91 299.92 299.89 299.86 299.88 299.72 299.84 299.85 299.85 299.78
  299.89 299.84 299.78 299.81 299.76 299.81 299.79 299.81 299.82 299.85 299.87 299.87 299.81 299.74 299.81 299.94
  299.95 299.80 299.81 299.87`.trim().split(/\s+/).map(Number);
assert.equal(MICHELSO.length, 100);
const SI = `
  196.3052 196.1240 196.1890 196.2569 196.3403 196.3042 196.3825 196.1669 196.3257 196.0422 196.1303 196.2005 196.2889
  196.0343 196.1811 196.2795 196.1748 196.1494 196.1485 195.9885 196.2119 196.1051 196.1850 196.0052 196.2090`.trim().split(/\s+/).map(Number);
const SIRSTV = [0, 1, 2, 3, 4].map((g) => SI.slice(g * 5, g * 5 + 5));
for (const [ad, r] of [['temel', S.regression(NX, NY)], ['motor', E.regression(NX, NY)]]) {
  yakin(`Norris ${ad} sabit`, r.intercept, -0.262323073774029, 10);
  yakin(`Norris ${ad} eğim`, r.slope, 1.00211681802045, 12);
  yakin(`Norris ${ad} R²`, r.r2, 0.999993745883712, 12);
}
yakin('Norris eğimin standart hatası', E.regression(NX, NY).slopeSE, 0.429796848199937e-3, 9);
yakin('Norris artık kareler', E.regression(NX, NY).sse, 26.6173985294224, 9);
yakin('Michelso ortalama', S.summary(MICHELSO).mean, 299.8524, 13);
yakin('Michelso sapma', S.summary(MICHELSO).sd, 0.0790105478190518, 12);
// Sayısal zorluk: baştaki 7-8 hane aynı, fark ondalıkta. Kısa yol formülü (Σx² − n·ort²) burada çöker.
for (const [ad, taban] of [['NumAcc3', 1e6], ['NumAcc4', 1e7]]) {
  const v = [Number((taban + 0.2).toFixed(1)), ...Array.from({ length: 1000 }, (_, i) => Number((taban + (i % 2 ? 0.3 : 0.1)).toFixed(1)))];
  yakin(`${ad} ortalama`, S.summary(v).mean, taban + 0.2, 13);
  yakin(`${ad} sapma`, S.summary(v).sd, 0.1, 8);
}
const a = E.anova(SIRSTV);
yakin('SiRstv F', a.F, 1.18046237440255, 9);
yakin('SiRstv gruplar arası kareler', a.ssb, 5.11462616e-2, 9);
yakin('SiRstv grup içi kareler', a.ssw, 2.1663656e-1, 9);
yakin('SiRstv R²', a.eta2, 0.190999039051129, 9);
console.log(`PASS: NIST onaylı 4 veri kümesi türünde ${n} değer`);
