# 3D Ev Turu

Yeni portföyler için görsel ve etkileşim standardı [REFERANS_078D.md](REFERANS_078D.md) dosyasında tanımlıdır. 078d’nin yayımlanmış müşteri sayfası ve model ayarları referans olarak korunur.

## Portföy maket sayfası

- Ana sayfa GLB modeli, modelde bulunan katları, kullanıcı yerleştirdiği 360 fotoğrafları ve okları gösterir.
- Villalarda birden fazla kat bulunur. Zemin kat GLB’si 078d referansındaki bahçe, çiçek ve zemin düzenini taşır; kat seçimi görünür kalır.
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

081d’de onaylanan fiyat içermeyen kayan yazı ve “Fiyat ve Bilgiler” düğme adı aşağıdaki mevcut portföy paylaşım sayfalarına da uygulandı. Yalnızca paylaşım HTML’si değiştirildi; 3D maket, GLB, render, 360° fotoğraflar, ok yerleşimleri ve ölçüler korunur.

- 065v — `share/test-065v-tam-ekran-video.html`
- 066v — `share/ref-066v-v4.html`
- 067v — `share/ref-067v-a8bb277ed5d0.html`
- 068v — `share/ref-068v-20261209.html`
- 078d — `share/ref-078d-bab04c1ea8c8.html`
- 080d — `share/ref-080d-20261210.html`

Her kayan yazı ilgili Drive bilgi belgesindeki ilan maddelerinden oluşturulur; para birimi/fiyat satırı alınmaz. Kırmızı daire içinde `i` işareti, maddeler arasında `·`, okunaklı Segoe UI ve kesintisiz sağdan sola akış kullanılır. Düğmenin “Fiyat ve Bilgiler” seçeneği o portföyün kendi Drive/Docs belgesini açar.

Kayan yazı metni HTML’ye kopyalanır; Drive belgesi değişince otomatik yenilenmez. Belgedeki fiyat ve diğer bilgilerin güncel haline düğmeden ulaşılır. Kayan yazı metni değişecekse ilgili paylaşım HTML’si ayrıca güncellenir.