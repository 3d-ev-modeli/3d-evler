# 078d video, doku ve ışık referansı

Bu dosyadaki önceki deneme notları ve eski Excel alanı açıklamaları artık kural değildir. Yeni GLB işlerinde [078d referans standardı](REFERANS_078D.md) ve 078d’de onaylanan görünüm esas alınır.

- Modeldeki malzeme ve dokular GLB’den korunur; düşük kaliteli yedek render/önizleme ile müşteri sayfası üretilmez.
- Işık, gölge ve doku sonucu 078d kalitesinde kontrol edilir.
- Fiyat Excel’den alınmaz ve model ekranında gösterilmez.
- Video ve detay belgesi bağlantıları, yeni paylaşım sayfasındaki iki düğmeye bağlanır.
- Video yerel web MP4'ü üzerinden oynatılır; oynatma/arama/ses kontrolleri videonun üzerine bindirilmez. Drive önizlemesi video oynatıcı olarak kullanılmaz.
- Kapat düğmesi video alanının dışında erişilebilir kalır ve iki seçenekli bilgi penceresine döndürür.
- Yerel MP4 oluşturulamazsa paylaşım sayfası Drive iframe'iyle üretilmez; aktarım belirgin hatayla durur.

## Render sorunlarını ayırma

- Duvar köşelerindeki titreme, 5DPlan'ın açıklamasına göre çakışan/üst üste gelen duvar yüzeylerinden kaynaklanır. Yeni exporter düzeltmesi yayınlandıktan sonra GLB yeniden dışa aktarılır ve duvar birleşimleri karşılaştırılır.
- Zemin parlaması ayrı incelenir: roughness ve diğer malzeme haritaları, UV tekrarları, doku çözünürlüğü ve sahne ışığı her katta kontrol edilir. Sadece 1. katı görmek yeterli değildir.
- Blender'da ışık/renk ayarları sabit tutulur; karşılaştırma aynı kamera ve görüntüleme ayarlarıyla yapılır. Kaynak GLB düzelmeden renderı tekrar tekrar işlemeye başlanmaz.
