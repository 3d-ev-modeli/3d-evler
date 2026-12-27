# Proje Kararları

## Current authoritative decisions and status — 2026-12-27

This section is the current repository rule set and supersedes conflicting earlier transition notes below. Historical records are retained as evidence, not as current instructions. The repository-root `PROJE_KARARLARI.md` is canonical for repository work. The local Codex `work/PROJE_KARARLARI.md` is the detailed evidence log and must mirror current decisions without contradiction.

- **Scope protection:** the 13 accepted customer portfolios are not to be changed by the root-cause review. Preserve their customer route paths, viewer/iframe targets, prices, covers, GLBs, media, Excel and Drive sources. Only the dedicated safe branch may change release-gate code, tests and documentation. Do not merge or publish that branch as part of the review.
- **Production references:** 075V remains the GLB/model production base; 066V is the approved interface/cover reference; 072V is the shared interface pilot. Do not copy the old 066V production template.
- **Current natural WhatsApp card:** current matching Drive detail text feeds the title/description in source order. White composite detail images and titleless metadata variants are cancelled. WhatsApp may bold the first line or limit the visible preview; metadata does not guarantee a client rendering. Do not alter Drive source documents.
- **Cover strip:** use the approved 068V-based layout: existing Panorama O at left, district + neighborhood + optional site in readable regular-width text, price at right. Preserve photo/crop, code, real 3D/360 badges, colors, currency and existing customer URL. Do not invent a 360 mark; 067V has no verified panorama source. The updater must retain the same protected-region checks.
- **Ticker logo exception:** the existing 13 customer makets’ outer red trace was temporarily accepted. Do not alter those live ticker visuals during this review. New outputs must use the authentic approved Nunito O with a centered red dot and no detached or connected outer red trace.
- **Prices:** the sole source is the user's saved/closed Desktop `portfoy katalog/portfoyler.xlsx`, read-only. 080D's current baseline is 260,000 USD, but a verified future source-derived amount change must not be blocked forever by a historical literal. Currency remains USD unless separately authorized. No continuous polling; zero delta means no output/PR/publish.
- **Cancelled information drum:** PR #49's separate 068V information-drum route was rejected and cancelled. Do not continue, polish, link or roll out this design. The isolated `noindex,nofollow` test route remains outside all customer URLs unless a later cleanup request authorizes its removal. Its existence is not design acceptance.
- **PR #14 transition note below is historical:** PR #14's earlier draft/pending statements do not describe the current release. PR #15 and later PR results supersede it. Keep the later evidence sections for history.
- **Required evidence labels:** distinguish local/static, CI, main, Pages, browser render, WhatsApp client, mobile emulation and physical iPhone evidence. A successful CI/HTTP response or visible DOM element alone is not visual or device acceptance.

## Root-cause controls and current coverage — 2026-12-27

| Area | Required durable control | Status |
|---|---|---|
| Current vs historical decisions | One current summary, superseded history clearly marked; preserve the canceled drum state | Recorded here and in AGENTS.md; local detail log sync pending this turn |
| Portfolio scope | Normal data-update PR must preserve the baseline REF set; additions/removals require a separate reviewed scope-change path | Safe-branch gate/test prepared; PR #50 Portfolio validation CI `52167809141` passed; draft remains unmerged |
| Metadata and ticker | Both duplicated ticker groups must equal `caption + shareTitle + shareDescription lines` from the active manifest, preserving visible line order and rejecting stale deleted text | Safe-branch contract/test prepared; PR #50 Portfolio validation CI `52167809141` passed; draft remains unmerged |
| Cover safety | Allow only the source-verified changed area; retain photo, price-box geometry/fill, code, logo, badges and format | Existing gate retained; price-only tests cover text, box and photo |
| Panorama logo | Validate the actual approved asset's black O and one compact centered red-dot component; reject detached and connected outer red traces | Safe-branch regression tests prepared; current 13 live visuals remain unchanged |
| Price/currency | Validate positive TRY/USD source record; preserve 080D USD while allowing a legitimate future USD amount from the updater; price-text mask stays limited to glyph area | Safe-branch policy/test prepared; no workbook or live price changed |
| Canceled pilot | The drum route cannot be listed or linked from an active customer page | Safe-branch guard/test prepared; the isolated route itself remains noindex and unapproved |
| Real browser/device | Verify same-origin asset execution, actual loaded viewer/assets and functional interaction; label emulated vs physical-iPhone evidence | Existing CI is static/contract coverage; physical iPhone evidence remains outside this safe-branch check |
| Failure handling | Any invalid source, missing required asset, route/scope drift, or failed preservation test stops the release; no partial output | Existing updater/gate protections retained; exact Drive-to-ticker guard is added in this branch |

The detailed 25–27 December root-cause report was read from the user's supplied file. The full analysis is recorded locally in `work/PROJE_KARARLARI.md`; this repository summary captures the current rules and the automation status relevant to production.



## Güncel portföy üretim standardı

- Yeni üretimlerde ana referans 075V tabanlı güncel sistemdir: kullanıcının seçtiği 5D Plan/Gil mobilyalı GLB alternatifi, mobilya kaynağı seçimi, titreşim düzeltmeleri, bahçe/ağaç/çiçek standardı ve onaylı diğer işlevler korunur.
- 066V yalnızca onaylanmış arayüz ve WhatsApp kapak kararlarının referansıdır. Eski üretim şablonuna dönülmez.
- Her portföy kendi GLB'lerini, katlarını, 360° görsellerini, video/fotoğrafını, konumunu, bilgisini ve fiyatını korur. Mevcut müşteri URL yolları değiştirilmez.
- Müşteri görünümünde `Ref:` yazılmaz. Yalnız portföy kodu kırmızı, hafif yuvarlatılmış kompakt etikette beyaz ve ortalı gösterilir.
- Kat seçimi kalın siyah metin ve kırmızı alt çizgidir. Kat düğmesi gerçekten doğru katı yüklemelidir. Tek model dairelerde, kaynakta kat seçimi yoksa uydurma düğme eklenmez.
- Fiyat ve Bilgiler düğmesi kaldırılır. Kayan bilgi şeridi #FEDA24 sarıdır; onaylı Panorama O varlığı ve kırmızı merkez noktası korunur.
- Maket fiyatı tek satır siyah tutardır; kompakt #FEDA24 kart, yaklaşık 1 px eşit siyah kontur. Kartta O simgesi veya FİYAT başlığı yoktur.
- Tanıtım videosu varsa küçük görünümde sağ üstte büyütme işareti bulunur. Dokunma büyütür, kapatma aynı oynatma konumunda eski yere döndürür; dikey video kırpılmaz/esnetilmez. Video yoksa boş medya alanı/düğmesi gösterilmez.
- WhatsApp kapağında onaylı gerçek Panorama O solda; yanında dar siyah bilgi satırı; ayırıcılar orta nokta (·); bilgi metni yalnız kendi alanında otomatik sığar; sağda beyaz güncel fiyat kırmızı kutudadır. Tümü dikey ortalanır. Kapak fiyatı maket fiyatıyla aynı Excel hücresinden gelir.
- Yeşil WhatsApp önizleme başlığı yalnızca “3D ve 360° interaktif gayrimenkul sunumu” olur; tekrar eden portföy başlığı/açıklaması bulunmaz.
- Tek fiyat kaynağı Windows masaüstündeki `C:\Users\msi\Desktop\portfoy katalog\portfoyler.xlsx` dosyasıdır. Salt okunur kullanılır. Excel açık, tutarsız, erişilemez veya eksikse aktarım durur ve mevcut fiyat korunur. Sürekli yoklama yapılmaz; kullanıcı dosyayı kaydedip kapattıktan sonra tek manuel güncelleme çalıştırılır.
- Fiyat aktarımı yalnız manifestteki ve Excel'de hâlen aktif olduğu doğrulanan portföyleri kapsar. Yalnız fiyatı değişen portföyün maket fiyatı ve kapağı birlikte güncellenir. Dosya/kaynak uyuşmazlığında tahmin yapılmaz.

## Yayın kapısı

- Önizleme ve canlı aynı güncel şablon/sürümden çıkar.
- Geri dönüş noktası alınmadan ve otomatik test kapısı başarılı olmadan yayın yapılmaz.
- Tüm aktif portföylerde mevcut URL, doğru kod, Excel fiyatı, kapak/OG/Twitter metaverisi, ilgili tüm gerçek kat GLB'leri, 360° işlevi, video ve kayan yazı doğrulanır.
- Masaüstü ve telefon görünümü kontrol edilir. Dairelerde tek kat modeli varsa bu kaynak davranışı korunur.
- Herhangi bir portföy kontrolü kalırsa o portföy yayınlanmaz. Ortak şablon sorunu varsa toplu yayın durur ve çalışan canlı sürüm korunur.
- Yeni WhatsApp paylaşımı önizlemesi ayrıca doğrulanır; eski gönderilerin önbellekli önizlemelerinin değişmesi garanti edilmez.
- Gerçek Excel ve özgün medya/model kaynakları değiştirilmez; gizli dosya/bilgi yayımlanmaz.

## 27.12.2026 geçiş kaydı

- 066V ön koşulu (yeşil önizleme başlığı ve müşteri URL'si) doğrulandı.
- GitHub PR #14 taslağında ortak kapak/meta/kat/UI düzeltmeleri hazırlanmıştır. CI run 295 başarılıdır; taslak dalı main/Pages'e alınmamıştır.
- Canlı taramada 13 Excel bağlantısı açıldı. 11 villa sayfasında kat seçimi sınıfları değişti; 080D/081D sayfalarında kat düğmesi görünmüyor, tek daire modeli görünür durumda. 066V'de katlar değişiyor fakat mevcut canlı seçili kat CSS'si kırmızı alt çizgi göstermiyor; taslak düzeltme bunu hedefliyor.
- Masaüstü `Fiyatları Güncelle.lnk` hâlâ 066V'ye özel `Fiyatlari_Guncelle_066v.pyw` dosyasını çalıştırıyor. Bu yüzden toplu fiyat/kapak aktarımı tamamlanmış sayılmaz.
- Gerçek tüm medya/model yüklemeleri ve 360° noktaları, telefon testleri ve güncel kısayolun toplu güvenli işleyişi tamamlanmadı. Bu kontroller bitene kadar canlı yayına birleştirme yapılmaz.
- Durum: 13 aktif kayıt; bu geçişte 0 toplu güncellendi, 0 kontrolü tamamlandı, 13 kontrol/yayın bekliyor.


## 27.12.2026 — PR #14 geçişin son durumu

- 066V pilotu, onaylı fiyat/Drive metaverisi ve WhatsApp taze kartıyla geçti. Kullanıcı 066V’yi onayladı; yeni WhatsApp gönderimi veya onayı istenmeyecek.
- PR #14 dalındaki 13 portföy statik kapısı Portfolio validation CI 51928166267 ile geçti. Kapı manifest, fiyat/para birimi (080D: 260.000 USD), HTML meta eşleşmesi, kapak dosyası ve GLB kat kayıtlarını denetliyor.
- Ham dal CDN önizlemesi ortak betik isteğini istemci tarafından engellediğinden aday arayüzü göstermedi. Bu önizleme hatası canlı Pages uygulamasının işlevi hakkında kanıt sayılmaz.
- Canlı müşteri URL'leri, ana dal, fiyat Excel'i, Drive belgeleri ve özgün medya bu geçişte değiştirilmedi. Henüz başka portföy yayımlanmadı.
- Tam uçtan uca yayın kapısı açık: 12 diğer aktif müşteri sayfasında desktop/mobil, gerçek GLB kat yükleme, 360, video ve birleşik Excel+Drive güncelleme aracı doğrulanmadı. Bunlar gerçek güvenli aday önizlemede geçmeden o portföy yayımlanmayacak; PR #14 draft kalacak.


## 27.12.2026 — WhatsApp doğal önizleme ve Drive metni (PR #21)

- Güncel karar, önceki “tanıtım başlığını kaldır” ve birleşik açıklama görseli denemelerinin yerine geçer: mevcut portföy müşteri URL'siyle doğal WhatsApp/Open Graph kartı kullanılır. Kapak ve müşteri bağlantısı çalışır/tıklanabilir kalır. Beyaz açıklama panelli birleşik görsel kullanılmaz; başlıksız meta varyantı eklenmez.
- Her aktif portföyün başlık metası, güncel eşleşen Drive detay belgesinin ilk satırı; açıklama metası kalan satırları aynı sırada ve aynı metinle taşır. Manifestteki `shareTitle` / `shareDescription` ile sayfadaki HTML, OG, Twitter ve düz açıklama alanları birlikte eşlenir. Satırlar eklenmez, çıkarılmaz veya yeniden sıralanmaz.
- WhatsApp kartında meta başlığını kalın göstermesi ve yeşil müşteri URL'sini ayrıca göstermesi istemci davranışıdır. Başlığı kaldırarak veya URL'yi bozarak bunu gizlemeye çalışmayın. Eski gönderilerin önbelleği değişmez; yeni paylaşımda oluşan sonuç ayrıca kontrol edilir.
- Gerçek WhatsApp Web / “Kendim” konuşmasında mevcut 024V 08:27 örneği doğal kartı gösterdi: portföy kapak görseli, 3D/360° işaretleri, sarı şerit/Panorama O, yedi güncel Drive satırı ve tıklanabilir mevcut müşteri bağlantısı. Bu PR için yeni WhatsApp mesajı gönderilmedi. Bu kanıt masaüstü WhatsApp Web içindir; iPhone’da yeni paylaşımın görünümü ayrıca doğrulanmış sayılmaz.
- PR #21 (`f82eb092`, manifest hizalama ek commit’i `f9c0aa7a`) güncel Drive metinlerini 024V, 066V, 067V, 068V, 080D ve 081D sayfa metasına/manifestine eşitledi. Diğer yedi aktif sayfanın metası kaynakla zaten eşleşiyordu. Yalnız yedi kaynak metni/manifest dosyası değişti; hiçbir müşteri URL yolu, kapak varlığı, fiyat, model, video, 360° dosyası veya sayfa gövdesi değiştirilmedi.
- Son birleştirme: `eec7d98e68e928b7d195795d512311091a23b06e`; Portfolio validation CI `52067232367` başarılı; Pages yayını `52067405642` başarılı. Gerçek 024V WhatsApp kartı görüldü; diğer on iki portföy için tek tek yeni mesaj gönderimi veya taze WhatsApp önbellek doğrulaması yapılmadı.


## 28.12.2026 — PR #21/#22 sonrası 024V, ortak arayüz ve fiyat kısayolu

- PR #21 ve #22 ile onaylanan değişiklikler korunur. Sonraki yayınlar bu bazın üstüne yapılır; onaylı kapak, kaynak dosya, GLB veya müşteri rotası gereksiz yere yeniden üretilmez.
- PR #23, 024V ortak arayüz mobil aralık düzeltmesini içerir. Kırmızı portföy kodu ile başlık arasında 9 px boşluk; kat etiketleri 2 px aralıkla, kat sayısına göre ortalanmış bir grup olarak durur. Fiyat-video hizasına dokunulmadı. 066V dosyası değiştirilmedi. 390 CSS px Chromium emülasyonunda kontrol edildi; fiziksel iPhone’da doğrulama yapılmış sayılmaz.
- PR #24, 024V için taze paylaşım rotası ekler: `program/share/ref-024v-wa-20261228.html`. Bu rota mevcut makete gider ve güncel OG/description metalarını taşır. Doğal WhatsApp yeşil kart düzeni korunacak; beyaz açıklama paneli kullanılmayacak. Kapak varlığı mevcut 024V görselidir; 3D/360° işaretleri ve sarı şerit içerir.
- Gerçek WhatsApp Web masaüstü “Kendim” kontrolünde 10:14’te paylaşılan taze rota, kapaklı kart yerine alan adı/açıklama kutusu ve tıklanabilir URL olarak göründü. URL’ye tıklama doğru 024V maketini açtı; başlık, katlar, 360° metni ve 21.000.000 TL yüklendi. Bu nedenle tıklanabilir URL doğrulandı, fakat yeni WhatsApp kartında kapak görseline tıklama doğrulanmadı. Önceki 09:34 mesajındaki kapaklı kart yeni rota için kanıt değildir. WhatsApp istemcisi OG görselini bastırabilir veya önbellekleyebilir; metadata, görsel görünmesini garanti etmez.
- Diğer 12 aktif müşteri sayfası (065V, 066V, 067V, 068V, 070V, 071V, 072V, 074V, 075V, 076V, 080D, 081D) temiz Chromium oturumlarında URL/kod/GLB yükleme yönünden kontrol edildi. Bu kontroller WhatsApp’ın 12 taze paylaşım önizlemesini veya kapak tıklamasını kanıtlamaz. 066V korunur; yeniden WhatsApp gönderisi yapılmaz.
- Telefon istemcisi, WhatsApp iPhone görüntüsü ve WhatsApp’ın kendi başlık/açıklama kırpma sınırları bu geçişte garanti edilemez. Masaüstü WhatsApp Web görünümü telefondaki görünüm yerine kabul edilmemelidir.
- Masaüstü `Fiyatları Güncelle.lnk` mevcut `Fiyatlari-Guncelle.ps1` sarmalayıcısına ve güncellenmiş `multi_portfolio_updater.py` akışına bağlıdır. Kaynak Excel ve eşleşen Drive ayrıntıları salt okunur alınır; yalnız değişen aktif portföy çıktıları hazırlanır. Değişiklik yoksa dal/PR/yayın oluşturulmaz. Değişiklik varsa PR kontrolleri başarılı olmadan merge/Pages yayını yapılmaz; 080D 260.000 USD koruma kuralı sürer.
- Güncel gerçek kaynaklarla no-op çalıştırması tamamlandı: 13 Excel/Drive eşleşmesi okundu, değişen fiyat 0, değişen Drive metaverisi 0, hazırlanan dosya 0; hiçbir PR veya yayın yapılmadı. 080D değeri 260.000 USD olarak doğrulandı. Gerçek fiyat/Drive değeri değiştirilmedi.
- Değişiklikli senaryonun otomatik PR→CI→merge→Pages yolu bu turda gerçek kaynak değişikliği olmadığı için uçtan uca tetiklenmedi. Bu durum başarılı kabul edilmez; yalnız no-op güvenlik kapısı ve kod derleme/statik kontrolü doğrulanmıştır.
- Sonuç: PR #23 ve #24 yayınları başarılıdır. WhatsApp kartında yeni kapak görünmesi bekleyen gerçek müşteri ekranı engelidir; URL ile makete geçiş çalışır. Ortak UI masaüstü Chromium emülasyonunda geçti, fiziksel iPhone kontrolü beklemededir. Fiyat kısayolunun no-op güvenliği geçti; değişiklikli yayın akışı henüz çalıştırılmadı.


## 2026-12-27 root-cause regression branch — not merged

- Safe branch: `codex/root-cause-regression-gates-20261227`. It is limited to release-gate logic, unit/regression tests and project documentation. It does not modify any active customer HTML, price/config outputs, cover images, models, GLB, video, panorama, Excel or Drive source.
- Prepared controls: read the baseline active manifest and reject REF additions/removals during a normal data update; compare both duplicated ticker groups with the current manifest caption/title/detail lines; reject references to the cancelled 068V drum route; validate 080D as USD without permanently freezing its amount; strengthen the approved Panorama O asset check to require exactly one compact centered red component, rejecting detached or connected red traces.
- Tests cover active-scope equality/changes, exact duplicated ticker content and stale removed lines, the cancelled route isolation, current and changed USD examples, plus separated/connected logo traces. The existing cover box, badge and price-only protection checks are preserved. CI runs the new tests through unittest discovery and compiles the new contract module.
- This is a prepared candidate, not a live release. The PR/CI result will be recorded here after checks finish. No merge or Pages publication is authorized by the root-cause review.


## 2026-12-27 — Root-cause regression implementation update

- Local isolated test suite: `python -m unittest discover -s work/review-root-cause/program/tests -v` completed **21/21 passing**. The suite includes the new release-contract tests and expanded cover-protection tests. This is local evidence only; draft PR #50 validation run `52167809141` passed on head `32a37b3e4b2a256e051bafe2b0a93548731d2865`; no merge or Pages publish occurred.
- Safe branch scope is release-gate/test/docs-only. It changes the release validator, a small shared contract module, tests, the workflow compile list and rule documentation. It does not change any customer HTML/route, price record, cover output, model/media, Excel or Drive document.
- The active set is compared to the base manifest rather than hard-coded as thirteen. Both ticker groups are checked against current manifest text/order, price currency is validated without freezing 080D's amount, the canceled information-drum route is blocked from active links, and future approved Panorama O assets reject detached or extended red traces.
- No merge or Pages publish has occurred. Keep PR draft/unmerged until CI and changed-file scope are reviewed; the existing 13 customer portfolios remain untouched.


- Remote PR #50 check result: Portfolio validation run `52167809141` completed successfully; check `validate` passed. One non-blocking GitHub Actions warning reports actions/checkout@v4, setup-node@v4 and setup-python@v5 currently forced from Node.js 20 to Node.js 24. The PR remains draft and unmerged, so no Pages deployment was triggered.
