# 078d Referans Standardı

078d (Beylikdüzü Adnan Kahveci · Ahenk İstanbul Satılık 2+1 Daire), yeni daire ve villa portföylerinin görsel ve etkileşim referansıdır.

## Ana maket sayfası

- 3D model ekranı sayfanın ana içeriğidir; mobilde standart görünümde açılır, kullanıcı yakınlaştırmayı kendisi yapar.
- Başlık: **BEYLİKDÜZÜ · ADNAN KAHVECİ**. Alt başlık: portföy adı ve oda tipi; ör. **Ahenk İstanbul · Satılık 2+1 Daire**.
- Referans numarası kırmızı rozet içinde görünür.
- Fiyat veya ek açıklama maketin üzerine basılmaz. Kat seçicileri, modelde bulunan katları göstermeye devam eder.
- Modelde mobilya bulunabilir. Oda adları gösterilmez.
- Işık, gölge ve doku kalitesi 078d’de onaylanan GLB/render sonucunu izler.
- Villa portföyleri birden fazla kat içerir. Zemin kat modeli bahçe, çiçekler ve çevre düzeniyle birlikte hazırlanır; yeni bahçelerin ağaç ve bitki stili için 070v referans alınır.
- Model çevresindeki gereksiz yönlendirme yazıları, kapak fotoğrafı, konum, video, galeri ve eski işlem düğmeleri eklenmez.
- 360 fotoğrafları ve giriş/kat okları kullanıcı tarafından yerleştirilir; bu işaretlerin konumları korunur.

## Bilgi ve video akışı

1. Maket üzerindeki **Detaylı Bilgi** işareti açılır.
2. Bilgi kutusunda kolay fark edilen iki geniş düğme üst üste yer alır: üstte **Tanıtım Videosu**, altta **Detaylı Bilgiler**. Masaüstünde pencere ortalanır; telefonda altta görünür.
3. Video, sayfa içinde tam ekran yerel MP4 olarak açılır. Oynatıcı kontrolleri videonun üstünde görünmez.
4. **Kapat** düğmesi erişilebilir kalır; dokununca iki seçenekli bilgi kutusuna döner.
5. Bilgi kutusundaki **Kapat** makete döner.
6. Detaylı Bilgiler, Drive/Docs üzerindeki asıl belgeyi açar. Fiyat dahil değişken bilgiler belge içinde güncellenir; Excel’den fiyat alınmaz ve makete yazılmaz.

## WhatsApp kapağı

- Portföy klasöründeki **WhatsApp kapak** görseli kullanılır.
- Aynı kapakta Ref rozeti, 3D yazısı ve 360° logosu görünür; gereksiz ikinci Ref yazısı bulunmaz.
- 360° işareti 078d’de kullanılan maketle aynı tasarım ve orandadır.

## Yeni portföy girdileri

- Portföy türü ve referansı klasör adıyla eşleştirilir.
- Villa portföylerinde birden fazla kat GLB’si bulunur ve zemin kat GLB’si bahçe/peyzaj düzenini içerir. Dairelerde modelde bulunan katlar kullanılır.
- Dubleks daire iki model katıyla gösterilebilir. `daire1.glb` ve `daire2.glb`, 1. Kat ve 2. Kat olarak görünür; `zemin.glb` veya bahçe zorunluluğu yoktur.
- Katlara göre düzenlenmiş 360 fotoğraflar ve WhatsApp kapak görseli kullanılır.
- 360 fotoğraf/ok konumları kullanıcıyla birlikte yerleştirilir.
- Video ve detay belgesi bağlantıları portföyün kaynağından alınır; video paylaşım sayfasında web uyumlu yerel MP4'e dönüştürülerek oynatılır.
- Yerel MP4 hazırlanamazsa paylaşım sayfası Drive oynatıcısına sessizce düşmez; yayın öncesi işlem hata verir.
- Yeni paylaşım sayfası bu standardı üretir; yayımlanıp kullanıcı onayı aldıktan sonra bağlantı sabit tutulur.


## 8 Aralık 2026 — tekrar eden hataları önleme ve Blender profili

- GLB işleme için render_profile.py içindeki V9-078D-REFERENCE-LOCKED-1 profili kullanılır. Sabit Blender sürümü 5.3.0’dır. Kuyruk başında sürüm uyuşmazsa işlem başlamaz.
- Profil kimliği, Blender sürümü, önizleme/bake ayarları, ham GLB SHA-256 ve çıktı GLB SHA-256 işlem manifestinde tutulur; profil dosyası işlem imzasına dahildir. Aynı ham GLB ve aynı profil için tekrar işleme yapılmaz.
- Profil dışı örnekleme/çözünürlük değerleri reddedilir. Ayar değişikliği yeni profil kimliği ve 078d ile kat kat görsel karşılaştırma gerektirir.
- Bu kilit mevcut V9 kodundaki değerleri sabitler; görüntü kalitesinin 078d ile birebir aynı olduğunu tek başına garanti etmez. Bodrum, zemin ve her üst kat web görüntüleyicide ayrı incelenir.
- Yayın öncesi kontrol sayfası kat başına ham ve işlenmiş GLB seçtirir. Ham ve işlenmiş dosyaların SHA-256 değerleri, işlenmiş GLB’nin GitHub blob kimliği ve yayımlanmış dosyayla eşleşmesi JSON kontrol kaydına yazılır. İşlenmiş GLB birebir eşleşmezse onay verilmez.
- Kontrol sayfası paylaşım sayfası ve kapak yolu benzersizliğini denetler. Mesajlaşma uygulamalarının kendi önbelleği temizlenemez; yeni paylaşım ve kapak için yeni yollar kullanılır.
- İndirilen kontrol kaydı profil kimliğini, sürümü, dosya hashlerini, otomatik kontrolleri ve kullanıcı tarafından işaretlenen görsel incelemelerini kapsar. Bu kayıt yayımlama yapmaz ve onaylı bağlantıyı değiştirmez.
- Otomatik kontroller dosya, bağlantı ve hash tutarlılığını doğrular. Işık, doku, parlama, gölge, titreme, ölçüler, bahçe ve ok/360 konumları her katta insan gözüyle incelenir.
- 5DPlan GLB’ye ölçü çizgilerini aktarmadıysa sonraki aşamalar bunları geri getiremez. Ölçü kontrolü yayın öncesi zorunludur.
- 066v ve müşteriye gönderilmiş portföyler geriye dönük değiştirilmez. Yeni çalışma ayrı taslakta doğrulanır; onaylı bağlantı ancak açık onayla güncellenir.
- Blender ile başlatılan her Python adımı, render_profile.py içeri alınmadan önce kendi script klasörünü modül arama yoluna ekler. Profil import hatası olursa kaynak dosyalar ve eski onaylı çıktılar korunur; hata loglanır.
- GLB bake doğrulaması tüm materyallerin unlit olmasını şart koşmaz; cam ve korunmuş PBR materyaller bu dışında kalabilir. Profil/örnek sayısı, geometri bütünlüğü, harici görsel bulunmaması ve çıktı hash’i denetlenir.
- Başarısız veya kısmi çıktı müşteri klasörüne kopyalanmaz. Yeniden deneme ayrı sonuç klasörüne yazılır; kaynak GLB üzerine yazılmaz.


## 9 Aralık 2026 — render ve paylaşım dersleri

- Bir HTML sayfasında oynatıcıyı düzeltmek diğer URL yollarını düzeltmiş sayılmaz. Ana görüntüleyici, kanonik/alias paylaşım sayfası ve eski test adresleri yayın öncesi listelenip kontrol edilir.
- Bilgi düğmesinin görünürlüğünde JavaScript `hidden` durumu ve CSS `display` kuralları birlikte değerlendirilir.
- Duvar titremesi, 5DPlan'ın bildirdiği üzere duvar köşelerinde üst üste gelen yüzeylerden kaynaklanır. Kaynak model güncellendikten sonra GLB yeniden dışa aktarılır ve duvar birleşimleri kontrol edilir.
- Kat zeminlerindeki parlama ayrı sorundur; duvar geometrisinin düzeldiği bilgisi zemin yansımalarının da düzeldiğini kanıtlamaz. Roughness, doku/UV ve ışık bodrum, zemin ve üst katlarda ayrı karşılaştırılır.


## 9 Aralık 2026 — onaylı yumuşak güneş ve sıva profili

- 068v’de kullanıcı tarafından onaylanan `soft-sun-plaster-v1` profili yeni modern portföy aktarımlarında başlangıç görünüşü olarak uygulanır. Mevcut portföy kayıtlarına geriye dönük eklenmez.
- Güneş/gölge değerleri: current lighting, gerçek zamanlı gölge açık, hemisphere 1.25, key 2.0, fill 0.35, shadow intensity 0.45, shadow radius 4. Bu radius 068v’de beğenilen gölgeleri bir miktar daha yumuşatır.
- Sıva yüzey değerleri: `PaintedPlaster017` için malzeme rengi 1.05, normal haritası 3, doku kontrastı 1.7, bump 0.03. Malzeme adı yeni GLB’de farklıysa profil kendiliğinden başka materyali tahmin edip değiştirmez; duvar materyali eşleştirilip görsel olarak doğrulanır.
- Yeni bahçelerde 070v’de onaylanan stil kullanılır. Dallı ağaçlar, farklı yeşil tonlarında yaprak kümeleri ve birkaç renkte çiçek grubu yerleştirilir. Çim kenarı kıvrımlı, asimetrik ve hafif kalın olur. Bahçenin sınırı portföy referansına göre çeşitlenir ve her açılışta aynı kalır.
- Yeni peyzaj hazırlanacak zemin kat için `config/portfolios.json` dosyasındaki portföyün `presentation.gardenPreset` değerini `natural-garden-v1` yap. GLB’de hazır peyzaj varsa bu stili o peyzaja uygula ve görüntüleyicide ikinci bir bahçe oluşturma. Kediyi yalnızca o portföy için istendiğinde `presentation.gardenCat: true` ile ekle.
- Maket üzerindeki 360° logo rozeti görünür ölçüsünün %80’ine indirilir (%20 küçük); tıklama alanı küçültülmez. Bu ayar WhatsApp kapak görselindeki 360° logosunu değiştirmez.
- Bu profil ışık/gölge ve görünür yüzey karakterini standardize eder; yeni GLB’nin malzeme/UV düzeni değişirse her kat ayrı incelenir. Yeni profili kullanmak eski paylaşımları veya onaylı portföyleri kendiliğinden güncellemez.


## 9 Aralık 2026 — 068v kapak portresi ve bilgi düğmesi

- Paylaşım sayfasında, `Detaylı Bilgi` düğmesiyle dikeyde merkez hizalı dairesel portföy fotoğrafı gösterilir. 068v için görünür çap 101 px, kenarlık 2 px düz gri (`#999`) ve hafif gölge kullanılır. Yerleşim küçük ve büyük ekranlarda kenar boşluğunu korur.
- Dairede WhatsApp paylaşım kapağının tamamı kullanılmaz; üzerindeki Ref/3D/360 logoları ve sarı başlık şeridi daire içine taşınmaz. Kaynak, masaüstü `portföy glb 360 kapak/Villa/068v/whatsapp kapak/Hazır Kapak/068v-round.jpg` içindeki temiz fotoğraftır; yayımlanan kopya `program/covers/068v-round.jpg` olarak projede tutulur. WhatsApp önizleme kapağı `program/covers/068v-cover.jpg` olarak ayrı kalır.
- `Detaylı Bilgi` düğmesinde, metnin solunda eski portföylerdeki açık mavi zeminli dairesel `i` işareti bulunur. Düğme açıldığında `Portföy Bilgileri` kutusunda **Tanıtım Videosu** ve **Detaylı Bilgiler** seçenekleri görünür.
- Bu görünüm 068v’nin onaylı paylaşım düzenidir; eski portföy sayfalarına geriye dönük uygulanmaz. Yeni portföylerde kopyalanacaksa portföye ait temiz kaynak fotoğraf seçilir, tam WhatsApp kapağıyla karıştırılmaz ve küçük/büyük ekranda bilgi düğmesinin görünürlüğü kontrol edilir.
