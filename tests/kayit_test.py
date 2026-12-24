"""Kayıt ve tekrar (KGH-01, KGH-05, KIS-03). Çalıştırma: python3 tests/kayit_test.py · Playwright Chromium ister.
Fikstür tests/veri/eski-kayit.json ortak kayıt parçasından önceki sürümün kendi ekranıyla üretildi: 250 cevap, 60 okundu, notlar,
ders görevleri ve ayrı anahtarlardaki kayıtlar. Yeni sürüm bu kaydı ve yedeği eksiksiz okumalı."""
import functools, http.server, json, os, sys, threading
from playwright.sync_api import sync_playwright

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/docs'
ESKI = json.load(open(os.path.dirname(KOK) + '/tests/veri/eski-kayit.json', encoding='utf-8'))
ANA = 'kesit-stat-v1'


class Sessiz(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def main():
    srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Sessiz, directory=KOK))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    adres = f'http://127.0.0.1:{srv.server_address[1]}/'
    hatalar, sorun = [], []
    eski = {k: json.loads(v) for k, v in ESKI['kayit'].items()}

    def ayni(yeni, ad):
        for k in ('answers', 'notes', 'role', 'version'):
            if yeni[ANA].get(k) != eski[ANA][k]: sorun.append(f'{ad}: {k} değişti')
        if sorted(yeni[ANA]['read']) != sorted(eski[ANA]['read']): sorun.append(f'{ad}: okundu listesi değişti')
        if yeni.get('kesit-stat-v9', {}).get('interview') != eski['kesit-stat-v9']['interview']: sorun.append(f'{ad}: mülakat kaydı değişti')
        if {k: v['ok'] for k, v in yeni.get('kesit-istatistik-v10', {}).items()} != {k: v['ok'] for k, v in eski['kesit-istatistik-v10'].items()}: sorun.append(f'{ad}: ders görevleri değişti')

    with sync_playwright() as p:
        tarayici = p.chromium.launch()

        def sayfa(kayit=None, ek='', adresek=''):
            c = tarayici.new_context(service_workers='block')
            if ek: c.add_init_script(ek)
            s = c.new_page(); s.on('pageerror', lambda e: hatalar.append(str(e)))
            s.goto(adres + 'favicon.svg')
            s.evaluate('(k) => { for (const a in k) localStorage.setItem(a, k[a]); }', kayit or {})
            s.goto(adres + adresek); s.wait_for_timeout(900)
            return s
        oku = lambda s: {k: json.loads(v) for k, v in s.evaluate("Object.fromEntries(Object.keys(localStorage).filter(k => k !== 'kesit-stat-theme').map(k => [k, localStorage.getItem(k)]))").items()}

        # 1) Eski kayıtla açılış, üstüne yeni kayıt
        s = sayfa(ESKI['kayit'], adresek='#lesson/s95'); y = oku(s); ayni(y, 'eski kayıt')
        if len(y[ANA].get('rv') or {}) != len(eski[ANA]['answers']): sorun.append('eski kayıt: çözülmüş her soru tekrar sırasında değil')
        gunler = [r['d'] for r in (y[ANA].get('rv') or {'x': {'d': ''}}).values()]
        if max(gunler.count(g) for g in gunler) > 10: sorun.append('eski kayıt: tekrarlar aynı güne yığıldı')
        # 2) Eski yedek boş cihaza
        s = sayfa(adresek='#progress'); s.set_input_files('#import-progress', {'name': 'y.json', 'mimeType': 'application/json', 'buffer': json.dumps(ESKI['yedek']).encode()}); s.wait_for_timeout(800)
        ayni(oku(s), 'eski yedek')
        # 3) Tekrar: bugün bekleyen gelir, yanlış yarına döner, ders cevapları değişmez; yedek hatırlatması
        k = dict(ESKI['kayit']); o = json.loads(k[ANA]); o['rv'] = {'s01-1': {'b': 0, 'd': '2026-01-01'}, 's02-1': {'b': 1, 'd': '2026-01-02'}}; k[ANA] = json.dumps(o); k['kesit.yedek.istatistik'] = json.dumps({'ilk': 1700000000000})
        s = sayfa(k, adresek='#tekrar')
        if 'yedeği yok' not in (s.inner_text('#kesit-yedek') if s.locator('#kesit-yedek').count() else ''): sorun.append('30 gündür yedek yok, hatırlatma çıkmıyor')
        if not s.locator('text=Tekrara başla (2)').count(): sorun.append('bugün bekleyen iki tekrar görünmüyor: ' + s.inner_text('#main')[:120])
        else:
            s.click('text=Tekrara başla (2)'); s.wait_for_timeout(500)
            dogru = s.evaluate("optionsFor(C.lessons[0], 1).findIndex(x => x.correct)")
            s.check(f'input[name=choice][value="{(dogru + 1) % 4}"]'); s.click('#main button[type=submit]'); s.wait_for_timeout(300); r = oku(s)[ANA]['rv']['s01-1']
            if r['b'] != 0 or r['d'] <= '2026-01-01' or 'yarın' not in s.inner_text('.tekrar-sonuc'): sorun.append(f'yanlış cevap yarına dönmedi: {r}')
            s.check(f'input[name=choice][value="{dogru}"]'); s.click('#main button[type=submit]'); s.wait_for_timeout(300)
            if oku(s)[ANA]['rv']['s01-1']['b'] != 0: sorun.append('yanlıştan sonra doğru yapınca aralık uzadı')
            s.click('text=Sonraki tekrar (1 kaldı)'); s.wait_for_timeout(400); dogru = s.evaluate("optionsFor(C.lessons[1], 1).findIndex(x => x.correct)")
            s.check(f'input[name=choice][value="{dogru}"]'); s.click('#main button[type=submit]'); s.wait_for_timeout(300)
            if oku(s)[ANA]['rv']['s02-1']['b'] != 2 or '7 gün' not in s.inner_text('.tekrar-sonuc'): sorun.append('doğru cevap sonraki aralığa geçmedi: ' + str(oku(s)[ANA]['rv']['s02-1']))
            if oku(s)[ANA]['answers'] != eski[ANA]['answers']: sorun.append('tekrar ders cevaplarını değiştirdi')
        with s.expect_download() as inen: s.click('#kesit-yedek >> text=Yedeği indir')
        y = json.load(open(inen.value.path(), encoding='utf-8'))
        if y['answers'] != eski[ANA]['answers'] or not y.get('v9') or not y.get('rv'): sorun.append('hatırlatmadan indirilen yedek eksik')
        # 4) Kaydedilemeyen ilerleme: söylenir, yer açılınca aynı oturumda yeniden kaydedilir (eskiden sayfa yenilenene kadar hiç kaydetmiyordu)
        s = sayfa(ESKI['kayit'], adresek='#lesson/s95')
        s.evaluate("() => { window.__koy = Storage.prototype.setItem; Storage.prototype.setItem = function () { throw new DOMException('x', 'QuotaExceededError'); }; state.answers['s95-0'] = true; save(); }")
        if 'kaydedilemedi' not in s.inner_text('#toast'): sorun.append('dolu depo: uyarı yok')
        s.evaluate("() => { Storage.prototype.setItem = window.__koy; save(); }")
        if not oku(s)[ANA]['answers'].get('s95-0'): sorun.append('yer açıldıktan sonra kayıt düzelmiyor')
        # 5) Okunamayan kaydın üstüne yazılmaz
        s = sayfa({ANA: '{bozuk'}, adresek='#lesson/s02')
        if s.evaluate(f"localStorage.getItem('{ANA}')") != '{bozuk': sorun.append('okunamayan kaydın üstüne yazıldı')
        # 6) İlk çözüm ertesi güne girer; kalıcı saklama bir kez istenir
        s = sayfa(ek="(() => { const d = navigator.storage; if (!d) return; d.persisted = () => Promise.resolve(false); d.persist = () => { window.__k = (window.__k || 0) + 1; return Promise.resolve(true); }; })()", adresek='#lesson/s01')
        s.evaluate("() => { tab = 'practice'; render(); }"); s.wait_for_timeout(200); d = s.evaluate("optionsFor(C.lessons[0], 1).findIndex(x => x.correct)")
        s.check(f'[data-question="1"] input[value="{d}"]'); s.click('[data-question="1"] button[type=submit]'); s.wait_for_timeout(300)
        if oku(s)[ANA]['rv'].get('s01-1', {}).get('d') != s.evaluate('KESIT_TEKRAR.ekle(KESIT_TEKRAR.gun(), 1)'): sorun.append('çözülen soru yarınki tekrara girmedi')
        if s.evaluate('window.__k') != 1: sorun.append('kalıcı saklama bir kez istenmedi')
        tarayici.close()
    srv.shutdown()
    if hatalar: sorun.append('sayfa hatası: ' + hatalar[0][:200])
    if sorun:
        print('KAYIT TESTİ: KIRMIZI\n- ' + '\n- '.join(sorun)); sys.exit(1)
    print('KAYIT TESTİ: TEMİZ (eski kayıt ve yedek eksiksiz, tekrar kuralı, dolu depo, yedek hatırlatması)')


if __name__ == '__main__':
    main()
