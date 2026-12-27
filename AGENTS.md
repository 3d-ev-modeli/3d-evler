# Üretim ve yayın talimatları

1. Yeni portföylerde 075V tabanlı güncel GLB/peyzaj/mobilya seçimi/titreşim düzeltme sistemini koru. 066V eski üretim şablonunu kopyalama; yalnız en son onaylı arayüz/kapak kararlarını taşı.
2. Her portföyün kendi varlıklarını, verisini ve müşteri URL'sini koru. `Ref:` yazma; kodu kompakt kırmızı-beyaz rozet olarak göster.
3. Seçili kat kalın siyah ve kırmızı alt çizgili olmalı; her gerçek kat test edilmeden hazır sayılmaz. Tek katlı daireye kaynakta yoksa düğme uydurma.
4. Fiyatı yalnız `C:\Users\msi\Desktop\portfoy katalog\portfoyler.xlsx` kaynağından salt okunur al. Dosya açıkken, fiyat/portföy satırı belirsizken veya kaynağa erişilemezken hiçbir fiyat/kapağı yazma.
5. Fiyatları sürekli yoklama. Kullanıcının tek manuel komutuyla yalnız aktif ve değişen fiyatları maket ile WhatsApp kapağına aynı Excel hücresinden uygula. Değişiklik yoksa 0 yaz; hata olursa eski değeri koru.
6. Taslak/önizleme ve canlı aynı sürümü kullanmalı. Ayrı dekoratif HTML'yi işleyen maket gibi gösterme.
7. Yayından önce rollback noktası ve otomatik yayın kapısı şarttır: kod rozeti, seçili kat görünümü/yükleme, gerçek fiyat, kapak ve OG/Twitter metaverisi, sarı kayan şerit/O, video büyüt-küçült, 360° ve telefon/masaüstü kontrolü.
8. Kapı herhangi bir portföyde veya ortak şablonda başarısızsa canlıya alma; ilgili portföyü yayınlama ve çalışan sürümü koru.
9. Mevcut desktop `Fiyatları Güncelle.lnk` yalnız 066V scriptine bağlıdır; toplu fiyat aracı olarak çalıştırma veya kapsamını doğrulanmadan değiştirme.
10. PROJE_KARARLARI.md'deki güncel karar ve durum kaydını yeni üretimlerde zorunlu referans al; eski kararlar yalnız geçmiş kayıt olarak kalır.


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

## 2026-12-27 approved cover strip rollout and preservation gate

- The approved 068V sample is `work/active-portfolio-rollout-20261227/cover-strip-approval-pilot/068v-cover-strip-sample.jpg`. The production layout uses each portfolio's current photo and code badge, supported 3D/360 marks, existing Panorama O and price, plus a larger regular-width/regular-weight Arial location/site label on `#FEDA24`. Yellow-strip text is district · neighborhood · optional site only. Room count and listing type stay in the Drive detail and are omitted from the strip.
- Preserve each active portfolio's own photograph, source crop, code badge, logos, supported feature badges, price and currency. Never add 360 to 067V because no panorama source is registered. 067V has real GLB floors; its cover gets only the 3D badge. Keep 080D at 260,000 USD and 067V at 11,175,000 TL.
- The release gate compares each changed cover with the exact base-branch image. Only the yellow-strip text/price region may change; image dimensions, photograph, code, Panorama O, red price box and existing 3D/360 regions are protected. The approved one-time 067V addition may alter only the 3D badge rectangle; 360 remains absent. Badge pixels are checked in addition to filenames. A changed photo, logo, code, badge or unsupported 360 state fails CI.
- Cover generation uses `program/tools/approved_cover_renderer.py`; preservation/badge checks use `program/tools/cover_protection.py`; release enforcement is `program/tools/active_portfolio_release_gate.py`; regression tests are `program/tests/test_cover_protection.py`. CI checks out full Git history so it can compare each candidate with main.
- The desktop updater uses the same renderer and cover gate from sibling files `work/active-portfolio-rollout-20261227/approved_cover_renderer.py` and `work/active-portfolio-rollout-20261227/cover_protection.py`. On an actual price change it starts from the currently published branded JPEG; it must not use the old raw-photo cover generator. It updates only the strip's location/price while protecting photo/code/logo/badges. Excel and Drive stay read-only. If the current branded JPEG or badge state cannot be validated, stop before any atomic output/PR.
- Blank Excel Koordinat cells mean no Maps button. A later validated coordinate is synced by the same one-click updater; PR #44 coordinate coverage plus current no-op PlanOnly are the reference. Never infer coordinates.
- Local verification: `python -m unittest discover -s program/tests -v`, `python -m py_compile program/tools/drive_import.py program/tools/active_portfolio_release_gate.py program/tools/cover_protection.py program/tools/approved_cover_renderer.py`, and `python program/tools/active_portfolio_release_gate.py`. Do not claim CI/live acceptance until the PR checks and Pages verification finish.
- A cover-only publication must preserve every existing `sharePath` and viewer iframe URL. `og:image`, `og:image:secure_url`, and `twitter:image` must point at the same decodable JPEG. No WhatsApp message or Status is sent by cover publication; physical iPhone rendering needs separate user-side checking.
