# 3D Ev Turu

Yeni portföyler için görsel ve etkileşim standardı [REFERANS_078D.md](REFERANS_078D.md) dosyasında tanımlıdır. 078d’nin yayımlanmış müşteri sayfası ve model ayarları referans olarak korunur.

## Portföy maket sayfası

- Ana sayfa GLB modeli, modelde bulunan katları, kullanıcı yerleştirdiği 360 fotoğrafları ve okları gösterir.
- Villalarda birden fazla kat bulunur. Zemin kat GLB’si 078d referansındaki bahçe, çiçek ve zemin düzenini taşır; kat seçimi görünür kalır.
- Dubleks dairelerde daire1.glb ve daire2.glb, 1. Kat ve 2. Kat olarak görünür; bahçe/zemin kat zorunluluğu yoktur.
- Sayfaya fiyat, PDF/katalog, harita, drone, normal fotoğraf galerisi veya video düğmesi eklenmez.
- Bilgi işareti iki seçenek açar: Tanıtım Videosu ve Detaylı Bilgiler.
- Video, Drive önizlemesinde tam ekran açılır. Üstteki opak Kapat düğmesi iki seçenekli bilgi kutusuna döndürür.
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
