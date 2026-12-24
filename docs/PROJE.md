# Kesit İstatistik · Proje dokümanı

> Bu belge projeye bakıp her şeyi görebilmen, mülakatta yardımsız anlatabilmen ve güvenle değişiklik yapabilmen için yazıldı. Dosya dosya teknik tarif [NASIL.md](../NASIL.md)'dedir; burası **neden**, **içeride gerçekte ne oluyor** ve **hangi karar neye yol açtı** sorularını cevaplar. Ortak altyapı (GitHub, Cloudflare, lisans, güvenlik) diğer Kesit projeleriyle aynıdır.
>
> **Nasıl okunur:** 15 dakikan varsa §1, §2 ve §9. Bir saatin varsa §3–§5'i ekle. Sonra §10'daki soruları kapalı cevapla dene.
>
> Uyarı işaretleri: **⚠ Şöyle daha iyi olur** (öneri, karar değil) · **🧪 Burada bir test daha yapalım** (doğrulanmamış ya da riskli) · **[doğrulanacak]** (kanıtı yok).

## 1. Bir bakışta

| | |
|---|---|
| Ne | Sıfırdan ileri seviyeye Türkçe istatistik eğitimi: 30 modül, 120 ders, Kesit verisiyle 363 görev, 13 vaka, 33 alıştırma türü, 48 mülakat sorusu |
| Kimin için | Veri analisti/BI, veri bilimi, ML, süreç-kalite yolunda ilerleyen; özellikle iş hayatında istatistiği karar için kullanacak kişi |
| Canlı | https://kesit.ysfdurak.com/istatistik/ (uygulama `docs/` altında) |
| Depo | `ysfdurak/kesit-istatistik` (tek dal `main`; kaynak ve yayın aynı yerde) |
| Durum | Yayında; sürüm numarası yok, değişiklikler tarihle izlenir (`DURUM.md`). Gerçek öğrenci pilotu ve bağımsız uzman incelemesi yapılmadı |
| Sunucu | Yok. Cloudflare Workers üzerinde statik yayın (eski adres GitHub Pages'ten yönlenir); ilerleme tarayıcıda (`localStorage`) |

## 2. Sorun ve kararlar (mülakatın asıl konusu)

**Sorun.** İstatistik dersleri ya formül ezberletir ya da oyuncak veriyle (10 sayı) çalışır. İş hayatında karşılaşılan şey ise binlerce satırlık, eksikli, çarpık veridir ve sorulan soru "p kaç" değil "ne karar vereyim"dir.

| Karar | Neden | Sonucu |
|---|---|---|
| Statik site, sunucu yok | Hesap/giriş gerekmiyor; her hesap tarayıcıda yapılabilir | Barındırma ücretsiz, bakım yok; ama ortak skor tablosu, öğretmen paneli yapılamaz (yapılacaksa VPS gerekir) |
| İçerik Python betiklerinden üretilir | Formül ve sonuçların SciPy/statsmodels ile aynı olması gerekiyor | `docs/*.js` veri dosyaları elle düzenlenmez; değişiklik betikte yapılır |
| Kardeş Kesit uygulamalarıyla **aynı veri** | SQL'de sorguladığın tabloyu Power BI'da raporlayıp burada test edersin | Vakalar ve V10 görevleri gerçek boyutlu kurgusal veride; veri değişirse iki betik yeniden çalıştırılır |
| Her derste en az 3 denetlenen görev (s27'de 6) | Önceki sürümde derslerin uygulaması rastgele sayılı üreticilerle sınırlıydı; "gerçek veride yapabiliyor muyum?" sorusu cevapsızdı | 363 görev, aynı kod defterde ve Excel'de |
| Her soruda dört makul şık (22–23 Aralık 2026) | Konuyu bilmeyen biri şıkların uzunluğuna ve kalıbına bakıp doğruyu bulabiliyordu | Kör çözücü ilk ölçümde %82'ydi (şans %33), bugün %35 (şans %25); arada şık sayısı ve ölçüm yöntemi de değişti. `tests/soru-denetimi.cjs` artarsa CI'ı durdurur |
| Temel 12 derste görev paneli kapalı ve "İstersen" diye gelir (24 Aralık 2026) | İlk ders, Python bilmeyen kişiden tablo indirip satır saymasını istiyordu; telefonda yapılamaz. Ana sayfa ise "Python bilmeden tamamlayabilirsin" diyor | Görevler silinmedi: tıklayınca açılır, başlanmış görev varsa açık gelir. Orta ve ileri derslerde panel açık kalır, metni "kendi bilgisayarında hesapla" der |
| Tema varsayılanı bilgisayarın tercihi (`docs/tema.js`, 24 Aralık 2026) | Koyu ekran kullanan kişiye beyaz sayfa açılıyordu; ailenin öteki dört üyesi koyu açılıyordu | Menüde Otomatik / Açık / Koyu. Betik `<head>`'de çalışır: gövde boyanmadan karar verilir, beyaz parlama olmaz |
| Ekranda sürüm kodu yok (24 Aralık 2026) | Bir yerde "V9" yazıyor, dosya adlarında V10 geçiyordu; öğrenciye bir şey söylemiyor | Rozetler kalktı; `v9-`, `v10-` yalnız dosya adında ve kodda kaldı |
| Tek doğruluk kaynağı: görev kodu | Cevap elle yazılırsa kod, defter ve uygulama birbirinden kopar | Cevap = `exec(kod)`; defterdeki kod aynı metin, `assert` aynı cevabı denetler |

## 3. Mimari ve veri akışı

```mermaid
flowchart LR
  V[kesit-python<br/>data/*.csv] --> A[alistirma_v10.py<br/>görev kodlarını çalıştırır]
  A --> J[docs/ders-alistirma.js<br/>363 görev ve cevabı]
  A --> D[docs/defter<br/>120 ders defteri]
  A --> X[docs/excel<br/>30 modül kitabı]
  V --> E[ecosystem_cases_v9.py] --> K[docs/ecosystem-data-v9.js<br/>13 vaka]
  J --> P[v10-alistirma.js<br/>ders paneli]
  K --> Q[v9-app.js<br/>vaka, atölye, mülakat]
  P --> U[app.js · render]
  Q --> U
  U --> L[(localStorage<br/>üç ayrı kayıt)]
```

Üretim bir kez, bizim bilgisayarda yapılır. Ziyaretçinin tarayıcısı yalnız hazır dosyaları okur. Mutfakta pişirip servise tabak göndermek gibi: müşteri ocağı görmez, ama tarif aynı kalır.

**İçeride gerçekte ne oluyor (bir görev denetlenirken):**
1. Kullanıcı `#lesson/s05` açar → `app.js` `render()` dersi çizer → `KesitV9.mount('lesson', ders)` çağrılır.
2. `v10-alistirma.js` bu fonksiyonu yüklenirken sarmıştı: önce V9'un işi (araç köprüsü kutusu), sonra panel ders sütununa, köprünün önüne eklenir.
3. Kullanıcı "37,74" yazar → `sayi()` Türkçe/İngilizce biçimi çözer (0,123 · 1.234,5 · 1,234.5; tek nokta ondalıktır) → `|v − cevap| ≤ tolerans` → sonuç `kesit-istatistik-v10` anahtarına yazılır.
4. İlerleme dosyası indirilirken V9'un `exportState`'i de sarıldığı için V10 kayıtları `v9.v10` altında yedeğe girer; yüklenirken birleştirilir (doğru çözülmüş görev geri "çözülmemiş"e düşmez).

### 3a. Veri modeli: tarayıcıda ne saklanıyor?

Veritabanı yok. Üç küçük kayıt var, hepsi ziyaretçinin kendi tarayıcısında:

| Anahtar | İçinde ne var | Örnek |
|---|---|---|
| `kesit-stat-v1` | Rol, ders cevapları, okunan dersler, son ders, notlar, tekrar sırası (`rv`: kaçıncı aralık, hangi gün) | `{"role":"analist","answers":{"s01-0":true},"last":"s01"}` |
| `kesit-stat-v9` | Atölye sonuçları, bitirilen vakalar, hazır mülakat soruları, seviye testi | `{"placement":{"s":{"temel":5,"orta":3,"ileri":1},"start":"s13"}}` |
| `kesit-istatistik-v10` | Ders görevleri: deneme sayısı, son cevap, doğru mu | `{"s05-v1":{"a":2,"v":"37,74","ok":true}}` |

- **Neden üç kayıt?** Uygulama katman katman büyüdü; her katman kendi kaydını tuttu ki eski ilerleme bozulmasın. Bedeli: yedek alırken üçü elle birleştirilir (`exportState` sarılması bunun için).
- **İki sekme:** Her bölüm yazmadan önce öbür sekmenin kaydını birleştirir. Eskiden son yazan kazanıyor, öbür sekmede çözülen görev siliniyordu (18 Aralık 2026 ön testi).
- **Kim yazıyor?** Üçü de `docs/kesit-kayit.js` ile yazar. Bu dosya beş Kesit'te aynıdır; kaynağı ysfdurak.com deposunda `sablonlar/kesit-cekirdek/`. Beş mağazanın aynı kasayı kullanması gibi: kasa bir yerde onarılır, hepsinde düzelir. `tests/kesit-cekirdek.cjs` kopyanın değişmediğini denetler; kopyayı elle düzeltme, kaynağı düzelt.
- **Depo dolarsa:** Görev "Doğru" görünür ama kaydedilemediği ekranda yazılır. Yer açılınca bir sonraki kayıtta düzelir. Eskiden bir kez yazılamayınca sayfa yenilenene kadar hiçbir şey kaydedilmiyordu.
- **Yedek hatırlatması:** İlerlemesi olan ve 30 gündür yedek almayan kişiye sayfanın üstünde bir şerit çıkar. Tarayıcıdan kalıcı saklama ilk tıklamadan sonra bir kez istenir.

### 3b. Tekrar nasıl çalışır?

Doğru çözülen her ders sorusu 1, 3, 7, 16 ve 35 gün sonra yeniden gelir (`docs/kesit-tekrar.js`, beş Kesit'te aynı kural). Doğru cevap bir sonraki aralığa geçirir, yanlış cevap ertesi güne döndürür. Yalnız ilk deneme sayılır.

- **Neden yalnız yanlışlar değil?** Bugün doğru çözülen soru üç hafta sonra unutulmuş olabilir. Depo sayımı gibi: yalnız eksik çıkan rafı değil, her rafı aralıklı sayarsın.
- **Eski ilerleme:** Daha önce çözülmüş sorular günde 10'ar dağıtılır. Yanlış: 250 sorunun aynı gün gelmesi, kişinin hepsini bırakması.
- **Ders ilerlemesi değişmez:** Tekrarda yanlış yapmak dersin tamamlandı işaretini geri almaz.

## 4. Teknoloji seçimleri

| Seçim | Neden | Elenen alternatif |
|---|---|---|
| Düz HTML/CSS/JS | Derleme yok, Pages'te doğrudan çalışır | React/Vite: 120 statik ders için gereksiz katman |
| Cevaplar önceden hesaplanır, tarayıcıda Python yok | 363 görev için Pyodide (~10 MB) yüklemek ilk açılışı yavaşlatır; görev cevabı sabit | Tarayıcıda Pyodide: Kesit Python'da var, burada değer/maliyet düşük |
| openpyxl ile Excel, formül İngilizce yazılır | Excel formülü dosyada her zaman İngilizce saklanır, Türkçe Excel `EĞER/MUTLAK` olarak gösterir | Formülü Türkçe yazmak: dosya bozulur |
| Excel kitabı **modül başına** | Her ders için kitap 120 dosya × veri sayfaları = çok büyük; modül 4 dersi bir arada verir | Tek dev kitap: 1 milyon satır sınırına ve 100+ MB'a yaklaşır |
| `bk_gunluk.csv` türetildi | 9 MB'lık yolculuk tablosu yerine günlük özet (92 satır) zaman serisi derslerine yeter | Ham yolculuk tablosu: veri paketi 10 kat büyürdü |

## 5. Kod turu

**`alistirma_v10.py`** (kök, 611 satır)
- Üstte veri kopyalama ve `bk_gunluk` türetme. Sonra `HAZIRLIK`: defterin ilk hücresi de olan yükleme kodu. Türetilmiş sütunlar burada: `items.tutar`, `flights.gecikme` (dakika), `lk.sure` (dakika); kısayollar `teslim`, `inen`.
- `G('s21', soru, kod, d, ipucu, tol)`: bir görev. `kod` mutlaka `cevap = …` atar. Örnek:
  ```python
  G('s30', 'Basit regresyon: … Eğim b (1 °C başına yolculuk, 3 basamak)',
    'cevap = smf.ols("yolculuk ~ sicaklik", gunluk).fit().params["sicaklik"]', 3)
  ```
- "hesapla" bölümü cevabı koddan üretir; elle yazılan cevap yoktur:
  ```python
  exec(t['kod'], env)                      # görevin kodu gerçek veride çalışır
  v = env['cevap']                         # kodun bıraktığı değer cevaptır
  if not math.isfinite(v): raise SystemExit(f'Sonlu değil: …')   # boş ya da sonsuz çıkarsa üretim durur
  ```
  Sonlu olmayan sonuç, görevsiz ders ya da 3'ten az görevli ders betiği durdurur.
- Ardından JS, veri zip'i, defterler, Excel kitapları yazılır. `tolerans()` üç çıktıda da aynı kural.

**`docs/v10-alistirma.js`** (~120 satır)
- `panel(id)`: HTML üretir. Soru metninde yalnız `<b>` serbest, gerisi `esc()` ile kaçışlanır (XSS koruması; CSP'ye ek kat).
- `sayi()`: Türkçe ondalık kuralları. **Ders:** ilk sürümde "0.123" binlik ayırıcı sanılıp 123 okunuyordu; `verify-v10.cjs` örnek tablosu yakaladı.
- **Kabul aralığı** tek satırdadır ve defter ile Excel'de de aynıdır:
  ```js
  const tolerans = t => sayim(t) ? 0.5 : Math.max(Math.abs(t.cevap) * 0.005, 0.5 * Math.pow(10, -t.d), t.tol || 0);
  ```
  Sayım sorusunda ("kaç sipariş?") tam doğru istenir. Ötekilerde üç paydan büyüğü alınır: cevabın %0,5'i, istenen son basamağın yarısı, rastgelelik için ek pay.
- "1.228" iki anlama gelir: bin iki yüz yirmi sekiz ya da 1,228. Doğru cevap 1228 ise binlik okuması da kabul edilir ve nasıl okunduğu yazılır.
- Yanlış cevapta iki akıllı ipucu: değer 100 kat büyükse "oran istiyor olabilir", 100 kat küçükse "yüzde istiyor".
- `V9.mount` sarma: app.js'e dokunmadan yeni ekran eklemenin yolu. **Bu yapı neden iyi:** V9 da aynı yöntemle app.js'e bağlanmıştı; V10 V9'u değiştirmez, üstüne katman ekler.

**`docs/v9-app.js`** (339 satır): seviye testi
- 15 soru: her seviyeden 5, var olan derslerin kavram sorularından.
  ```js
  if (s.temel < 4) { start = 's01'; … }
  else if (s.orta < 4) { start = 's13'; … }
  else if (s.ileri < 4) { start = 's33'; … }
  else { start = 's53'; … }
  ```
- Kural basamak gibidir: bir basamakta 5 sorunun 4'ü bilinmeden üst basamağa bakılmaz. İleri soruları şansla tutturan ama temeli eksik olan kişi temelden başlar.

**`verify-v10.cjs`**: yapı (her derste ≥3 görev, benzersiz kimlik, sonlu cevap, defter hücre sayısı, Excel dosyası), betik sırası ve service worker listesi, `sayi()` örnekleri ve her görevde "yuvarlanmış doğru cevap kabul edilir mi, tolerans çok geniş mi".

## 6. Yayın

- `main` dalına birleşen değişikliği Cloudflare Workers yayınlar (`wrangler.jsonc`). Eski GitHub Pages adresi açık kalır; ziyaretçiyi yeni adrese taşır ve ilerlemesini aktarır (`tasima.js`).
- `cloudflare-paket.json` → `disari` listesi yayına gitmeyenleri yazar: testler, üretim betikleri, bu belge.
- Uygulama önce ağdan okur, ağ yoksa son kopyayı açar. `docs/` içinde bir dosya değişince `docs/sw.js` içindeki `CACHE` adı artırılır; yeni dosya `CORE` listesine de yazılır. Excel ve defterler `CORE`'da değildir: ilk indirildiklerinde saklanır, herkese zorla indirilmez.
- Ders okuma sayfaları (`ders/`) arama motorları içindir ve üretilir: `node tools/ders-sayfalari.mjs`. CI, içerikle uyuşmazsa durur.
- **Kurum kurulumu:** `KURULUM.md`; dosyalar kurumun web sunucusuna kopyalanır. Kurum paketinde kullanım ölçümü yoktur.

### 6a. "Şunu değiştirmek istersem" haritası

| İstek | Dosya ve sıra |
|---|---|
| Bir görevin sorusu ya da cevabı | `alistirma_v10.py` → betiği çalıştır → `node verify-v10.cjs` → `node tests/sayilar.cjs` |
| Sık hata, mülakat sorusu | `docs/v9-content.js` → `node verify-v9.cjs` |
| Vaka sonucu | `ecosystem_cases_v9.py` → `node verify-v9.cjs` |
| Yeni alıştırma türü | `docs/v9-app.js` → `GEN` dizisi → `node verify-v9.cjs` (her türü 300 kez üretir) |
| Ders metni | `docs/content.js`'i üreten betik → `node tools/ders-sayfalari.mjs` |
| Şıklar | İlgili içerik dosyası → `node tests/soru-denetimi.cjs` (kör çözücü yükselirse durur) |
| Depo vakası sayfası | Burada değil: `ysfdurak.github.io` › `vaka/depo-kaynak` üreteci |

### 6b. Sorun giderme

| Belirti | Olası neden | Bak / yap |
|---|---|---|
| Yayınladım, eski ekran görünüyor | Service worker önbelleği | `docs/sw.js` → `CACHE` adı arttı mı |
| CI "sitemap.xml adresleri güncel değil" diyor | Ders eklendi, okuma sayfaları üretilmedi | `node tools/ders-sayfalari.mjs` |
| CI "CSP özetleri" adımında duruyor | `index.html` içindeki satır içi betik değişti | `node tools/csp-ozet.mjs docs/index.html` |
| CI "Belgedeki sayılar" adımında duruyor | Görev ya da ders sayısı değişti, README ve bu belge değişmedi | İletideki ifadeyi güncelle |
| Doğru cevap yanlış sayılıyor | Yüzde/oran karışması, sayım sorusunda yuvarlama | Çözümü aç: kabul aralığı orada yazar |
| Defter `FileNotFoundError` veriyor | `kesit/` klasörü defterin yanında değil | `kesit-veri.zip`'i aynı klasöre aç |

## 7. Testler

| Komut | Neyi korur |
|---|---|
| `node verify.cjs` | 120 ders, 34 atölye, 14 iş vakası, 28 sonuç sayfası, 50 kavram grafiği, eski kayıtların açılması |
| `node verify-engine.cjs` | Tarayıcıdaki hesap motoru 39 SciPy referansıyla aynı |
| `node verify-visual.cjs`, `verify-quality.cjs` | Grafiklerin uç ayarları, klavye akışı, geri bildirim |
| `node verify-v9.cjs` | 13 vaka, 33 alıştırma türü × 300 üretim, 32 sık hata, 48 mülakat sorusu |
| `node verify-v10.cjs` | 363 görev, 120 defter, 30 Excel kitabı |
| `node verify-vaka.cjs` | Depo vakası SciPy değerleriyle aynı |
| `node tests/sayilar.cjs` | README, bu belge ve İngilizce turdaki sayılar içerikten sayılanla aynı |
| `node tests/soru-denetimi.cjs` | Şıklar cevabı ele vermiyor |
| `python3 tests/kayit_test.py` | Önceki sürümün dolu kaydı ve yedeği eksiksiz açılıyor, tekrar kuralı, dolu depodan sonra kaydın düzelmesi, yedek hatırlatması |
| `node tests/kesit-cekirdek.cjs` | Ortak kayıt ve tekrar dosyaları kaynakla aynı |
| `python3 tests/tarayici_on_test.py` | İki sekme, dolu depo, binlik ayraç, telefonda taşma, ekranda sürüm kodu yok |

Hepsi 24 Aralık 2026'da yerelde geçti; CI her PR'da yeniden koşar.

**Kör çözücü nedir?** Konuyu bilmeyen birini taklit eden küçük program: en uzun şıkkı seçer, kalıplara bakar, soruyla ortak sözcük arar. Şanstan (%25) çok daha iyi yapıyorsa soru konuyu değil dikkati ölçüyordur. Bugün 193 soruda %35.

### 7a. Ölçülmüş sayılar

| Ne | Sonuç | Kaynak |
|---|---|---|
| Ana sayfanın telefonda açılışı (en büyük içerik) | 13,0 sn → 2,85 sn; Lighthouse 60 → 91 | 5 Aralık 2026, yerel ölçüm (`7ee201d`) |
| Rastgele referans taraması | yaklaşık 4.000 girdi, 8.000 karşılaştırma | `tools/referans-tarama/README.md` |
| Kör çözücü | ilk ölçüm %82 (şans %33), bugün %35 (şans %25) | `DURUM.md` ve `tests/soru-denetimi.cjs` |
| Yük testi | Yapılmadı: hesap tarayıcıda, sunucu yalnız dosya veriyor | — |


V10 örneklem testi (27 Kasım 2026):

| Adım | Beklenen | Gözlenen | Durum |
|---|---|---|---|
| 120 defterin `.py` sürümü veri klasöründe çalıştırıldı | Tüm `assert`ler geçer | 120/120 (ilk denemede 2 defter `math` eksikti, hazırlığa eklendi) | ✓ |
| Modül 6 kitabı: yarı satıra doğru (yuvarlanmış), yarısına yanlış cevap, LibreOffice ile yeniden hesap | Doğru / Tekrar dene sırayla | Beklendiği gibi | ✓ |
| 390 ve 1350 px, `#lesson/s05`: doğru cevap virgülle + Enter, yanlış cevap, çözümü göster | Yeşil, "Tekrar dene", kod açılır; yatay taşma yok, konsol hatası yok | Beklendiği gibi; ilerleme 1/3 | ✓ |
| `#lesson/s120` → Excel bağlantısı `modul-30.xlsx`; tüm indirme adresleri 200 | | | ✓ |

🧪 **Burada bir test daha yapalım:** Excel kitabını gerçek Microsoft Excel'de (Türkçe) aç: formül `EĞER/MUTLAK` olarak görünmeli, Kontrol sütunu hesaplanmalı. LibreOffice ile denendi, Excel ile denenmedi **[doğrulanacak]**.
🧪 Defterleri Jupyter'de (Windows) aç, `kesit/` klasörü yanındayken baştan sona çalıştır **[doğrulanacak]**.

## 8. Bilinen sınırlar ve sonraki adımlar
- **Dört benzer kapı:** menüde Atölye, Kavramı gör, Konu panoları ve Alıştırma atölyesi ayrı duruyor. Tek başlık altında toplama önerisi karar bekliyor (denetim KIS-06).
- Kör çözücü ders, uygulama ve vaka sorularında hâlâ %39; şans %25.
- Cevaplar sabittir: kesit-python verisi değişirse `alistirma_v10.py` yeniden çalıştırılmalı; CI bunu yapmaz.
- Rastgelelik içeren görevler (bootstrap, MCMC, orman, boosting, MLP) tohumla sabitlendi ve ek tolerans aldı; farklı NumPy/scikit-learn sürümünde sonuç kayabilir.
- Bazı görevler sadeleştirme içerir (ör. "regresyon süreksizliği" görevinde gerçek bir kesme kuralı yok, sezgi amaçlı). Soru metni bunu söylüyor.
- Excel dosyaları her üretimde ikilik olarak değişir (zip içi zaman damgası) → gereksiz git farkı. ⚠ **Şöyle daha iyi olur:** zip girişlerini sabit tarihle yeniden yazan küçük bir son adım.
- ⚠ **Şöyle daha iyi olur:** Excel kitapları ~24 MB depoya ekledi. Büyürse GitHub Releases'e taşınabilir, uygulama oradan bağlar.
- ⚠ Paneldeki görevler uzun derslerde sayfanın altında kalıyor; ders içindeki "Alıştırmalar" sekmesine kısayol eklenebilir.

## 9. Mülakat soruları ve cevapları
1. **"Cevapların doğru olduğunu nasıl biliyorsun?"** Cevabı ben yazmadım: her görevin kodu çalıştırılıyor ve sonuç cevap oluyor. Aynı kod defterde `assert` ile tekrar çalışıyor; 120 defter temiz geçti. Kodun kendisinin doğru yöntemi seçtiğini ise ders içeriği ve SciPy referans taraması güvenceye alıyor.
2. **"Tolerans neden göreli %0,5?"** Öğrenci sonucu 2-3 basamakla yazar; mutlak tek bir eşik 0,0012 ile 1228 için aynı anda doğru olamaz. Göreli pay + son basamağın yarısı, yuvarlanmış doğru cevabı her zaman kabul eder (test bunu 363 görevde denetliyor).
3. **"Uygulamaya yeni ekranı app.js'i değiştirmeden nasıl ekledin?"** `KesitV9.mount` fonksiyonunu sardım (decorator mantığı): önce eskisi çalışır, sonra benim panelim eklenir. Yükleme sırası önemli: v10 betiği v9'dan sonra, app.js'ten önce.
4. **"Neden tarayıcıda Python çalıştırmadın?"** Cevaplar değişmiyor; çalıştırma maliyetini (10 MB, birkaç saniye) her ziyaretçiye ödetmek yerine bir kez üretim sırasında ödüyorum. Kodu çalıştırmak isteyen defteri indiriyor.
5. **"Görev yazarken neye dikkat ettin?"** Cevabı 0 ya da tahmin edilebilir olan görevleri ayıkladım (ilk taramada 5 tane çıktı: ADF p ≈ 0, TOST p ≈ 0, mod = 0 …), soruyu istatistiği ya da bir sayıyı soracak biçimde yeniden yazdım.
6. **"Excel'de kontrolü nasıl yaptın, cevap dosyada görünmüyor mu?"** Görünüyor: formülün içinde. Bu bir sınav değil öğrenme aracı; amaç öğrencinin kendini denetlemesi. Sınav olsaydı cevap dosyaya konmazdı.

**Zor sorular**

7. **"Kodu yapay zekâ yazdıysa sen ne yaptın?"** Hedef kitleyi, kapsamı ve ürün kararlarını ben belirledim; kod ve içerik Claude ile yazıldı (README'de açıkça yazıyor). Benim işim doğru soruyu sormak ve sonucu denetletmekti: aynı verinin kardeş uygulamalarda kullanılması, cevabın koddan üretilmesi gibi seçimlerin nedenini anlatabilirim.
8. **"İçeriğin doğru olduğunu bir istatistikçi onayladı mı?"** Hayır. Hesaplar SciPy ve statsmodels ile karşılaştırıldı, ama yöntem anlatımını uzman incelemedi. Bunu README'de ve `DURUM.md`'de sınır olarak yazıyoruz.
9. **"Bugün baştan yapsan neyi değiştirirdin?"** İki şeyi. Tarayıcıdaki üç ayrı kaydı tek kayıtta toplardım. Sayıları belgeye elle yazmazdım: README iki haftadan uzun süre 360 dedi, içerikte 363 görev vardı. Artık test sayıyor.
10. **"1000 kişi aynı anda girerse?"** Hesap her ziyaretçinin kendi tarayıcısında. Sunucu yalnız dosya verir; bunu Cloudflare yapar. Kullanıcı hesabı ya da ortak sıralama eklenseydi sunucu, veritabanı ve yük testi gerekirdi.

## 10. Kendini test et
<details><summary>Bir görevin cevabını değiştirmek istiyorum. Hangi dosyayı düzenlerim?</summary>`alistirma_v10.py` içindeki görevin `kod`unu; sonra betiği çalıştır. `ders-alistirma.js` elle düzenlenmez.</details>
<details><summary>Yeni bir dosyayı docs/'a ekledim, eski ziyaretçi görmüyor. Neden?</summary>Service worker önbelleği. `sw.js` içinde `CACHE` adını artır, dosyayı `CORE`'a ekle.</details>
<details><summary>"0.123" yazan öğrenci neden yanlış sayılıyordu?</summary>Binlik ayırıcı kuralı tek noktayı da yakalıyordu. Artık binlik için ya iki grup (1.234.567) ya da virgüllü ondalık (1.234,5) gerekiyor.</details>
<details><summary>Excel kitabı numarası ile `l.module` neden farklı?</summary>`content.js`'te modül 0'dan başlar, ekranda +1 gösterilir; dosya adı ekrandaki numarayı kullanır.</details>

## 11. Elle yapılacak alıştırma
1. `alistirma_v10.py`'de `s05` görevlerinden birinin altına kendi görevini ekle: "Teslim süresinin 75. yüzdeliği (dakika, 2 basamak)" → `cevap = teslim.sure.quantile(.75)`.
2. `python alistirma_v10.py ../kesit-python/data` ve `node verify-v10.cjs` çalıştır.
3. `python3 -m http.server 8000 --directory docs` ile aç, `#lesson/s05`'te 4. görevi çöz.

**5 dakikalık demo akışı:** ana sayfa → bir öğrenme yolu → ders 30 (regresyon) → "Kesit verisiyle hesapla": eğimi yanlış yaz, ipucu, doğru yaz → çözümü göster (kod) → defteri indir → Excel kitabını göster (Kontrol sütunu) → "aynı veri Kesit SQL'de de var" diye ekosistem menüsü.

**Bozarak öğren:** Yerel kopyada `README.md`'deki 363'ü 360 yap, `node tests/sayilar.cjs` çalıştır. Test, hangi dosyada hangi ifadenin beklendiğini yazmalı. Sonra geri al.

## 11a. Kavram sözlüğü

| Terim | Sade anlamı |
|---|---|
| p değeri | "Aslında fark olmasaydı, bu kadar ya da daha büyük bir fark ne sıklıkta çıkardı?" |
| Güven aralığı | Gerçek farkın makul alt ve üst ucu; karar çoğu zaman alt uca bakar |
| Tolerans | Cevabın doğru sayıldığı pay |
| Kümelenme | Kayıtların birbirine bağlı olması: aynı kuryenin 500 teslimatı 500 bağımsız gözlem değildir |
| Çalışma defteri (.ipynb) | Metin ve çalışan kodun yan yana durduğu dosya |
| Sarma (decorator) | Var olan bir işlevi bozmadan önüne ya da arkasına iş eklemek |
| CSP | Sayfanın yalnız izin verilen betikleri çalıştırmasını sağlayan tarayıcı kuralı |
| Service worker | Tarayıcıda duran küçük program; internet yokken son kopyayı verir |
| `localStorage` | Tarayıcının siteye ayırdığı küçük defter |

## 12. Değişiklik günlüğü

- **24 Aralık 2026 (ortak kayıt ve tekrar):** "Tekrar" bölümü geldi (KIS-03). Kayıt kodu beş Kesit'in ortak dosyasına taşındı (KGH-01), yedek hatırlatması ve kalıcı saklama isteği eklendi (KGH-05). **Ders:** kayıt kodunu değiştirmeden önce eski sürümün kendi ekranıyla dolu bir kayıt üretildi ve yeni sürümde alan alan karşılaştırıldı; elle yazılmış örnek kayıt gerçek biçimi kaçırabilir.
- **24 Aralık 2026 (kalan bulgular):** Temel derslerde görev paneli isteğe bağlı (KIS-02), tema "Otomatik" (KIS-04), telefonda üst çubukta uygulama adı (KGH-03). **Ders:** varsayılan değişince o güne kadar az görülen ekran herkesin ekranı olur. Koyu tema açılınca görev panelinin beyaz zeminde beyaza yakın yazı gösterdiği ortaya çıktı; 18 ekran koyu temada tek tek ölçülüp dört renk düzeltildi.
- **24 Aralık 2026:** Belge `docs/PROJE.md` oldu ve bugünkü koda göre güncellendi. Ekrandaki "V9" rozetleri kalktı, görev sayısı 363 olarak düzeltildi, `tests/sayilar.cjs` eklendi. Aynı gün: ortak gezinme, dolu depoda uyarı.
- **22–23 Aralık 2026:** Bütün soruların şıkları yeniden yazıldı, kör çözücü denetimi CI'da.
- **18–19 Aralık 2026:** İki sekmede ilerleme kaybı, telefonda atölye taşması, binlik ayraçlı cevap; ortak sözlük ve ekran testi.
- **15 Aralık 2026:** kesit.ysfdurak.com adresine geçiş, eski adresten ilerleme aktarımı.
- **7–8 Aralık 2026:** ANOVA dersine Games–Howell ve 3 görev (toplam 363); CSP'den `'unsafe-inline'` kalktı.

- **22 Aralık 2026 · ortak çatı:** Depo vakasında odaktaki sayı alanı fare tekerleğiyle değişmez.
- **2026-11-27 · V10:** her derse Kesit verisiyle 3 görev (360), ders defterleri (.ipynb/.py), 30 modül Excel kitabı, veri paketi, `verify-v10.cjs` ve CI adımı, bu rehber.
- 2026-11-23 · Depo vakası karar ve değerlendirme kuralları.
- 2026-11-17 · Lisans: PolyForm Shield 1.0.0.
- 2026-11-15 · İngilizce tanıtım turu.
- 2026-11-10 · V9: Kesit ekosistemi vakaları, alıştırma atölyesi, seviye testi, sık hatalar, mülakat.

## Ortak gezinme (24 Aralık 2026)

Ortak gezinme (kullanıcı kararı, 24 Aralık 2026): sol üstte "‹ Kesit", alt menünün ilk adı uygulamanın adı, her dersin sonunda Önceki/Sonraki (ders bitmese de), kaldığın ders `kesit.son.*` anahtarına yazılır ve Kesit ana sayfasındaki kart doğrudan o dersi açar. Uygulamanın ana sayfası da aynı dersi önerir.

- **Neden ortak dosya?** `ortak-gezinme.js` beş depoda aynıdır. Çıkışta (`pagehide` ve ekran gizlenince) son ders yazılır; her tıklamada yazmak gereksiz iş olurdu, yalnız kapanışa güvenmek telefonda kayıp yaratırdı.
- **Neden ayrı anahtar?** İlerleme kaydına karışmaz: yedeğe girmez, bozulursa yalnız kart sadeleşir. Kart adresi `#` ile başlamıyorsa kullanılmaz.
- **Kurum kurulumu:** uygulama başka adresteyse "‹ Kesit" gizlenir; kullanıcı kurum ağının dışına götürülmez.
- **Çakışma neden yok?** Ana sayfanın service worker'ı kök kapsamdadır, uygulamalarınki daha dardır; tarayıcı dar olanı seçer. Herkes yalnız kendi adlı önbelleği siler.
- **Mülakat sorusu:** "Beş ayrı uygulamayı tek uygulama gibi nasıl gösterdin?" Tek alan adı, tek manifest, ortak küçük bir sözleşme (`kesit.son.*`, `kesit.ozet.*`); kodlar ayrı depolarda kaldı.
