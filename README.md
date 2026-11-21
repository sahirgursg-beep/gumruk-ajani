# Gümrük Araçları Sitesi — Proje Dokümantasyonu

> AdSense Site #1 · Son güncelleme: 21 Kasım 2026
> Canlı doküman (düzenlenebilir): https://claude.ai/artifact/D5gDyhFB5fRByyA5129n9a

## Özet

Site #1, Afrika, Avrupa, Asya ve Güney Amerika ticaret hatlarına odaklanan İngilizce bir dış ticaret araçları merkezi olacak. Hedef, 12–18 ay içinde aylık 1.000 $ AdSense geliri.

- **Portföydeki yeri:** 5 nişte 5 AdSense sitesinin ilki. Her site aylık 1K $ hedefliyor, toplam hedef 5K $.
- **Ne yapıyor:** HS/GTİP kodu kütüphanesi, ülke ve hatta göre gümrük vergisi ve toplam maliyet hesabı, ithalat kısıtları ve belgeler, konteyner/CBM gibi yardımcı araçlar. İkinci fazda yapay zekâ destekli sınıflandırma sohbeti.
- **Neden kazanır:** ABD odaklı devlerin (Flexport, Easyship, Dutify) zayıf kaldığı Afrika ve Güney–Güney hatlarında derin, güncel ve bölgeye özel veri.
- **Dil:** Ana site İngilizce. Fransızca (Batı/Orta Afrika), Portekizce (Brezilya, Angola, Mozambik) ve İspanyolca (Latin Amerika) sonraki fazlarda.
- **Çalışma modeli:** Teknik altyapıyı ve veri hatlarını Claude kurar. Rehber içerikleri yazar ekibi bu dokümana göre üretir. Sahip, haftada 4–10 saat yön ve kalite kontrolü yapar.
- **Çalışma adı:** Henüz belirlenmedi (bkz. Açık kararlar).

## Hedef kitle ve bölgeler

Ana kitle, gelişmekte olan pazarlarla ticaret yapan KOBİ ithalatçıları ve ihracatçıları. Bu kitle bugün resmi gümrük sitelerinde kayboluyor, ücretli yazılımları da kullanamıyor.

**Kullanıcı tipleri**

- KOBİ ithalatçısı: Çin, Türkiye veya AB'den Afrika'ya mal getiren, örneğin Nijerya veya Gana'daki bir toptancı.
- İhracatçı: Afrika'dan AB'ye kakao, susam, kaşu ihraç eden ya da Latin Amerika'dan Asya'ya satış yapan firma.
- Lojistikçi ve gümrük müşaviri: hızlı kod ve oran kontrolü için kullanır. Aynı zamanda reklamveren ve lead müşterisi adayları.
- E-ticaret satıcısı: sınır ötesi gönderilerde vergi tahmini yapmak ister.
- Öğrenci ve dış ticaret eğitimi alanlar: rehber ve sözlük sayfalarını okur.

**Bölgeler ve tarife blokları** (öncelik sırasıyla)

| Öncelik | Bölge | Tarife blokları ve ülkeler | Neden |
| --- | --- | --- | --- |
| 1 | Batı Afrika | ECOWAS Ortak Dış Tarifesi (Nijerya, Gana, Senegal, Fildişi Sahili) | En az hizmet alan bölge, sahibin sahadaki deneyimi |
| 1 | Avrupa | AB TARIC, İngiltere Global Tariff, Türkiye | Yüksek RPM'li trafik, ücretsiz resmi veri |
| 2 | Doğu ve Güney Afrika | EAC Ortak Dış Tarifesi, SACU (Güney Afrika), AfCFTA | Afrika kıtasının tamamlanması |
| 2 | Asya ve Körfez | Çin, Hindistan, ASEAN, Körfez İşbirliği Konseyi | Afrika'nın en büyük tedarikçileri |
| 3 | Güney Amerika | Mercosur Ortak Dış Tarifesi (Brezilya, Arjantin), And Topluluğu, Şili | Asya ve Afrika ile büyüyen Güney–Güney ticareti |

**İlk 10 ticaret koridoru (MVP)**

1. Çin → Nijerya
2. Türkiye → Nijerya
3. Çin → Gana
4. AB → Nijerya
5. İngiltere → Nijerya
6. Nijerya → AB (tarım ürünleri)
7. Gana / Fildişi Sahili → AB (kakao)
8. Türkiye → AB
9. Çin → Kenya
10. Brezilya → Çin

Koridor listesi, ilk 3 ayın Search Console verisine göre güncellenecek.

## Ürün kapsamı: araçlar

Site tek bir arama kutusu değil, birbirine bağlı 8 araçtan oluşan bir merkez olacak. Kullanıcı bir koddan vergiye, vergiden belgeye ve oradan nakliye hesabına geçerek sitede kalır.

| Araç | Ne yapar | Faz |
| --- | --- | --- |
| HS / GTİP kod kütüphanesi | Bölüm → pozisyon → alt pozisyon ağacı, kelimeyle arama, her 6 haneli kod için ayrı sayfa ve ülke bazlı ulusal uzantılar | MVP |
| Gümrük vergisi ve toplam maliyet hesaplayıcı | HS kodu + menşe + varış + değer + Incoterm → gümrük vergisi, KDV, ek vergiler, döviz çevirili toplam (tahmini) | MVP |
| Ülke ithalat profili | Her ülke için yasaklı ve kısıtlı ürünler, gerekli belgeler, lisans ve standart gereklilikleri, gümrük idaresi bağlantıları | MVP (öncelikli 10 ülke) |
| CBM ve konteyner yükleme hesaplayıcı | Koli ölçüleri → hacim, 20'/40'/40HC doluluk, ücretli ağırlık | MVP |
| Incoterms 2020 rehberi | Her terim için maliyet ve risk geçişi, hesaplayıcıyla bağlantılı | MVP |
| Serbest ticaret ve menşe kontrolü | Menşe–varış çiftinde tercihli oran var mı (AfCFTA, ECOWAS, AB EPA'ları, GSP), hangi menşe belgesi gerekir | Faz 2 |
| Tarife değişiklik takipçisi | Gece senkronizasyonunda değişen oranları yakalar, ülke bazlı "bu ay değişenler" sayfası ve e-posta bülteni üretir | Faz 2 |
| Yapay zekâ sınıflandırma sohbeti | Ürünü düz metinle tarif et → olası 3 HS kodu, gerekçe ve ilgili kod sayfalarına bağlantı. Günlük sorgu limiti, önbellekleme | Faz 3 |

**Her araçta zorunlu olanlar**

- "Tahmini hesaptır; kesin kararı varış ülkesinin gümrüğü verir" uyarısı ve verinin son güncellenme tarihi.
- Kaynak bağlantısı (resmi tarife sayfası).
- Sonuç sayfasında paylaşılabilir, indekslenebilir URL (örneğin `/duty/china-to-nigeria/940360`).
- İlgili araçlara iç bağlantılar ve bir "nakliye teklifi al" alanı (lead geliri için, Faz 2).

## Veri kaynakları ve güncelleme

Avrupa ve ABD için ücretsiz resmi API'ler var. Afrika, Asya ve Güney Amerika için veri çoğunlukla resmi PDF ve tablolardan ayrıştırılacak. Bu zahmet aynı zamanda rakiplere karşı hendek olacak.

| Kaynak | Kapsam | Erişim | Maliyet | Durum |
| --- | --- | --- | --- | --- |
| UK Trade Tariff (GOV.UK / HMRC) | İngiltere: vergi, KDV, tercihli oranlar, kota, anti-damping | Açık JSON API | Ücretsiz | Kullanılabilir |
| USITC HTS | ABD: genel, özel ve Column 2 oranlar | Resmi veri indirme ve REST | Ücretsiz | Kullanılabilir |
| AB TARIC / Access2Markets | AB 27 ülke: vergi, önlemler, menşe kuralları | Web ve veri dosyaları | Ücretsiz | Erişim yöntemi doğrulanacak |
| Türkiye Ticaret Bakanlığı Tarife Arama Motoru | Türk Gümrük Tarife Cetveli, 12 haneli GTİP | Web, açık API yok | Ücretsiz | Resmi Gazete kararlarından ayrıştırma |
| WTO Tariff & Trade Data | WTO üyelerinin uygulanan oranları | Kayıtla erişim | Ücretsiz | Lisans şartları doğrulanacak |
| World Bank WITS | Tarife ve ticaret istatistikleri, çok ülkeli | Web ve API | Ücretsiz | Doğrulanacak |
| UN Comtrade | Ticaret hacimleri (hangi ülke neyi kimden alıyor) | API, ücretsiz katman | Ücretsiz / ücretli | İçerik ve koridor seçimi için |
| ECOWAS CET, EAC CET, SACU, Mercosur NCM tabloları | Bölgesel ortak dış tarifeler | Resmi PDF ve Excel | Ücretsiz | Ayrıştırıcı yazılacak |
| Ulusal gümrük idareleri (Nijerya NCS, Gana GRA, Kenya KRA vb.) | Ek vergiler, yasak listeleri, belge gereklilikleri | Web ve duyurular | Ücretsiz | Aylık elle kontrol + izleyici |
| Descartes CustomsInfo, Zonos, Dutify API | 170+ ülke vergi ve yerel vergiler | Ticari API | Ücretli | Yalnızca boşluk kalan ülkeler için, gelir gelince |
| Kur verisi (ECB, ülke merkez bankaları) | Günlük döviz kurları | API ve CSV | Ücretsiz | Kullanılabilir |

**Güncelleme stratejisi**

1. Her gece zamanlanmış iş: API'li kaynakları çek, önceki sürümle karşılaştır, farkları kaydet.
2. Haftalık iş: PDF ve tablo kaynaklarının değişip değişmediğini (dosya özeti ile) kontrol et, değişen dosyayı ayrıştır.
3. Her değişiklik bir kayıt olur: hangi kod, hangi ülke, eski oran, yeni oran, kaynak, tarih. Bu kayıtlar "tarife değişiklik" sayfalarını ve bülteni besler.
4. Her sayfada "son doğrulama" tarihi gösterilir. 90 günden eski veri uyarı rozetiyle işaretlenir.
5. HS sürüm geçişleri (HS 2022 → HS 2027) için kod eşleme tablosu tutulur ve eski kod URL'leri yeni kodlara yönlendirilir.

Kaynak lisansları ticari kullanıma izin vermeli; WTO, WITS ve ITC şartları yayına geçmeden önce okunacak.

## Teknik mimari ve araçlar

Sayfaların neredeyse tamamı önceden üretilmiş statik HTML olacak; hızlı açılır, ucuz barınır ve Google tarafından kolay taranır. Hesaplayıcı ve sohbet gibi dinamik kısımlar küçük sunucusuz fonksiyonlarla çalışır.

| Katman | Araç | Neden | Tahmini aylık maliyet |
| --- | --- | --- | --- |
| Web çatısı | Astro (alternatif: Next.js) | Statik üretim, düşük JavaScript, iyi Core Web Vitals | 0 $ |
| Barındırma ve CDN | Cloudflare Pages + Workers | Statik sayfalar ücretsiz, API uçları Workers'ta | 0–5 $ |
| Veritabanı | PostgreSQL (Supabase veya Neon) | Kodlar, oranlar, değişiklik geçmişi; pgvector ile anlamsal arama | 0–25 $ |
| Site içi arama | Pagefind (statik) veya Typesense | Kod ve ürün adıyla hızlı arama | 0–10 $ |
| Veri hatları (ETL) | Python + GitHub Actions zamanlanmış işler | API çekme, PDF/Excel ayrıştırma (pdfplumber, pandas), fark kaydı | 0 $ |
| Yapay zekâ | Claude Haiku (sınıflandırma) + gömme vektörleri | Ucuz, hızlı; sonuçlar önbellekte | Kullanıma bağlı, limitli |
| E-posta bülteni | Resend | Tarife değişiklik uyarıları | 0–20 $ |
| Ölçüm | Google Search Console, GA4 (veya Plausible) | Trafik, sorgular, RPM takibi | 0 $ |
| Reklam ve onay | AdSense + Google sertifikalı CMP | AB/İngiltere ziyaretçileri için onay zorunluluğu | 0 $ |
| Kod ve sürüm | GitHub (özel repo) | Kod, veri hatları, içerik Markdown dosyaları | 0 $ |
| İçerik yönetimi | Repo içinde Markdown/MDX (alternatif: Decap CMS) | Yazar ekibi tarayıcıdan yazar, çekme isteğiyle yayınlanır | 0 $ |

```mermaid
flowchart LR
    A["Resmi API'ler<br/>UK, ABD, AB TARIC"] --> E
    B["PDF tarifeler<br/>ECOWAS, EAC, NCM"] --> E
    C["Ulusal gümrük<br/>Yasaklar, ek vergiler"] --> E
    E["Veri hattı (ETL)<br/>GitHub Actions, Python<br/>her gece: çek, ayrıştır, fark kaydı"] --> D[("PostgreSQL<br/>Kodlar, oranlar<br/>Değişiklik geçmişi<br/>Vektör arama")]
    D --> S["Statik site<br/>Astro → Cloudflare"]
    D --> P["API (Workers)<br/>Hesaplayıcı, arama<br/>Sohbet: Claude Haiku"]
    D --> N["Bülten (Resend)<br/>Tarife değişiklikleri"]
```

Tüm çıktılar tek veritabanından beslenir; bir oran değiştiğinde site, hesaplayıcı ve bülten aynı gece güncellenir.

Alan adı yıllık yaklaşık 10–15 $. Başlangıçta toplam altyapı maliyeti ayda 50 $'ın altında kalmalı.

**URL yapısı**

- `/hs/94` bölüm, `/hs/9403` pozisyon, `/hs/940360` alt pozisyon
- `/country/nigeria` ülke ithalat profili
- `/duty/china-to-nigeria/940360` koridor + kod vergi sayfası
- `/tools/cbm-calculator`, `/tools/landed-cost`
- `/guides/how-to-import-furniture-into-nigeria` rehberler
- `/changes/nigeria/2026-11` aylık tarife değişiklikleri

## SEO, içerik ve yazar ekibi

Trafiğin çoğu veriden üretilen programatik sayfalardan, güveni ise insan yazımı rehberlerden gelecek. Kural: gerçek verisi olmayan hiçbir sayfa yayınlanmaz.

| Sayfa tipi | Kaynağı | Hedef adet (12. ay) | Örnek arama |
| --- | --- | --- | --- |
| HS kod sayfaları | Veri | ~5.600 (6 haneli alt pozisyonlar) | "HS code for office chairs" |
| Koridor + kod vergi sayfaları | Veri | 10 koridor × en çok ticareti yapılan 500 kod = ~5.000 | "import duty on furniture from China to Nigeria" |
| Ülke ithalat profilleri | Veri + yazar | 25 | "Nigeria import prohibition list" |
| "How to import X into Y" rehberleri | Yazar | 60 | "how to import cars into Ghana" |
| Sözlük ve kavram sayfaları | Yazar | 80 | "what is CIF value" |
| Aylık tarife değişiklik raporları | Veri + yazar özeti | Ülke başına ayda 1 | "Nigeria tariff changes 2027" |
| Araç sayfaları | Kod | 8 | "CBM calculator" |

**Programatik sayfa kalite kuralları**

- Her sayfada en az: oran tablosu, ek vergiler, gerekli belgeler, örnek hesap, kaynak ve tarih.
- Bir koridor + kod sayfası yalnızca UN Comtrade'e göre o hatta gerçek ticaret varsa üretilir.
- Verisi eksik kombinasyonlar `noindex` kalır, site haritasına girmez.
- Sayfalar aşama aşama açılır (örneğin haftada 500), Search Console'da indeksleme oranı izlenir.

**Yazar ekibinin görevleri**

| Rol | Kişi | Haftalık çıktı | Not |
| --- | --- | --- | --- |
| Dış ticaret yazarı (İngilizce) | 1–2 | 2–3 rehber (1.500–2.500 kelime) | Gerçek ithalat deneyimi olan tercih edilir |
| Gümrük müşaviri / uzman editör | 1 (yarı zamanlı) | Rehberlerin teknik kontrolü | Yazar sayfasında adı ve unvanı görünür |
| Bölge muhabiri (Batı Afrika, Latin Amerika) | 1–2 | Aylık değişiklik özetleri | Yerel duyuruları takip eder |
| Sahip | Sen | Haftada 4–10 saat | Konu seçimi, onay, sahadan örnekler |

**Rehber şablonu**

1. Tek cümlelik cevap (örnek: "Nijerya'ya mobilya ithalatında gümrük vergisi …").
2. Adım adım süreç, gerekli belgeler, maliyet kalemleri.
3. Örnek hesap (site hesaplayıcısına bağlantılı).
4. Sık yapılan hatalar ve sahadan deneyim.
5. SSS (FAQ şema işaretlemesiyle), kaynaklar, son güncelleme tarihi, yazar ve editör.

## Gelir modeli ve 1K $ matematiği

Aylık 1.000 $ için, karışık trafikte ayda yaklaşık 120.000 sayfa görüntülemesi (günde ~4.000) gerekiyor. Lead geliri bu eşiği yarıya indirebilir.

Gerekli görüntüleme = 1.000 $ ÷ RPM × 1.000. RPM değerleri tahminidir; gerçek değer ilk 3 ayın AdSense verisiyle güncellenecek.

| Senaryo | Trafik karışımı | Tahmini RPM | Aylık görüntüleme (1K $ için) |
| --- | --- | --- | --- |
| Kötü | Çoğu Afrika / Asya | ~4 $ | ~250.000 |
| Beklenen | %40 AB/İngiltere/ABD, %60 diğer | ~8 $ | ~120.000 |
| İyi | %60 AB/İngiltere/ABD, B2B ağırlıklı | ~15 $ | ~67.000 |

**Gelir kalemleri**

1. **AdSense (taban gelir):** Reklam yerleşimi sonuç tablosunun altında ve rehber metin arasında; araç kullanımını engelleyen yerleşim yok.
2. **Lead (Faz 2):** "Nakliye / gümrükleme teklifi al" formu. Talepler koridor bazında anlaşmalı forwarder ve müşavirlere satılır veya sabit aylık sponsorlukla yönlendirilir.
3. **Affiliate (Faz 2):** Nakliye platformları, döviz transferi, ticaret finansmanı ve sigorta programları. Program listesi araştırılacak.
4. **Sonrası (Faz 4+):** Ücretli API veya "pro" plan (toplu hesaplama, değişiklik uyarıları). Bu, AdSense hedefinin dışında ayrı bir gelir yolu.

## Uyum, hukuk ve AdSense politikaları

Site "tahmin aracı" olarak konumlanır, resmi gümrük kararı vermez; bu çizgi her sayfada ve kullanım şartlarında açık yazılır. Nihai kararı malın gümrükten geçtiği ülkenin gümrük memurları verir.

**Hukuki**

- Sorumluluk reddi: sonuçlar bilgilendirme amaçlıdır; bağlayıcı sınıflandırma için varış ülkesinin bağlayıcı tarife bilgisi (BTB/BTI) sürecine yönlendirme.
- Kullanım şartları, gizlilik politikası, çerez politikası.
- Kişisel veri: AB/İngiltere için GDPR, Nijerya için Nigeria Data Protection Act 2023. Lead formlarında açık rıza ve veriyi kimle paylaştığımızın beyanı.
- Veri lisansları: her kaynağın ticari yeniden yayın izni kontrol edilir ve kaynak gösterilir.

**AdSense ve Google politikaları**

- Özgün ve değerli içerik: programatik sayfalar gerçek veri taşır; yapay zekâyla toplu, değersiz sayfa üretilmez (Google'ın ölçekli içerik istismarı kuralı).
- Başvuru öncesi: en az 25–30 kaliteli rehber, çalışan araçlar, Hakkımızda, İletişim, yazar sayfaları.
- AB, İngiltere ve İsviçre ziyaretçileri için Google sertifikalı onay platformu (CMP).
- Geçersiz tıklama riski: kendi reklamlarına tıklama yok, reklamlar butonların hemen yanına konmaz, trafik satın alınmaz.
- `ads.txt` dosyası ve yayıncı kimliği doğrulaması.

## Yol haritası ve KPI'lar

MVP 2 ayda yayına çıkar ve AdSense başvurusu o noktada yapılır; 1K $ hedefi 12–18. aylar arasında.

| Faz | Dönem | Kapsam |
| --- | --- | --- |
| Faz 1 · MVP | Ay 0–2 | Alan adı, repo, veri modeli; HS kod kütüphanesi; vergi hesaplayıcı; 10 koridor, CBM; 25–30 rehber |
| ◆ Kapı | Ay 2 sonu | **AdSense başvurusu** (rehber + araçlar hazır) |
| Faz 2 · Büyüme | Ay 3–6 | 25 ülke profili; serbest ticaret kontrolü; değişiklik takipçisi; lead formu, bülten |
| Faz 3 · Genişleme | Ay 7–12 | Asya, Güney Amerika; FR, PT, ES sürümleri; yapay zekâ sohbeti; affiliate programları |
| Faz 4 · Ölçek | Ay 12–18 | Kapsamı derinleştir; hız ve kalite turu; pro plan / API |
| ◆ Kapı | Ay 12–18 | **Hedef: 1K $/ay** |

Her faz bir öncekinin Search Console verisine göre ayarlanır; yeni bölge ancak mevcut sayfalar indekslendikten sonra açılır.

**Takip edilecek KPI'lar** (hedefler ilk 3 ayın verisiyle kalibre edilecek)

| KPI | Kaynak | İzleme sıklığı |
| --- | --- | --- |
| İndekslenen sayfa / yayınlanan sayfa | Search Console | Haftalık |
| Organik tıklama ve gösterim | Search Console | Haftalık |
| Aylık sayfa görüntülemesi ve ülke dağılımı | GA4 | Haftalık |
| Sayfa RPM ve aylık gelir | AdSense | Aylık |
| Araç kullanımı (hesaplama sayısı) | Site olayları | Haftalık |
| Yayınlanan rehber sayısı | Repo | Haftalık |
| Veri tazeliği (90 günden eski kayıt oranı) | Veritabanı | Haftalık |
| Lead sayısı (Faz 2'den itibaren) | Form | Aylık |

## Riskler, açık kararlar ve sonraki adımlar

En büyük risk veri doğruluğu ve indekslenme hızı; ikisi de aşamalı yayın ve görünür güncelleme tarihleriyle yönetilecek.

| Risk | Etki | Önlem |
| --- | --- | --- |
| Yanlış veya eski oran | Güven kaybı, hukuki şikayet | Kaynak + tarih her sayfada, 90 gün uyarısı, sorumluluk reddi, kullanıcı "hata bildir" butonu |
| Google programatik sayfaları indekslemez | Trafik gecikir | Aşamalı açılış, güçlü iç bağlantı, önce rehberlerle otorite |
| AdSense başvurusu reddedilir | Gelir başlamaz | 25–30 rehber + çalışan araçlar hazır olmadan başvurulmaz |
| Afrika trafiğinin düşük RPM'i | Hedef gecikir | AB/İngiltere taraflı koridorlar (Afrika → AB ihracatı) ve lead geliri |
| Veri lisansı ticari kullanıma izin vermez | Kaynak kaybı | Resmi ulusal kaynaklara öncelik, lisans kontrolü yayın öncesi |
| Yapay zekâ sohbeti maliyeti | Zarar | Faz 3'e erteleme, limit, önbellek, ucuz model |

**Açık kararlar**

- [ ] Site adı ve alan adı (öneri: kısa, İngilizce, "tariff / duty / trade" içeren bir .com)
- [ ] MVP koridor listesi onayı (Bölüm 2'deki 10 koridor)
- [ ] Fransızca, Portekizce ve İspanyolca sürümlerin hangi fazda açılacağı
- [ ] Yazar ekibi: kişi sayısı, ücret modeli (makale başı / aylık), uzman editör
- [ ] Lead modeli: form mu yoksa doğrudan sponsorluk mu
- [ ] Veritabanı seçimi: Supabase mi Neon mu

**Sonraki adımlar**

- [ ] Sahip: açık kararları netleştir, yazar ekibini topla
- [ ] Claude: onaydan sonra repo iskeleti, veri modeli ve ilk iki veri hattı (UK Trade Tariff, ECOWAS CET)
- [ ] Diğer 4 niş için beyin fırtınası ve her biri için aynı yapıda doküman
