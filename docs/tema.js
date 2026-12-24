/* Tema: seçim yapılmadıysa ("Otomatik") bilgisayarın tercihi uygulanır ve tercih değişince ekran da değişir.
   <head> içinde yüklenir: gövde boyanmadan tema bilinsin, koyu kullanan önce beyaz ekran görmesin (KIS-04). */
(function (g) {
  'use strict';
  var KEY = 'kesit-stat-theme', kok = document.documentElement, mq = g.matchMedia ? g.matchMedia('(prefers-color-scheme: dark)') : null, bellek = 'auto';
  function secim() { try { var t = localStorage.getItem(KEY); return t === 'light' || t === 'dark' ? t : 'auto'; } catch (e) { return bellek; } }
  function uygula(s) { kok.dataset.theme = s === 'auto' ? (mq && mq.matches ? 'dark' : 'light') : s; }
  function sec(s) {
    bellek = s === 'light' || s === 'dark' ? s : 'auto';
    try { if (bellek === 'auto') localStorage.removeItem(KEY); else localStorage.setItem(KEY, bellek); } catch (e) { /* depo kapalı: seçim bu sayfa açık kaldıkça geçerli */ }
    uygula(bellek);
  }
  uygula(secim());
  if (mq && mq.addEventListener) mq.addEventListener('change', function () { if (secim() === 'auto' && bellek === 'auto') uygula('auto'); });
  g.KESIT_TEMA = { secim: secim, sec: sec };
})(window);
