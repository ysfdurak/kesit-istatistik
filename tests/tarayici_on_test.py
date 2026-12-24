"""Tarayıcı ön test denetimi (ön test 18 Aralık 2026): iki sekme ve telefonda atölye taşması. Çalıştırma: python3 tests/tarayici_on_test.py
Aynı tarayıcıda iki sekme açıkken bir sekmenin kaydı öbüründe verilen cevapları silmemeli. Eskiden her bölüm (ana ilerleme
kesit-stat-v1, ders görevleri kesit-istatistik-v10) açılışta okuduğunu bellekte tutup tamamını yazıyordu: son yazan kazanıyordu.
Tur 2 (19 Aralık 2026): cevabı 1000'den büyük görevde Türkçe binlikle yazılan "1.228" (cevap 1228) reddediliyordu.
Playwright Chromium ister."""
import functools, http.server, json, os, sys, threading
from playwright.sync_api import sync_playwright

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class Sessiz(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def main():
    srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Sessiz, directory=KOK))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    adres = f'http://127.0.0.1:{srv.server_address[1]}/docs/'
    hatalar, sorun = [], []
    with sync_playwright() as p:
        tarayici = p.chromium.launch()
        ctx = tarayici.new_context(service_workers='block')
        b = ctx.new_page(); b.on('pageerror', lambda e: hatalar.append(str(e)))
        b.goto(adres + '#lesson/s26'); b.wait_for_selector('#v10-in-s26-v2', timeout=60000)
        a = ctx.new_page(); a.on('pageerror', lambda e: hatalar.append(str(e)))
        a.goto(adres); a.wait_for_timeout(1500)
        # A sekmesi: bir ders görevi ve bir ders cevabı (uygulamanın kendi kayıt biçimiyle)
        a.evaluate("""() => {
          const v = JSON.parse(localStorage.getItem('kesit-istatistik-v10') || '{}'); v['s59-v1'] = {a: 1, ok: true, v: '1', t: 1};
          localStorage.setItem('kesit-istatistik-v10', JSON.stringify(v));
          const s = JSON.parse(localStorage.getItem('kesit-stat-v1') || 'null') || {version: 1, role: 'analist', answers: {}, read: [], last: 's01'};
          s.answers['s01-0'] = true; localStorage.setItem('kesit-stat-v1', JSON.stringify(s)); }""")
        b.wait_for_timeout(500)
        # B sekmesi (A'nın yazdığını okumamış) kendi görevini çözer ve rolünü değiştirir: iki bölüm de kaydeder.
        b.fill('#v10-in-s26-v2', '0,0720'); b.locator('[data-v10="denetle"][data-id="s26-v2"]').click(); b.wait_for_timeout(300)
        b.evaluate("""() => { const s = document.querySelector('#side-role'); if (s) { s.value = [...s.options].map(o => o.value).find(v => v !== s.value) || s.value; s.dispatchEvent(new Event('change', {bubbles: true})); } }""")
        b.wait_for_timeout(500)
        v10 = json.loads(a.evaluate("() => localStorage.getItem('kesit-istatistik-v10')") or '{}')
        # Telefonda (390 px) atölye sayfaları yana taşmamalı (eskiden 34 atölyenin hepsi 554 px'e çıkıyordu)
        t = ctx.new_page(); t.set_viewport_size({'width': 390, 'height': 844}); t.goto(adres + '#lab'); t.wait_for_timeout(1500)
        atolyeler = t.evaluate("() => [...new Set([...document.querySelectorAll('a[href^=\"#lab/\"]')].map(a => a.getAttribute('href')))]")
        tasan = []
        for h in atolyeler:
            t.goto(adres + h); t.wait_for_timeout(400)
            g = t.evaluate('() => document.documentElement.scrollWidth')
            if g > 392: tasan.append(f'{h} ({g} px)')
        if not atolyeler: sorun.append('atölye listesi boş: test yanlış ekranda')
        if tasan: sorun.append(f'telefonda yana taşan atölye {len(tasan)}/{len(atolyeler)}: ' + ', '.join(tasan[:4]))
        ana = json.loads(a.evaluate("() => localStorage.getItem('kesit-stat-v1')") or '{}')
        # Tur 2: binlik ayraçlı Türkçe yazım (s20-v3, cevap 1228) kabul edilmeli; yanlış değer reddedilmeli
        c = ctx.new_page(); c.on('pageerror', lambda e: hatalar.append(str(e)))
        c.goto(adres + '#lesson/s20'); c.wait_for_selector('#v10-in-s20-v3', timeout=60000)
        def dene(deger):
            c.fill('#v10-in-s20-v3', deger); c.click('[data-v10="denetle"][data-id="s20-v3"]'); c.wait_for_timeout(300)
            return c.inner_text('[data-v10-id="s20-v3"] .feedback')
        if 'Doğru' not in dene('1.228'):
            sorun.append('binlik ayraçlı 1.228 (cevap 1228) reddedildi')
        if 'Doğru' in dene('1.300') or 'Doğru' in dene('12.28'):
            sorun.append('yanlış değer kabul edildi (1.300 ya da 12.28)')
        # Sürüm rozeti (KIS-06): aynı uygulama bir yerde "V9", bir yerde "V10" yazıyordu; öğrenciye sürüm kodu gösterilmez
        r = ctx.new_page(); r.on('pageerror', lambda e: hatalar.append(str(e)))
        for sayfa in ('home', 'path', 'library', 'lab', 'data', 'practice', 'mistakes', 'interview', 'placement', 'review', 'quality', 'curriculum', 'explore', 'progress', 'sources', 'lesson/s05'):
            r.goto(adres + '#' + sayfa); r.wait_for_timeout(350)
            rozet = r.evaluate(r"() => (document.body.innerText.match(/(?<![’'\w])V([5-9]|1\d)(?!\w)/) || [])[0]")
            if rozet: sorun.append(f'#{sayfa}: ekranda sürüm kodu "{rozet}"')
        # Dolu depo (denetim, 23 Aralık 2026): kaydedilemeyen ilerleme sessiz kalmaz; dolgu 1 bayta kadar doldurur
        dol = """()=>{localStorage.removeItem('dolgu');let s='',n=1<<20;while(n>=1){try{localStorage.setItem('dolgu',s+'x'.repeat(n));s+='x'.repeat(n)}catch{n>>=1}}}"""
        z = tarayici.new_context(service_workers='block').new_page(); z.on('pageerror', lambda e: hatalar.append(str(e)))
        z.goto(adres + '#lesson/s01'); z.wait_for_selector('#v10-in-s01-v1', timeout=60000); z.evaluate(dol)
        z.fill('#v10-in-s01-v1', str(z.evaluate("KESIT_DERS_ALISTIRMA.dersler.s01[0].cevap"))); z.click('[data-v10="denetle"][data-id="s01-v1"]'); z.wait_for_timeout(300)
        if 'kaydedilemedi' not in z.inner_text('#toast'):
            sorun.append('dolu depo: ders görevi "Doğru" deyip kaydetmiyor, uyarı yok')
        tarayici.close()
    srv.shutdown()
    if 's59-v1' not in v10: sorun.append("ders görevi: A sekmesinde çözülen s59-v1 silindi")
    if not (v10.get('s26-v2') or {}).get('ok'): sorun.append('ders görevi: B sekmesinin kendi çözümü kaydedilmedi')
    if not (ana.get('answers') or {}).get('s01-0'): sorun.append("ana ilerleme: A sekmesindeki s01-0 cevabı silindi")
    if hatalar: sorun.append('sayfa hatası: ' + hatalar[0][:200])
    if sorun:
        print('TARAYICI ÖN TEST: KIRMIZI\n- ' + '\n- '.join(sorun)); sys.exit(1)
    print('TARAYICI ÖN TEST: TEMİZ (iki sekmede ilerleme korunuyor, atölyeler telefonda taşmıyor)')


if __name__ == '__main__':
    main()
