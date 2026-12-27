# Proje Kararları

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
