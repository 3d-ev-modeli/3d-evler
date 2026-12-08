# 3D Ev Turu

Yeni portföyler için görsel ve etkileşim standardı [REFERANS_078D.md](REFERANS_078D.md) dosyasında tanımlıdır. 078d’nin yayımlanmış müşteri sayfası ve model ayarları referans olarak korunur.

## Portföy maket sayfası

- Ana sayfa GLB modeli, modelde bulunan katları, kullanıcı yerleştirdiği 360 fotoğrafları ve okları gösterir.
- Villalarda birden fazla kat bulunur. Zemin kat GLB’si 078d referansındaki bahçe, çiçek ve zemin düzenini taşır; kat seçimi görünür kalır.
- Dubleks dairelerde daire1.glb ve daire2.glb, 1. Kat ve 2. Kat olarak görünür; bahçe/zemin kat zorunluluğu yoktur.
- Sayfaya fiyat, PDF/katalog, harita, drone, normal fotoğraf galerisi veya video düğmesi eklenmez.
- Bilgi işareti iki seçenek açar: Tanıtım Videosu ve Detaylı Bilgiler.
- Bilgi düğmesi iki seçenek açar. Pencere konumu tüm yeni portföylerde 078d ile aynı responsive düzende kalır: masaüstünde ortalı, telefonda altta.
- Video için paylaşım sayfası yerel, web uyumlu MP4 kullanır. Video düğmesi Drive iframe'ine düşmez; oynatıcı kontrolleri videonun üstünde görünmez. Kapat düğmesi bilgi seçeneklerine döndürür.
- Detaylı Bilgiler kaynak Drive/Docs belgesini açar. Fiyat ve değişebilir ilan bilgileri o belgede tutulur; Excel fiyatı gösterilmez.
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
