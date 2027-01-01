"""Vaka notları: iki sekme ve ilerleme yedeği (ileri hoyrat bulguları, 1 Ocak 2027). Çalıştırma: python3 tests/iki_sekme_test.py · Playwright Chromium ister.
1) Ders vaka notu, rol ve Kesit vakası notu: öbür sekmede yalnız başka bir şey yapılınca eski metne dönmez.  2) İş vakası karar notu da öyle.
3) Ders notu, rol ve Kesit vakası notunda eski yedek yenisini ezmez, yedekteki daha yenisi alınır. İş vakası karar notu yedek dosyasına girer, boş cihaza yüklenir; cihazdaki daha yeni not eski yedekle ezilmez.  4) Zamansız eski kayıt ve eski yedek okunur."""
import functools, http.server, json, os, sys, threading
from playwright.sync_api import sync_playwright

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/docs'
ANA, IS, V9 = 'kesit-stat-v1', 'kesit-stat-business-v6', 'kesit-stat-v9'


class Sessiz(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def main():
    srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Sessiz, directory=KOK))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    U = f'http://127.0.0.1:{srv.server_address[1]}/'
    sorun, hatalar = [], []

    def bekle(ad, cikan, beklenen):
        if cikan != beklenen: sorun.append(f'{ad}: beklenen {beklenen!r}, çıkan {cikan!r}')

    with sync_playwright() as p:
        t = p.chromium.launch()

        def ac(c, h):
            s = c.new_page(); s.on('pageerror', lambda e: hatalar.append(str(e))); s.goto(U + h, wait_until='domcontentloaded'); s.wait_for_selector('#main h1'); s.wait_for_timeout(500); return s
        ortam = lambda: t.new_context(service_workers='block', accept_downloads=True)
        oku = lambda s, k: json.loads(s.evaluate('k => localStorage.getItem(k)', k) or '{}')
        git = lambda s, h: (s.evaluate('h => { location.hash = h; }', h), s.wait_for_timeout(500))

        def not_yaz(s, v): s.fill('#case-note', v); s.click('[data-action=save-case]'); s.wait_for_timeout(250)

        def is_yaz(s, v): s.fill('#business-note', v); s.click('#business-save'); s.wait_for_timeout(250)

        # 1) Ders notu ve rol
        c = ortam(); a = ac(c, '#lesson/s05'); a.evaluate("() => document.querySelector('[data-tab=case]').click()"); a.wait_for_selector('#case-note')
        not_yaz(a, 'ESKI not'); b = ac(c, '#lesson/s06'); not_yaz(a, 'YENI uzun not')
        roller = b.evaluate("() => [...document.querySelector('#side-role').options].map(o => o.value)"); b.select_option('#side-role', roller[2]); b.wait_for_timeout(300)
        y = oku(a, ANA); bekle('ders notu, öbür sekme rol değiştirince', y['notes'].get('s05'), 'YENI uzun not'); bekle('rol', y['role'], roller[2])
        not_yaz(a, 'SON not'); y = oku(a, ANA); bekle('rol, öbür sekme not yazınca', (y['role'], y['notes']['s05']), (roller[2], 'SON not'))
        # Kesit vakası notu (ayrı anahtar) ve mülakat işaretinin kaldırılması
        vaka = a.evaluate('() => KesitV9.cases[0].id'); git(a, '#data/' + vaka); alan = '[data-case-note]'
        a.fill(alan, 'v9 ESKI'); a.locator(alan).blur(); a.wait_for_timeout(250); git(b, '#interview'); a.fill(alan, 'v9 YENI'); a.locator(alan).blur(); a.wait_for_timeout(250)
        b.evaluate("() => { const x = document.querySelector('[data-iq]'); x.click(); }"); b.wait_for_timeout(250); y = oku(a, V9)
        bekle('Kesit vakası notu', y['cases'].get(vaka + ':note'), 'v9 YENI'); bekle('mülakat işareti', list(y['interview'].values()), [True])
        b.evaluate("() => { const x = document.querySelector('[data-iq]'); x.click(); }"); b.wait_for_timeout(250); a.fill(alan, 'v9 SON'); a.locator(alan).blur(); a.wait_for_timeout(250)
        bekle('kaldırılan mülakat işareti geri gelmez', list(oku(a, V9)['interview'].values()), [False])
        # 2) İş vakası notu
        kimlik = a.evaluate('() => Object.keys(BusinessCases.DATA).slice(0, 2)'); git(a, '#business/' + kimlik[0]); is_yaz(a, 'karar ESKI'); git(b, '#business/' + kimlik[1])
        is_yaz(a, 'karar YENI'); is_yaz(b, 'öbür vaka'); y = oku(a, IS)['notes']; bekle('iş vakası notları', (y[kimlik[0]]['text'], y[kimlik[1]]['text']), ('karar YENI', 'öbür vaka'))
        # 3) Yedek: dosyada var, boş cihaza yüklenir, sayfada görünür
        git(a, '#progress')
        with a.expect_download() as d: a.click('[data-action=export-progress]')
        yedek = json.load(open(d.value.path(), encoding='utf-8')); bekle('yedekte karar notu', (yedek.get('business') or {}).get('notes', {}).get(kimlik[0], {}).get('text'), 'karar YENI')
        yukle = lambda s, v: (s.set_input_files('#import-progress', {'name': 'y.json', 'mimeType': 'application/json', 'buffer': json.dumps(v).encode()}), s.wait_for_timeout(600))
        n = ac(ortam(), '#progress'); yukle(n, yedek); git(n, '#business/' + kimlik[0]); bekle('yeni cihazda karar notu', n.input_value('#business-note'), 'karar YENI')
        is_yaz(n, 'yeni cihazda düzeltildi'); git(n, '#progress'); yukle(n, yedek); bekle('eski yedek yeni notu ezmez', oku(n, IS)['notes'][kimlik[0]]['text'], 'yeni cihazda düzeltildi')
        # Ders notu, rol ve Kesit vakası notu: eski yedek yenisini ezmez, yedekteki daha yenisi alınır, zamansız yedek yalnız eksik olanı ekler
        c2 = ortam(); m = ac(c2, '#lesson/s05'); m.evaluate("() => document.querySelector('[data-tab=case]').click()"); m.wait_for_selector('#case-note'); not_yaz(m, 'ilk not')
        m.select_option('#side-role', roller[1]); m.wait_for_timeout(300); git(m, '#data/' + vaka); m.fill(alan, 'vaka ilk'); m.locator(alan).blur(); m.wait_for_timeout(250)
        al = lambda s: (git(s, '#progress'), json.loads(s.evaluate("() => JSON.stringify({ ...JSON.parse(localStorage.getItem('kesit-stat-v1')), v9: KesitV9.exportState(), business: BusinessCases.exportNotes() })")))[1]
        durum = lambda s: (oku(s, ANA)['notes'].get('s05'), oku(s, ANA)['role'], oku(s, V9)['cases'].get(vaka + ':note'))
        eski = al(m); o2 = ac(ortam(), '#progress'); yukle(o2, eski); bekle('boş cihaza yükleme', durum(o2), ('ilk not', roller[1], 'vaka ilk'))
        git(m, '#lesson/s05'); m.evaluate("() => document.querySelector('[data-tab=case]')?.click()"); m.wait_for_selector('#case-note'); not_yaz(m, 'SONRAKI not'); m.select_option('#side-role', roller[2]); m.wait_for_timeout(300)
        git(m, '#data/' + vaka); m.fill(alan, 'vaka SONRAKI'); m.locator(alan).blur(); m.wait_for_timeout(250); yeni = al(m); son = ('SONRAKI not', roller[2], 'vaka SONRAKI')
        yukle(m, eski); bekle('eski yedek notu ve rolü ezmez', durum(m), son)
        yukle(o2, yeni); bekle('yedekteki daha yeni not ve rol alınır', durum(o2), son); o2.reload(); o2.wait_for_selector('#main h1'); bekle('yenilemeden sonra', durum(o2), son)
        zamansiz = {k: v for k, v in eski.items() if k != 'nz'}; zamansiz['notes'] = dict(eski['notes'], s06='yalnız yedekte'); zamansiz['v9'] = {k: v for k, v in eski['v9'].items() if k != 'z'}
        yukle(m, zamansiz); bekle('zamansız yedek ezmez', durum(m), son); bekle('zamansız yedek eksik notu ekler', oku(m, ANA)['notes'].get('s06'), 'yalnız yedekte')
        # 4) Eski yedek (business alanı yok) ve bozuk alanlı yedek: öteki ilerleme yüklenir, notlara dokunulmaz
        yukle(n, {k: v for k, v in yedek.items() if k != 'business'}); yukle(n, dict(yedek, business={'version': 1, 'notes': {kimlik[1]: {'text': 5}, 'yok': {'text': 'x', 'scenario': 'default', 'prediction': ''}}}))
        bekle('eski ve bozuk yedekten sonra notlar', sorted((k, v['text']) for k, v in oku(n, IS)['notes'].items()), sorted([(kimlik[0], 'yeni cihazda düzeltildi'), (kimlik[1], 'öbür vaka')]))
        e = ortam(); s = e.new_page(); s.goto(U + 'favicon.svg'); s.evaluate("([a, b, k]) => { localStorage.setItem(a, JSON.stringify({ version: 1, role: 'analist', answers: {}, read: [], last: 's05', notes: { s05: 'zamansız not' } })); localStorage.setItem(b, JSON.stringify({ version: 1, notes: { [k]: { text: 'zamansız karar', scenario: 'default', prediction: '' } } })); }", [ANA, IS, kimlik[0]])
        s.goto(U + '#business/' + kimlik[0]); s.wait_for_selector('#business-note'); bekle('zamansız eski karar notu', s.input_value('#business-note'), 'zamansız karar'); is_yaz(s, 'yenisi'); bekle('zamansız ders notu durur', oku(s, ANA)['notes']['s05'], 'zamansız not')
        t.close()
    srv.shutdown()
    if hatalar: sorun.append('sayfa hatası: ' + hatalar[0][:200])
    if sorun:
        print('İKİ SEKME VE NOT TESTİ: KIRMIZI\n- ' + '\n- '.join(sorun)); sys.exit(1)
    print('İKİ SEKME VE NOT TESTİ: TEMİZ (ders notu, rol, Kesit vakası, iş vakası, yedek, eski kayıt)')


if __name__ == '__main__':
    main()
