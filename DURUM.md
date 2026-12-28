# Durum

Bu tablo projenin şu anki gerçek durumudur; ayrıntı `docs/` altındaki proje rehberindedir.
Her sürümde ya da doğrulamada güncellenir; `tools/durum-kontrol.mjs` CI'da tutarlılığını denetler (şablon: ysfdurak.com/sablonlar/durum).

| Alan | Değer |
|---|---|
| **Sürüm** | sürüm numarası yok, yayın tarihleri sürüm notlarında / commit geçmişinde |
| **Son doğrulama** | 2026-12-28 · NIST onaylı veri kümeleri (StRD: Norris, Michelso, NumAcc3-4, SiRstv) 18 değerde aynı (`tests/nist-strd.cjs`, CI) · önceki: 2026-12-24 · Tekrar bölümü, ortak kayıt parçası, 30 günlük yedek hatırlatması; önceki sürümün dolu kaydı ve yedeği eksiksiz açılıyor (`tests/kayit_test.py`) · önceki: 2026-12-24 · temel 12 derste görev paneli isteğe bağlı ve kapalı, tema bilgisayarın tercihine uyuyor (Otomatik), koyu temada görev paneli okunuyor, telefonda üst çubukta uygulama adı; doğrulama betikleri ve tarayıcı ön testi yerelde geçti · önceki: 2026-12-24 · ekranda sürüm kodu (V9) yok, belgedeki sayılar içerikten denetleniyor (363 görev), proje dokümanı `docs/PROJE.md`; bütün doğrulama betikleri ve tarayıcı ön testi yerelde geçti · önceki: 2026-12-24 · ortak gezinme: “‹ Kesit”, her derste Önceki/Sonraki, kaldığın ders ana sayfa kartında; beş uygulama ve ana sayfa telefonda uçtan uca denendi (ysfdurak.github.io `tests/gezinme`) · önceki: 2026-12-23 · yedinci tur: 60 iki şıklı ve 13 üç şıklı soru dört makul şıkla yeniden yazıldı (önceki kayıttaki “her soruda dört şık” bunları görmüyordu, test iki şıklıları saymadan geçiyordu); vaka üreticisi yayındaki metinle eşitlendi · önceki: 2026-12-23 · altıncı tur: doğru şıkkın yeri artık tahmin edilemiyor (basit kaydırma C, B, A diye dönüyordu), her soruda dört makul şık; konuyu bilmeyen çözücü %44 → %32, uygulama soruları %37 → %29 (şans %33 → %25) · önceki: 2026-12-23 · uygulama sorularında uzunluk ipucu giderildi: %50 → %37 (şans %33); ölçüm artık 11 karışımın ortalaması · önceki: 2026-12-22 · ikinci tur, 28 şık: konuyu bilmeyen çözücü %51 → %46 (şans %33) · önceki: şıklar bilmeden çözülemesin: 131 sorunun şıkları yeniden yazıldı; konuyu bilmeyen çözücü %82 → %51 (şans %33), `tests/soru-denetimi.cjs` CI’da · önceki: 2026-12-15 · yeni adrese geçiş: yönlendirme, ilerleme aktarımı ve çevrimdışı açılış Chrome'da denendi · önceki: 2026-12-08 · uygulama CSP'sinde satır içi betik 'unsafe-inline' yerine SHA-256 özetiyle izinli (tools/csp-ozet.mjs, CI denetler); 12 ekran tarayıcıda konsol hatasız · önceki: 2026-12-01 · GitHub proje denetim kaydı (GH-001…038) gözden geçirmesi, CI yeşil |
| **Test** | `verify.cjs`, `verify-engine.cjs`, `verify-vaka.cjs` |
| **Demo** | https://kesit.ysfdurak.com/istatistik/ |
| **Yayın** | Cloudflare Workers (`wrangler.jsonc`), `main` dalından otomatik. GitHub Pages açık kalır: eski adresten yönlendirme ve ilerleme aktarımı (`tasima.js`) oradan çalışır |
| **Bilinen sınır** | Yöntem anlatımları istatistik uzmanınca incelenmedi. |
| **Sonraki adım** | Uzman incelemesi (kullanıcı). |

Commit bilgisi bilerek bu tabloda yok: belge kendi commit'ini yazamaz; doğrulanan commit, CI çalıştırmasının özetinde görünür.
