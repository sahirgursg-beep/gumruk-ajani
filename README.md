# Navlun, Kamyonculuk ve Gümrük Araçları Sitesi — Proje Dokümantasyonu

> AdSense Site #1 · Son güncelleme: 21 Kasım 2026 (sürüm 2: Keyword Planner verisine göre yeniden konumlandırıldı)
> Bu README projenin güncel ana dokümanıdır. Claude Docs'taki ilk sürüm (https://claude.ai/artifact/D5gDyhFB5fRByyA5129n9a) artık eski.

## Sürüm 2'de ne değişti

Google Ads Keyword Planner ile ABD için 38 kelime ölçüldü (plan no: 1446675244). Sonuç, ilk planı tersine çevirdi:

- **Gümrük kelimeleri küçük ve ucuz.** `hs code lookup` ve `import duty calculator` ayda 1.000–10.000 arama alıyor, tıklama ücretleri 0,57–7,89 $.
- **Navlun ve kamyonculuk kelimeleri büyük ve pahalı.** `freight class calculator` 10.000–100.000 arama alıyor, tıklama ücreti 3,47–11,84 $. `ltl freight rates` 9,13–29,78 $ ile en pahalı kelimelerden. `dot number lookup` da 10.000–100.000 arama alıyor.
- **Afrika trafiğinin RPM'i düşük.** Nijerya'ya özel gümrük sayfaları tek başına 1K $ hedefini taşıyamaz.

**Yeni konum:** ABD öncelikli, İngilizce bir **navlun + kamyonculuk + gümrük araçları merkezi**. Gümrük ve Afrika koridorları iptal edilmedi; Faz 2–3'te farklılaştırıcı katman olarak geliyor.

## Özet

- **Portföydeki yeri:** 5 nişte 5 AdSense sitesinin ilki. Her site aylık 1K $ hedefliyor, toplam 5K $.
- **Ne yapıyor:**
  - LTL navlun sınıfı ve yoğunluk hesabı, palet, CBM, hacimsel ağırlık ve yakıt ek ücreti araçları.
  - Taşıyıcı (DOT/MC) sorgulama, IFTA yakıt vergisi hesabı, mil başı maliyet.
  - HS kod kütüphanesi ve gümrük vergisi / toplam maliyet hesabı.
- **Neden kazanır:**
  - Kitle B2B: nakliyeciler, lojistikçiler, kamyon sahipleri. Reklamverenler (navlun platformları, yakıt kartları, kamyon sigortası, faktoring) yüksek ödüyor.
  - Veri resmi ve ücretsiz: FMCSA, IFTA, EIA, USITC. Ama dağınık ve eski arayüzlerde.
  - Sektörde taze bir kırılma var: LTL sınıflandırması 19 Temmuz 2025'te yoğunluk tabanlı 13 kademeli sisteme geçti, eski hesaplayıcıların çoğu güncel değil.
- **Dil:** İngilizce. Fransızca ve Portekizce gümrük sayfaları Faz 3'te.
- **Çalışma modeli:** Teknik altyapıyı ve veri hatlarını Claude kurar. Rehberleri yazar ekibi üretir. Sahip haftada 4–10 saat yön ve kalite kontrolü yapar.
- **Çalışma adı:** Henüz belirlenmedi (bkz. Açık kararlar).

## Talep verisi (Keyword Planner, ABD, Kasım 2025 – Ekim 2026)

Arama sayıları Google'ın aralıklarıdır. Tıklama ücreti, "sayfanın üstü teklifi" düşük–yüksek aralığıdır ve reklam değerinin göstergesidir. Trend sütunu Google'ın kaba işaretidir; tek başına karar verdirmez.

**Navlun (çekirdek küme)**

| Kelime | Aylık arama | Tıklama ücreti | Rekabet | Trend |
| --- | --- | --- | --- | --- |
| freight class calculator | 10B–100B | 3,47–11,84 $ | Düşük | Sabit |
| freight broker | 10B–100B | 2,15–12,00 $ | Düşük | Sabit |
| incoterms | 10B–100B | 0,08–14,99 $ | Düşük | Sabit |
| ltl freight rates | 1B–10B | 9,13–29,78 $ | Orta | Sabit |
| cbm calculator | 1B–10B | 7,45–186,07 $ | Düşük | Sabit |
| nmfc code lookup | 1B–10B | 3,50–14,10 $ | Düşük | Sabit |
| freight density calculator | 1B–10B | 3,14–10,23 $ | Düşük | Sabit |
| pallet calculator | 1B–10B | 3,28–49,06 $ | Düşük | −%90 işareti |
| fuel surcharge calculator | 1B–10B | 3,11–10,00 $ | Düşük | Yıllık +%900 |
| dim weight calculator | 1B–10B | 1,51–9,80 $ | Düşük | Sabit |
| chargeable weight calculator | 100–1B | 3,08–19,29 $ | Düşük | Sabit |
| container loading calculator | 100–1B | 2,25–6,00 $ | Düşük | Sabit |

**Kamyonculuk**

| Kelime | Aylık arama | Tıklama ücreti | Rekabet | Trend |
| --- | --- | --- | --- | --- |
| dot number lookup | 10B–100B | 1,50–4,79 $ | Düşük | Sabit |
| mc number lookup | 1B–10B | 1,53–4,93 $ | Düşük | Sabit |
| ifta calculator | 1B–10B | 0,54–5,34 $ | Orta | 3 ayda +%900 |
| trucking cost per mile calculator | 100–1B | 1,62–6,05 $ | Düşük | Sabit |
| owner operator salary | 100–1B | 1,45–6,49 $ | Düşük | Sabit |
| per diem trucking | 100–1B | — | Düşük | Sabit |

**Gümrük ve e-ticaret**

| Kelime | Aylık arama | Tıklama ücreti | Rekabet | Trend |
| --- | --- | --- | --- | --- |
| customs broker | 1B–10B | 4,36–23,38 $ | Düşük | −%90 işareti |
| amazon fba calculator | 1B–10B | 2,67–23,63 $ | Düşük | Sabit |
| hs code lookup | 1B–10B | 1,09–7,89 $ | Düşük | Sabit |
| import duty calculator | 1B–10B | 0,57–3,06 $ | Düşük | Yıllık −%90 işareti |
| landed cost calculator | 100–1B | 4,00 $ | Düşük | Sabit |

(B = bin. Kaynak: Google Ads Keyword Planner, plan 1446675244, 21 Kasım 2026.)

Bu tablolar yalnızca ana kelimeler. Her araç, uzun kuyruk varyasyonlarla (örneğin `freight class for furniture`, `ifta tax rates texas`) çok daha fazla sayfa ve trafik taşır.

## Hedef kitle

- **Nakliyeci (shipper):** LTL gönderi yapan üretici, toptancı veya e-ticaret satıcısı. Navlun sınıfını, yoğunluğu ve palet düzenini doğru hesaplamazsa taşıyıcıdan ek fatura yer.
- **Kamyon sahibi ve küçük filo (owner-operator):** IFTA beyannamesi, mil başı maliyet, harcırah, taşıyıcı sorgusu.
- **Navlun komisyoncusu ve sevk memuru (broker, dispatcher):** Taşıyıcının DOT/MC durumunu ve sigortasını hızlı kontrol eder.
- **İthalatçı ve ihracatçı:** HS kodu, gümrük vergisi, Incoterms, konteyner.
- **Öğrenci ve sektöre yeni girenler:** Sözlük ve rehberler.

## Ürün kapsamı: araçlar

| Araç | Ne yapar | Faz |
| --- | --- | --- |
| Navlun sınıfı ve yoğunluk hesaplayıcı | Ölçü + ağırlık + adet → pound/ft³ yoğunluk, 2025 sonrası 13 kademeli ölçekte tahmini sınıf, sınıf değişince fiyat etkisi | MVP |
| Palet hesaplayıcı | Koli ölçüleri → palet başına koli, istif deseni, palet yüksekliği ve ağırlığı | MVP |
| CBM ve konteyner yükleme | Koli ölçüleri → CBM, 20'/40'/40HC doluluk, ücretli ağırlık | MVP |
| Hacimsel ve ücretli ağırlık | Hava, kurye ve deniz için ayrı bölenlerle dim weight ve chargeable weight | MVP |
| Yakıt ek ücreti hesaplayıcı | EIA haftalık dizel fiyatı + taşıyıcı tablosu veya baz fiyat → ek ücret yüzdesi ve tutarı | MVP |
| DOT / MC taşıyıcı sorgusu | DOT veya MC numarası, şirket adı → faaliyet durumu, yetki türü, filo büyüklüğü, denetim özeti, resmi kaynağa bağlantı | MVP |
| IFTA hesaplayıcı | Eyalet bazında mil ve yakıt → eyalet başına vergi borcu veya alacağı, çeyreklik güncel oranlarla | MVP |
| Mil başı maliyet hesaplayıcı | Sabit ve değişken giderler → mil başı maliyet, başabaş navlun fiyatı | Faz 2 |
| HS kod kütüphanesi ve gümrük vergisi | HS kodu + menşe + varış + değer → vergi, KDV, ek vergiler, toplam maliyet. Önce ABD, İngiltere, AB | Faz 2 |
| Incoterms 2020 rehberi | Her terim için maliyet ve risk geçişi, hesaplayıcılarla bağlantılı | Faz 2 |
| Amazon FBA ücret hesaplayıcı | Ürün ölçü ve ağırlığı → boyut kademesi ve tahmini ücret | Faz 3 (ücret tablosu lisansı doğrulanacak) |
| Afrika ve Güney–Güney gümrük koridorları | ECOWAS, EAC, Mercosur tarifeleri, ülke ithalat profilleri | Faz 3 |
| Yapay zekâ sınıflandırma sohbeti | Ürün tarifi → olası HS kodları ve gerekçe | Faz 3 |

**Her araçta zorunlu olanlar**

- "Tahmini hesaptır" uyarısı. Navlun sınıfında nihai kararı taşıyıcı ve NMFC verir, gümrükte varış ülkesi gümrüğü verir.
- Kaynak bağlantısı ve verinin son güncellenme tarihi.
- Paylaşılabilir, indekslenebilir sonuç URL'si.
- İlgili araçlara iç bağlantılar.

## Veri kaynakları ve güncelleme

| Kaynak | Kapsam | Erişim | Maliyet | Durum |
| --- | --- | --- | --- | --- |
| FMCSA Company Census File (data.transportation.gov) | DOT numaralı tüm taşıyıcılar: ad, durum, filo, sürücü sayısı, faaliyet türü | Socrata API + CSV, günlük güncelleme | Ücretsiz, kamuya açık | Kullanılabilir |
| FMCSA yetki, sigorta ve denetim veri setleri | MC/FF numaraları, yetki geçmişi, sigorta, denetim ve kaza dosyaları | data.transportation.gov | Ücretsiz | Hangi alanların yayınlanacağı belirlenecek |
| IFTA Clearinghouse vergi matrisi (iftach.org) | ABD ve Kanada'da eyalet bazında çeyreklik yakıt vergisi oranları | Web + indirilebilir dosya | Ücretsiz | Yeniden yayın şartları doğrulanacak |
| EIA haftalık akaryakıt fiyatları | Ulusal ve bölgesel dizel ve benzin fiyatı | REST API | Ücretsiz | Kullanılabilir |
| NMFTA yoğunluk ölçeği | 13 kademeli yoğunluk tablosu | Taşıyıcıların kamuya açık sayfaları | — | Tablo yayımlanabilir; NMFC madde veritabanı **yayımlanmaz** (aşağıya bakın) |
| USITC HTS | ABD gümrük tarifesi | Resmi veri indirme ve REST | Ücretsiz | Kullanılabilir |
| UK Trade Tariff | İngiltere tarifesi | Açık JSON API | Ücretsiz | Kullanılabilir |
| AB TARIC / Access2Markets | AB tarifesi | Web ve veri dosyaları | Ücretsiz | Erişim yöntemi doğrulanacak |
| ECOWAS CET, EAC CET, Mercosur NCM | Bölgesel tarifeler | Resmi PDF ve Excel | Ücretsiz | Faz 3, ayrıştırıcı yazılacak |
| Konteyner ve palet standartları | ISO konteyner iç ölçüleri, GMA ve EUR palet | Standart değerler | — | Sabit tablo |
| Kur verisi (ECB, Fed) | Döviz kurları | API ve CSV | Ücretsiz | Kullanılabilir |

**NMFC lisans notu (önemli):** NMFC madde numaraları ve sınıfları NMFTA'nın ücretli ürünü (ClassIT+). Bu veritabanını kopyalamak hukuki risk taşır. Biz yoğunluk hesabını, kamuya açık yoğunluk ölçeğini ve "sınıfınızı nasıl bulursunuz" rehberlerini sunarız. `nmfc code lookup` aramasını rehber + yoğunluk aracı + ClassIT+ yönlendirmesiyle karşılarız.

**Güncelleme stratejisi**

1. Günlük: FMCSA Census ve yetki verisi; değişen taşıyıcı kayıtları güncellenir.
2. Haftalık: EIA dizel fiyatı; yakıt ek ücreti sayfaları yeniden hesaplanır.
3. Çeyreklik: IFTA oranları (matris kesinleşince); "Q1 2027 IFTA rates" gibi sayfalar her çeyrek yenilenir. Bu, düzenli tekrar eden trafik demek.
4. Gece: HS ve tarife API'leri, fark kaydı (Faz 2).
5. Her sayfada "son doğrulama" tarihi; 90 günden eski veri uyarı rozetiyle işaretlenir.

## Teknik mimari ve araçlar

| Katman | Araç | Neden | Tahmini aylık maliyet |
| --- | --- | --- | --- |
| Web çatısı | Astro | Statik üretim, iyi Core Web Vitals | 0 $ |
| Barındırma ve CDN | Cloudflare Pages + Workers | Statik sayfalar, hesaplayıcı ve sorgu API'si | 0–5 $ |
| Veritabanı | PostgreSQL (Supabase veya Neon) | Taşıyıcılar, oranlar, tarifeler, değişiklik geçmişi | 0–25 $ |
| Site içi arama | Typesense (taşıyıcı adı ve DOT için) | Milyonlarca kayıt içinde hızlı arama | 0–15 $ |
| Veri hatları | Python + GitHub Actions | Günlük FMCSA, haftalık EIA, çeyreklik IFTA | 0 $ |
| E-posta | Resend | "IFTA oranları değişti", "takip ettiğin taşıyıcının durumu değişti" uyarıları | 0–20 $ |
| Ölçüm | Search Console, GA4 | Trafik, sorgular, RPM | 0 $ |
| Reklam | AdSense (+ Faz 3'te AB/İngiltere için sertifikalı CMP) | ABD öncelikli | 0 $ |

```mermaid
flowchart LR
    A["FMCSA<br/>Census, yetki, denetim"] --> E
    B["IFTA matrisi<br/>çeyreklik oranlar"] --> E
    C["EIA<br/>haftalık dizel"] --> E
    T["Tarifeler<br/>USITC, UK, TARIC"] --> E
    E["Veri hattı (ETL)<br/>GitHub Actions, Python"] --> D[("PostgreSQL<br/>taşıyıcılar, oranlar,<br/>tarifeler, geçmiş")]
    D --> S["Statik site<br/>Astro → Cloudflare"]
    D --> P["API (Workers)<br/>hesaplayıcılar, DOT arama"]
    D --> N["Uyarı bülteni<br/>Resend"]
```

**URL yapısı**

- `/freight-class-calculator`, `/pallet-calculator`, `/cbm-calculator`, `/dim-weight-calculator`, `/fuel-surcharge-calculator`, `/ifta-calculator`
- `/freight-class/furniture` ürün grubu bazında sınıf rehberi
- `/carrier/usdot-1234567` taşıyıcı profili
- `/ifta-rates/texas/2027-q1` eyalet ve çeyrek bazında IFTA oranları
- `/fuel-surcharge/2026-11-17` haftalık dizel ve ek ücret raporu
- `/hs/940360`, `/duty/china-to-us/940360` (Faz 2)
- `/guides/how-to-calculate-freight-class` rehberler

## SEO, içerik ve yazar ekibi

Trafiğin çoğu araçlardan ve veriden üretilen sayfalardan, güven ise insan yazımı rehberlerden gelecek. Kural: gerçek verisi olmayan sayfa yayınlanmaz.

| Sayfa tipi | Kaynağı | Hedef adet (12. ay) | Örnek arama |
| --- | --- | --- | --- |
| Araç sayfaları | Kod | 10–12 | "freight class calculator" |
| Ürün grubu sınıf rehberleri | Veri + yazar | 150 | "freight class for furniture" |
| IFTA eyalet × çeyrek sayfaları | Veri | 58 yetki alanı × çeyrek | "ifta tax rate texas" |
| Haftalık yakıt ek ücreti raporu | Veri | Haftada 1 | "fuel surcharge this week" |
| Taşıyıcı profilleri | Veri | Aşamalı; yalnızca kriterleri geçenler indekslenir | "[şirket adı] dot number" |
| Rehberler ve sözlük | Yazar | 80 | "what is ltl freight", "how ifta works" |
| HS kod ve vergi sayfaları | Veri | Faz 2'de aşamalı | "hs code for office chairs" |

**Taşıyıcı profilleri için özel kural:** Census'ta yaklaşık 4,5 milyon kayıt var; hepsini açmak "ölçekli içerik istismarı" riski taşır. Önce aktif, yetkili ve en az birkaç araçlı taşıyıcılar, denetim özeti ve faaliyet bilgisiyle yayınlanır. Kalanlar arama sonucunda görünür ama `noindex` kalır. Tek kişilik işletmelerde kişisel telefon ve e-posta gösterilmez.

**Yazar ekibi**

| Rol | Kişi | Haftalık çıktı | Not |
| --- | --- | --- | --- |
| Lojistik ve navlun yazarı (İngilizce) | 1–2 | 2–3 rehber | LTL, sevkiyat veya depo deneyimi tercih edilir |
| Kamyonculuk yazarı | 1 | 1–2 rehber | Sürücü, dispatcher veya filo deneyimi |
| Uzman editör (lojistik veya gümrük) | 1 (yarı zamanlı) | Teknik kontrol | Yazar sayfasında adı görünür |
| Sahip | Sen | Haftada 4–10 saat | Konu seçimi, onay |

## Gelir modeli ve 1K $ matematiği

Gerekli görüntüleme = 1.000 $ ÷ RPM × 1.000. RPM tahmindir; ilk 3 ayın AdSense verisiyle güncellenecek.

| Senaryo | Trafik karışımı | Tahmini RPM | Aylık görüntüleme (1K $ için) |
| --- | --- | --- | --- |
| Kötü | Sorgu sayfaları (DOT) ağırlıklı, düşük değerli | ~8 $ | ~125.000 |
| Beklenen | Navlun araçları + IFTA + DOT karışık, %85+ ABD | ~15 $ | ~67.000 |
| İyi | Navlun ve LTL fiyat sayfaları güçlü | ~22 $ | ~45.000 |

İlk sürümdeki (Afrika ağırlıklı) beklenen RPM ~8 $ idi; ABD navlun odağıyla ~15 $ beklentisi makul, ama doğrulanmadı.

**Gelir kalemleri**

1. **AdSense (taban gelir).**
2. **Affiliate ve lead (Faz 2):** Navlun teklif platformları, yakıt kartları, kamyon sigortası, faktoring, IFTA ve ELD yazılımları, gümrük müşavirleri.
3. **Bülten sponsorluğu (Faz 3):** Haftalık yakıt ek ücreti ve çeyreklik IFTA bültenleri.

## Uyum, hukuk ve AdSense politikaları

- Sorumluluk reddi: navlun sınıfı, IFTA ve gümrük hesapları tahminidir. Bağlayıcı karar taşıyıcıya, eyalet vergi idaresine ve gümrüğe aittir.
- NMFC madde veritabanı kopyalanmaz (lisans).
- FMCSA verisi kamuya açık, ama kişisel veri hassasiyeti var: tek kişilik işletmelerin kişisel iletişim bilgileri gösterilmez, kaldırma talebi formu olur.
- IFTA matrisi ve Amazon ücret tablolarının yeniden yayın şartları yayından önce okunur.
- Resmi kurum izlenimi verilmez ("FMCSA'nın resmi sitesi değildir" notu).
- Özgün içerik, ölçekli sığ sayfa yok; AdSense başvurusundan önce 25–30 rehber ve çalışan araçlar.

## Yol haritası

| Faz | Dönem | Kapsam |
| --- | --- | --- |
| Faz 1 · MVP | Ay 0–2 | Navlun sınıfı, palet, CBM, dim weight, yakıt ek ücreti, IFTA, DOT/MC sorgusu; 25–30 rehber |
| ◆ Kapı | Ay 2 sonu | **AdSense başvurusu** |
| Faz 2 · Büyüme | Ay 3–6 | Ürün grubu sınıf rehberleri, IFTA eyalet sayfaları, mil başı maliyet, HS + vergi (ABD/UK/AB), affiliate |
| Faz 3 · Genişleme | Ay 7–12 | Afrika ve Güney Amerika gümrük koridorları, Amazon FBA, yapay zekâ sınıflandırma, bülten |
| Faz 4 · Ölçek | Ay 12–18 | Derinleştirme, Kanada, pro özellikler |
| ◆ Kapı | Ay 12–18 | **Hedef: 1K $/ay** |

**KPI'lar:** indekslenen/yayınlanan sayfa oranı, organik tıklama, aylık görüntüleme, RPM, araç kullanım sayısı, veri tazeliği, affiliate tıklaması.

## Riskler, açık kararlar ve sonraki adımlar

| Risk | Etki | Önlem |
| --- | --- | --- |
| Navlun platformlarının (broker ve taşıyıcı siteleri) kendi hesaplayıcıları | Ana kelimelerde zor sıralama | 2025 sonrası 13 kademeye güncel tek merkez; ürün grubu sayfaları gibi uzun kuyruk |
| DOT sorgusunda çok sayıda üçüncü taraf site | Sorgu trafiği bölünür | Denetim ve yetki verisini birlikte gösteren daha zengin profil; IFTA ve maliyet araçlarına iç bağlantı |
| NMFC lisans ihlali | Hukuki şikâyet | Madde veritabanı yok; yalnızca yoğunluk hesabı ve rehber |
| Taşıyıcı profillerinin sığ sayfa sayılması | Toplu indeks dışı kalma | Aşamalı açılış, kriterli indeksleme |
| Trend işaretleri (pallet calculator, customs broker −%90) | Beklenen trafik düşebilir | İlk 3 ayın Search Console verisiyle önceliği güncellemek |

**Açık kararlar**

- [ ] Site adı ve alan adı (öneri: "freight / ship / haul" içeren kısa bir .com)
- [ ] Taşıyıcı profillerinin indeksleme kriteri (en az kaç araç, hangi durum)
- [ ] Gümrük modülünün başlangıç fazı (Faz 2 önerilir)
- [ ] Yazar ekibi ve uzman editör
- [ ] Veritabanı: Supabase mi Neon mu

**Sonraki adımlar**

- [ ] Sahip: açık kararları netleştir, yazar ekibini topla
- [ ] Claude: onaydan sonra repo iskeleti, FMCSA ve EIA veri hatları, navlun sınıfı ve IFTA hesaplayıcılarının ilk sürümü
- [ ] İlk 30 rehber konusu listesi

## Kaynaklar

- [2025 NMFC değişiklikleri (NMFTA)](https://info.nmfta.org/2025-nmfc-changes)
- [NMFC değişiklikleri, 19 Temmuz 2025 (Dayton Freight)](https://daytonfreight.com/nmfc/)
- [FMCSA Open Data Program](https://www.fmcsa.dot.gov/registration/fmcsa-data-dissemination-program)
- [FMCSA Company Census File (data.gov)](https://catalog.data.gov/dataset/company-census-file)
- [IFTA vergi oranı matrisi](https://www.iftach.org/taxmatrix4/index.php)
