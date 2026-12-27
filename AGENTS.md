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
