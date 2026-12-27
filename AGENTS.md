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
