# Üretim ve yayın talimatları

1. Yeni portföylerde 075V tabanlı güncel GLB/peyzaj/mobilya seçimi/titreşim düzeltme sistemini koru. 066V eski üretim şablonunu kopyalama; yalnız en son onaylı arayüz/kapak kararlarını taşı.
2. Her portföyün kendi varlıklarını, verisini ve müşteri URL'sini koru. `Ref:` yazma; kodu kompakt kırmızı-beyaz rozet olarak göster.
3. Seçili kat kalın siyah ve kırmızı alt çizgili olmalı; her gerçek kat test edilmeden hazır sayılmaz. Tek katlı daireye kaynakta yoksa düğme uydurma.
4. Fiyatı yalnız `C:\Users\msi\Desktop\portfoy katalog\portfoyler.xlsx` kaynağından salt okunur al. Dosya açıkken, fiyat/portföy satırı belirsizken veya kaynağa erişilemezken hiçbir fiyat/kapağı yazma.
5. Fiyatları sürekli yoklama. Kullanıcının tek manuel komutuyla yalnız aktif ve değişen fiyatları maket ile WhatsApp kapağına aynı Excel hücresinden uygula. Değişiklik yoksa 0 yaz; hata olursa eski değeri koru.
6. Taslak/önizleme ve canlı aynı sürümü kullanmalı. Ayrı dekoratif HTML'yi işleyen maket gibi gösterme.
7. Yayından önce rollback noktası ve otomatik yayın kapısı şarttır: kod rozeti, seçili kat görünümü/yükleme, gerçek fiyat, kapak ve OG/Twitter metaverisi, sarı kayan şerit/O, video büyüt-küçült, 360° ve telefon/masaüstü kontrolü.
8. Kapı herhangi bir portföyde veya ortak şablonda başarısızsa canlıya alma; ilgili portföyü yayınlama ve çalışan sürümü koru.
9. Kullanıcı tek manuel güncelleme komutunu çalıştırır; güncel masaüstü wrapper ve çoklu updater tüm aktif manifest eşleşmelerini kullanır, Excel/Drive'a yazmaz ve sıfır değişiklikte PR/yayın yapmaz. Eski 066V-only script kısayolu güncel değildir.
10. Repo içindeki `PROJE_KARARLARI.md` bu deponun güncel karar/standart kaynağıdır. Eski bölümdeki çelişkili kararlar `superseded/historical` olarak okunur; güncel bölüm önceliklidir.


## Current accepted state — 2026-12-27 (supersedes earlier transitional notes)

- The root repository `PROJE_KARARLARI.md` is the canonical source for current repository standards. The local Codex work log may hold detailed evidence, but must mirror current accepted/rejected decisions and must not conflict with this file.
- The accepted 13 customer portfolios remain unchanged for the root-cause review. No model, GLB, 360/video source, cover, price, Excel/Drive source, or customer route may be changed as part of regression-gate work.
- Current WhatsApp standard is the natural customer link card with current Drive detail text. White composite information images and titleless metadata variants are cancelled. WhatsApp client-render limits are not controllable via metadata; do not claim rendering acceptance without that client evidence.
- Current cover strip standard is the approved 068V-based layout: original Panorama O at left, location + optional site in readable regular-width text, current price at right. Keep each cover's photo, code, supported badges, price/currency and route. 067V has no verified 360 source. 080D currently reads 260,000 USD; do not convert currency or freeze a legitimate source-derived amount change forever.
- The existing 13 ticker-logo appearance has a temporary accepted outer-red-trace exception. Do not edit those active pages in this regression task. New output must use the approved Nunito O asset and reject detached or connected outer-red traces.
- PR #49's separate 068V information-drum test route was rejected and cancelled. Do not develop, apply, or roll it out. The noindex route is isolated from all customer links and remains only as historical test output unless a later cleanup request is made.
- PR #14 transitional notes below are historical and superseded by PR #15 and later accepted releases; their draft/pending language is not the current release status.
- The current root-cause regression branch is release-gate/test/docs-only and must remain unmerged unless explicitly approved after checks. It must never trigger GitHub Pages deployment or change customer paths.


## 27.12.2026 güncel geçiş sonucu

- 066V onaylı WhatsApp başlık/açıklama ve fiyat/Drive aktarımı korunur. Kullanıcı artık 066V için başka WhatsApp mesajı gönderilmesini istemiyor; yeniden gönderim yapılmaz.
- PR #14 dalındaki paylaşılan arayüz, 13 aktif portföy manifesti, fiyat/metaveri ve kapak kontrolleri yenilendi. Portfolio validation CI 51928166267 başarılıdır (13 benzersiz kayıt, meta/fiyat/kapak/GLB kayıt kapısı).
- Dal önizlemesinde raw.githack.com ortak UI script isteğini istemci tarafında engelledi; bu yüzden bu sunucudaki görünüm eski düğmeyi gösterdi ve aday uygulamanın gerçek Pages davranışı olarak kabul edilmedi. Main/Pages'e merge veya canlı dağıtım yapılmadı.
- Bu CI gerçek müşteri URL'sinde GLB indirme/yükleme, 360 etkileşimi, video, mobil görünüm veya branch sürümünün işlevini kanıtlamaz. Çoklu Excel+Drive masaüstü güncelleme kısayolu da henüz doğrulanmış değildir. Herhangi bir aktif portföyü canlıya almadan önce gerçek ve güvenli branch önizlemesinde bu kontroller gerekir; başarısız/kanıtsız portföy yayımlanmaz.
- Kaynak Excel'in 080D değeri 260000 USD'dir. PR dalındaki fiyat/kapağı 260.000 USD olarak düzeltildi; diğer fiyatlar kendi TRY para biriminde kaldı. Kaynak Excel salt okunur kalır.


## 27.12.2026 — En son WhatsApp paylaşım kuralı

- Doğal WhatsApp/Open Graph önizlemesini ve var olan müşteri URL'sini koru. Kapak üstüne/beyaz panele açıklama basan birleşik görsel kullanma; başlığı kaldıran meta varyantı üretme.
- Her eşleşen güncel Drive detay belgesinin ilk satırı doğal kartın başlık metası, kalan satırlar açıklamadır. Kelime, noktalama, satır sırası ve içeriği değiştirme; `program/config/active-portfolios.json` ile ilgili HTML OG/Twitter/plain description alanlarını eşit tut.
- WhatsApp başlığı kalın gösterip uzun URL alanını ayrı gösterebilir; bu istemcinin davranışıdır. Başlığı veya tıklanabilir linki bozarak bu biçimi saklama. Gönderilmiş kart önbelleği geriye dönük yenilenmez.
- Gerçek WhatsApp Web’de 024V mevcut kartı masaüstünde yedi kaynak satırı, mevcut kapak ve tıklanabilir URL ile görüldü. PR #21 metadata/manifest eşitlemesi merge edildi; Pages CI başarılı. Bu, yeni her portföy mesajının taze WhatsApp önizlemesinin sınırlarını veya fiziksel iPhone görünümünü kanıtlamaz. Bu görev için yeni mesaj gönderilmedi.
- Kapak, logolar, fiyat, medya ve müşteri rotasına metadata işi sırasında dokunma. Source files/elements test edilirken kendi mevcut eşleşmelerini koru. Eski yeşil başlık kuralı ve beyaz/kompozit panel pilotları geçersizdir.


## 28.12.2026 güncel geçiş kararı

- PR #21 ve #22 onaylı temeli koru. PR #23: 024V mobil ortak UI’de kod-başlık aralığı 9 px, katlar arası aralık 2 px ve kat grubu ortalıdır. Fiyat-video hizası ve 066V değişmez. Bu 390 CSS px Chromium kontrolüdür, fiziksel iPhone kanıtı değildir.
- PR #24 024V paylaşım rotası `program/share/ref-024v-wa-20261228.html` olarak günceldir. Doğal WhatsApp yeşil kart hedefini koru; beyaz açıklama paneli yok. Kapakta 3D/360° işaretleri ve sarı şerit vardır. Yeni linkin gerçek WhatsApp Web mesajı kapak resmi göstermedi; URL tıklaması doğru 024V maketini açtı. Kapak tıklaması, iPhone WhatsApp görünümü ve diğer 12 portföyün taze WhatsApp kartları doğrulanmadı. WhatsApp istemci sınırını/önbelleğini meta etiketleri garanti edemez. Mevcut 066V için yeni WhatsApp gönderme.
- Masaüstü `Fiyatları Güncelle` kısayolu salt-okunur Excel/Drive okur, yalnız değişen aktif portföy çıktısını hazırlar ve sıfır değişiklikte PR/yayın yapmaz. Değişiklik halinde PR kontrolleri başarılı olmadan yayın yoktur. 080D 260.000 USD korunur. Bu turda gerçek kaynak değerleri değişmedi: 13 eşleşme okundu, fiyat/meta değişikliği ve hazırlanmış dosya 0; hiçbir yayın yapılmadı. Değişiklikli PR→CI→merge→Pages senaryosu çalıştırılmadı, dolayısıyla onu kanıtlanmış sayma.
- 12 diğer portföyün canlı Chromium URL/portföy kodu/GLB kontrolleri WhatsApp tıklanabilir kapak testi yerine geçmez. Sonuçları ve kapsamı `PROJE_KARARLARI.md` içindeki 28.12.2026 kaydında tut.


## 076V 360° source and cover-only change rule

- The original 076V 360° photos are on the user's Desktop at `C:\\Users\\msi\\Desktop\\portfoy katalog\\portföy glb 360 kapak\\Villa\\076v\\360 fotoğraflar`, in the `bodrum`, `zemin`, `1. kat`, and `2. kat` subfolders. This is the source-of-truth; do not attribute the photos to Drive.
- The 076V panorama system is already installed and working. A missing 360° WhatsApp cover badge is a cover-only change. Do not edit, move, regenerate, or re-link source photos, panorama config/data, GLB/model, or customer route.
- Use the approved 360° badge art and placement from the 066V cover. Preserve all other 076V cover elements, photo crop, price, title, 3D badge, yellow banner, Panorama O, and the existing customer URL. If cache freshness requires it, add a versioned image and update only its existing cover image references.
- This source clarification supersedes earlier notes that 076V's panorama source was unknown; it does not authorize changes to its working panorama system.

## 2026-12-27 approved cover rollout and preservation gate

- The approved 068V sample is `work/active-portfolio-rollout-20261227/cover-strip-approval-pilot/068v-cover-strip-sample.jpg`. Keep each portfolio's own current photo/crop, code, existing Panorama O, price/currency and supported 3D/360 badges. The yellow strip uses `#FEDA24`, the original O at left, and readable regular-width Arial location text: district · neighborhood · optional site. Omit room count and listing type; those remain in the Drive details.
- 067V has real GLB floors but no verified panorama source. Its cover may show 3D only; never add 360 without an actual source. Keep 067V at 11,175,000 TL and 080D at 260,000 USD.
- Before release, compare every changed cover to its exact base image. Protect photo, crop, code, Panorama O, red price/currency box and supported badge areas. Detect actual badge pixels rather than trusting filenames. A missing badge or an unexpected protected-pixel change blocks the entire batch.
- Shared cover tools: `program/tools/approved_cover_renderer.py`, `program/tools/cover_protection.py`, `program/tools/active_portfolio_release_gate.py`, tests in `program/tests/test_cover_protection.py`. CI fetches full history for base-cover comparison. Windows production uses Arial; CI may use a system sans only for synthetic renderer tests.
- The real desktop updater must use the same renderer and protection gate from sibling files `work/active-portfolio-rollout-20261227/approved_cover_renderer.py` and `work/active-portfolio-rollout-20261227/cover_protection.py`, starting from the current branded JPEG. Never regenerate from a raw Drive photo for a price-only update. Excel/Drive remain read-only; any invalid asset or failed gate stops before atomic outputs/PR.
- The updater also reads Koordinat from the authoritative Excel. Blank/invalid coordinates hide the Maps control; later valid values are synced on the next manual run. Never infer or substitute coordinates.
- Local gate commands: `python -m unittest discover -s program/tests -v`; `python -m py_compile program/tools/drive_import.py program/tools/active_portfolio_release_gate.py program/tools/cover_protection.py program/tools/approved_cover_renderer.py`; `python program/tools/active_portfolio_release_gate.py`. Publication also requires CI, unchanged sharePath/iframe targets, matching decodable JPEG og:image/secure_url/twitter:image, then Pages verification. WhatsApp client rendering and physical iPhone display are separate checks.
## 2026-12-27 066V cover typo and future Panorama mark gate

- Current 13 live maket ticker logos were accepted temporarily with their existing outer red trace for this task. Do not edit these existing maket UI assets in this 066V cover-only release.
- New maket output must use the approved `program/media/panorama-o-nunito-approved.png` asset: black Nunito O with only the centered red dot, no outer red trace or duplicate overlay. The release gate verifies transparent outer corners, black O pixels, and a centered-only red pixel component. Common UI replacement must use `replaceChildren(im)` so a prior geometric ring or duplicate layer cannot remain.
- 066V's only visual correction is the yellow-strip label on the existing customer route: clear from x=96 through the price area, then draw `Silivri · Selimpaşa` once with the shared 068V-style Arial regular label beginning at x=129. This clears the old leading `Si` while preserving the Panorama O. The gate rejects any dark pixels in the x=96–128 clearance band and requires the exact manifest caption in the image-alt metadata.
- The corrected cover is a versioned 1200×779 JPEG. Preserve 066V photo, crop, code, 3D/360 badges, red price box/currency, logo, iframe target, customer route, and all other portfolio outputs. Compare the new image against its exact base cover; preserve all protected pixel regions and assert unchanged price/currency and badge state.
- The one-click updater remains read-only against the authoritative workbook and Drive Docs. It reads price, detail/ticker text and coordinate; changed outputs are prepared atomically. A valid coordinate adds/updates the Maps button, blank removes it; no source write or partial publication. If GitHub/network is unavailable, report a clear error and keep prior outputs.
- New cover/O regression checks are in `program/tools/cover_protection.py`, `program/tools/active_portfolio_release_gate.py`, and `program/tests/test_cover_protection.py`. See the dated 066V correction entry in `work/PROJE_KARARLARI.md` for the release result.
