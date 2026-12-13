# 3D Ev Turu

Yeni portföyler için görsel ve etkileşim standardı [REFERANS_078D.md](REFERANS_078D.md) dosyasında tanımlıdır. 078d’nin yayımlanmış müşteri sayfası ve model ayarları referans olarak korunur.

## Portföy maket sayfası

- Ana sayfa GLB modeli, modelde bulunan katları, kullanıcı yerleştirdiği 360 fotoğrafları ve okları gösterir.
- Villalarda birden fazla kat bulunur. Bahçeli portföylerde zemin kat peyzajı 070v’nin ağaç ve bitki standardını izler. Kat seçimi görünür kalır.
- Dubleks dairelerde daire1.glb ve daire2.glb, 1. Kat ve 2. Kat olarak görünür; bahçe/zemin kat zorunluluğu yoktur.
- Sayfaya fiyat, PDF/katalog, harita, drone, normal fotoğraf galerisi veya video düğmesi eklenmez.
- Bilgi düğmesi iki seçenek açar: Tanıtım Videosu ve Fiyat ve Bilgiler.
- Bilgi düğmesi iki seçenek açar. Pencere konumu tüm yeni portföylerde 078d ile aynı responsive düzende kalır: masaüstünde ortalı, telefonda altta.
- Video için paylaşım sayfası yerel, web uyumlu MP4 kullanır. Video düğmesi Drive iframe'ine düşmez; oynatıcı kontrolleri videonun üstünde görünmez. Kapat düğmesi bilgi seçeneklerine döndürür.
- Fiyat ve Bilgiler seçeneği kaynak Drive/Docs belgesini açar. Fiyat ve değişebilir ilan bilgileri o belgede tutulur; Excel ve kayan yazı fiyatı göstermez.
- WhatsApp kapağında Ref, 3D ve 360° işaretleri bulunur.

## Temel dosyalar

- `index.html`: 3D görüntüleyici ve 360° işaretleri.
- `arrow-editor.html`: Kullanıcıyla birlikte 360 fotoğraf ve ok yerleşimi.
- `config/portfolios.json`: Portföy, kat, model ve işaret konumları.
- `config/video-links.json`: Portföy video ve detay belgesi bağlantıları.
- `tools/drive_import.py`: Yeni paylaşım sayfasını ve kapağı hazırlayan aktarım kodu.
- `tools/prepare_site.py`: Yalnızca güncel site dosyalarını yayın paketine alır.
- `share/test-078d-tam-ekran-video.html`: 078d tam ekran video akışının deneme sayfası; müşteri bağlantısından ayrıdır.

Eski 080d kaydı, PDF katalogları, yönetim/medya sayfası ve 064v deneme çıktıları kaldırılmıştır. Tarihî müşteri paylaşım sayfaları değiştirilmemiştir.


## 9 Aralık 2026 — bugünkü işlerden çıkarılan dersler

- Video kaynağı seçimi açıkça test edilir: yerel MP4 varsa ortak Drive medya sayfası/iframe'i onun önüne geçmemelidir. Eski bağlantılar güncellendikten sonra aynı URL'ler kullanılmaya devam eder.
- Her portföyün ana görüntüleyicisi, kanonik paylaşım sayfası, kısa/alias bağlantısı ve eski test bağlantısı ayrı kontrol edilir. Bir sayfada düzelme diğer yollara otomatik yayılmış sayılmaz.
- Bilgi düğmesinin `hidden` durumu ile CSS `display` kuralları birlikte incelenir. `display:none` kuralı, düğmenin JavaScript ile görünür yapılmasını engelleyebilir.
- Yayın kontrolü başarılı olsa bile telefondaki oynatma ayrıca doğrulanır. Tamamlandı demeden önce dağıtımın bittiği ve eski bağlantının beklenen yerel MP4 yolunu açtığı kontrol edilir; cihazdaki son doğrulama ayrı tutulur.
- 5DPlan'ın belirttiği duvar titremesi, köşelerde üst üste gelen duvar yüzeylerinden kaynaklanıyor. Düzeltme yeni GLB dışa aktarımında doğrulanır; mevcut GLB'ye Blender'da rastgele müdahale edilmez.
- Bodrum/üst kat zeminlerinin parlaması duvar çakışmasıyla aynı sorun sayılmaz. Kat başına malzeme roughness, doku, UV ve ışık ayrı karşılaştırılır; 1. kattaki iyi sonuç diğer katların düzeldiğini kanıtlamaz.

## 12 Aralık 2026 — 081d maket ekranı düzeni

Bu düzen 081d paylaşım sayfasında uygulanmış ve onaylanmıştır. Kod: `share/ref-081d-20261212-v2.html`. Değişiklikler paylaşım sayfasının katmanları ve kontrolleriyle sınırlıdır; GLB, render, duvar/zemin malzemeleri ve ölçü çizgileri değiştirilmez.

- Maket ortada kalır; video eklemek için maket yatayda kaydırılmaz. Tam ekran 3D iframe ve mevcut maket davranışı korunur.
- Portre video, ekranın sol kenarına yakın durur. Üst konumu varsa kat düğmelerinin hemen altından, kat düğmeleri yoksa başlık altından hesaplanır. Video ile “Fiyat ve Bilgiler” düğmesinin üst kenarı aynı hizada tutulur.
- Video portresi hafif gölgeli ve telefon ekranı gibi yumuşak yuvarlatılmış köşelidir. Poster ilk video karesini göstererek ilk açılıştaki siyah ekranı önler.
- Video kontrollerinde arka plan halkası olmayan kırmızı üçgen oynat işareti ve oynarken kare durdur işareti kullanılır. Kırmızı animasyonlu ekolayzer iki yanda, kontrol alanının sınırları içinde kalır.
- “Fiyat ve Bilgiler” düğmesi mevcut Google Docs/Drive bilgi belgesini açar. Fiyat ve değişebilir bilgiler o belgede güncel tutulur.
- Alt bilgi şeridi fiyatı içermez; kırmızı daire içindeki `i` işaretiyle başlar, maddeler `·` ile ayrılır ve kesintisiz sağdan sola akar. Okunaklı Segoe UI yazı tipi kullanılır.
- Kayan yazının metni paylaşım HTML’sinde kayıtlı bir kopyadır; Google Docs metni değişince kayan yazı kendiliğinden değişmez. Kayan yazı metni güncellenecekse HTML de yeniden düzenlenip aynı paylaşım yoluna yayımlanmalıdır. Fiyat kayan yazıda tutulmaz; güncel fiyat için “Fiyat ve Bilgiler” belgesi kullanılır.
- Bu 081d pilotundaki ekran düzeni başka portföylere aktarılırken onların maket/render/GLB dosyalarına dokunulmaz; yalnızca paylaşım sayfası arayüzü güncellenir.

## 12 Aralık 2026 — kayan yazı ve bilgi düğmesi uygulaması

081d'de onaylanan fiyat içermeyen kayan yazı ve “Fiyat ve Bilgiler” düğme adı, ilk kontrol örneği olarak 065v paylaşım sayfasına uygulandı. Diğer beş portföy, 065v örneği kullanıcı tarafından kontrol edilene kadar bekletilir.

- 065v — `share/test-065v-tam-ekran-video.html`
- 065v video oynat/durdur simgesi ve video gölgesi de 081d ile aynı CSS/SVG değerlerini kullanır.

Kayan yazı, ilgili Drive bilgi belgesindeki ilan maddelerinin kopyasını kullanır; para birimi/fiyat satırı alınmaz. Kırmızı daire içinde `i` işareti, maddeler arasında `·`, okunaklı Segoe UI ve kesintisiz sağdan sola akış kullanılır. “Fiyat ve Bilgiler” düğmesi 065v'nin kendi Drive/Docs belgesini açar.

Kayan yazı metni Drive belgesi değişince otomatik yenilenmez. Belgedeki fiyat ve diğer güncel bilgiler düğmeden açılan belgede görüntülenir. Kayan yazı metni değişecekse paylaşım HTML'si ayrıca güncellenir.


## 12 Aralık 2026 — kalan portföylerde maket ekranı arayüzü

081d/065v örneğinde onaylanan fiyat içermeyen kayan yazı, “Fiyat ve Bilgiler” düğmesi ve 081d ile eşleşen video oynat/durdur simgesi ile hafif video gölgesi şu mevcut paylaşım sayfalarına uygulandı: 064v, 066v, 067v, 068v, 078d ve 080d.

Her portföyün kayan yazısı, kendi Drive bilgi belgesindeki açıklama maddelerinden oluşturuldu; fiyat satırı dışarıda bırakıldı. 064v için doğrulanmış bilgi belgesi bulunmadığından yalnızca mevcut başlık bilgisi kullanıldı. Kayan yazı metni Drive belgesi değiştiğinde kendiliğinden güncellenmez; gerekirse ilgili paylaşım HTML'si ayrıca güncellenmelidir.

Bu değişiklikler paylaşım sayfası arayüzüyle sınırlıdır. GLB, render, maket geometrisi ve ölçüler değiştirilmedi. Video boyutu/konumu mevcut yerinde bırakıldı.


## Yeni portföyler için sabit maket ekranı standardı

Her yeni portföy paylaşım sayfasında 081d'de onaylanan maket ekranı düzeni temel alınır:

- Maket ekranın ortasında ve mevcut ölçeğinde kalır. GLB, render, duvar/zemin, ölçüler, oklar ve 360° yerleşimleri değiştirilmez.
- Dikey video solda kalır; kat düğmeleri varsa hemen alt hizasından, yoksa başlık altından başlar. “Fiyat ve Bilgiler” düğmesinin üst kenarı video üst kenarıyla hizalanır.
- Video telefon ekranı gibi hafif yuvarlatılmış köşeli ve hafif gölgeli olur; ilk açılışta siyah görüntü yerine ilk karesi/poster görünür.
- Oynat işareti tek başına kırmızı üçgendir, çevresinde daire olmaz. Oynarken kırmızı durdur karesi görünür; iki yandaki kırmızı ekolayzer video kontrol alanının içinde kalır.
- Kırmızı “i” simgeli, okunaklı ve sonsuz sağdan sola kayan bilgi şeridi kullanılır. Maddeler nokta ile ayrılır; fiyat şeride konmaz. Metin yalnızca portföy bilgi belgesinden alınır.
- “Fiyat ve Bilgiler” düğmesi mevcut Drive/Docs bilgi belgesini açar; değişebilir fiyat burada kalır.
- Mevcut portföy bağlantısı korunur. Yayından sonra eski bağlantı açılarak başlık, düğme, video/poster ve kayan yazı kontrol edilir.

Bu arayüz standardı yeni portföylerde varsayılan olarak uygulanır. Render veya maket değişikliği ayrı bir iş ve açık talep gerektirir.


## Portföy ve PDF tıklama sayacı

Maket raporunda yalnızca maketin başarılı açılışları sayılır ve portföy referansına göre ayrılır. Düğme ve maket içi etkileşimler bu rapora dahil edilmez. Aynı sayfa oturumunda kat değiştirmek tek giriş sayılır; portföyü yeniden açmak yeni giriş oluşturur.

Dört WhatsApp katalog yönlendirmesi ayrıca `kaynak=pdf` olarak sayım gönderir: daire yeşil/mavi ve villa yeşil/mavi. Bu sayım, PDF dosyası Drive’da açılmadan önce katalog bağlantısının açılışını gösterir.

Sayımın yeni ziyaretlerde başlaması için bu sürümün yayımlanmış olması gerekir. Silinmiş eski rapor dışa aktarımları sayaç verisini geri getirmez; rapor ekranı/çıktısı ayrıca oluşturulup erişimi doğrulanmalıdır. Rapor düzenini kayıtlar geldikten sonra netleştireceğiz.

## Raporlama düzeltmesi - 13 Aralık 2026

- Katalog paylaşım sayfaları `/katalog?tur=daire|villa&renk=yesil|mavi` servisine yönlenir. Kayıt tamamlandıktan sonra aynı Drive dosyası açılır. Eski katalog POST istekleri de kabul edilir.
- Yeni doğrulanmış sayaç `/rapor?v=2` ile okunur (aynı Bearer yetkisi). Eski `/rapor` geçmiş ham kayıtlar içindir; yeni raporla birleştirilmez.
- Maket: yalnızca başarılı model yükleme olayı; kat değişimi ve düğmeler dahil değildir. Her yeniden sayfa açılışı sayılır, 10 saniyelik sunucu engeli yoktur.
- PDF portföy bağlantıları renk taşır. Aynı anonim tarayıcı, portföy ve renk için ilk tıklamadan itibaren 5 dakika tek etkileşim sayılır. Diğer renk veya portföy ayrı sayılır. Anonim kod sunucu alanında HttpOnly cookie ile tutulur; kişi kimliği/IP veritabanına yazılmaz.
- Renk taşımayan eski PDF kopyaları yalnızca `pdf_eski/ham_tiklama` olarak tutulur. İndirilmiş eski PDF'nin kendisini açmak ölçülemez; katalog paylaşım bağlantısından giriş ölçülür.
- Gün sınırları Europe/Istanbul 00.00'dır. Yeni ölçümün başlangıcı v2 metadata içindedir. Yayın öncesi veri geriye dönük üretilemez.
- Worker kaynak yedeği: `program/tools/report_worker.mjs`. Cloudflare `portfoy-rapor`, mevcut `DB` ve `RAPOR_ANAHTARI` bağları korunur; eski `istatistik` tablosu değiştirilmez.
- 13 Aralık canlı doğrulama girişleri test trafiğidir; organik ziyaret olarak yorumlanmamalıdır.
