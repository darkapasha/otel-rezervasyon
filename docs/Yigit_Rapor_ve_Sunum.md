# Mini Otel Rezervasyon Sistemi — Proje Raporu (Müşteri Tarafı) ve Sunum Dosyası

**Hazırlayan:** Mustafa Yiğit Koçer  
**Ders:** Bilgisayar Programlama 2 (2026–2027)  
**Sorumluluk Alanı:** Ana Pencere, Arayüz Tasarım Dili ve Müşteri Paneli (`stil.py`, `arayuz_ana.py`, `arayuz_musteri.py`, `gorseller/`)

> [!TIP]
> Bu belgedeki tablolar, metinler ve başlıklar doğrudan Word belgesine kopyalanıp yapıştırılacak akademik düzende hazırlanmıştır. Akış şemaları hem **draw.io** (app.diagrams.net) üzerinde adım adım çizim yönergelerini hem de draw.io'ya (*Arrange → Insert → Advanced → Mermaid*) doğrudan içe aktarabileceğiniz Mermaid kodlarını içerir.

---

## 1. Müşteri Gereksinim Analizi

Müşteri arayüzü, otel konuklarının teknik bilgiye ihtiyaç duymadan oda inceleyebilmesi, tarih ve kişi sayısına göre uygun odaları sorgulayabilmesi, ücret özetini onaylayarak rezervasyon oluşturabilmesi ve mevcut rezervasyonlarını takip edip gerektiğinde iptal edebilmesi amacıyla geliştirilmiştir. Arayüz katmanı hiçbir iş kuralı veya matematiksel hesaplama barındırmaz; tüm doğrulama, çakışma, ücret ve kayıt işlemleri `OtelSistemi` sınıfı üzerinden çağrılır.

| İşlem | Karşıladığı Ödev Gereksinimi | Ekran / Sekme | Kullanılan Sınıf ve Metot |
| --- | --- | --- | --- |
| Uygulama açılışı, otel galerisi ve rol seçimi | Ana menüden müşteri ve yönetici ekranlarına erişim, görsel destekli giriş ekranı | Ana Ekran (`AnaEkran`) | `Uygulama.goster()`, `AnaEkran._gorselleri_yukle()`, `AnaEkran._fotografa_gec()`, `AnaEkran._cerceve_rengini_yumusak_gecir()` |
| Tüm odaların listelenmesi | Oteldeki mevcut odaların numara, tip, kapasite ve gecelik fiyatlarıyla görüntülenmesi | Müşteri Paneli → **Odalar ve Arama** | `MusteriPaneli.yenile()`, `MusteriPaneli.tumunu_goster()`, `MusteriPaneli.tabloyu_doldur()`, `OtelSistemi.odalari_getir()` |
| Tarih ve kişi sayısına göre uygun oda arama | Seçilen tarih aralığında çakışması olmayan ve kapasitesi yeterli odaların filtrelenmesi | Müşteri Paneli → **Odalar ve Arama** | `MusteriPaneli.ara()`, `OtelSistemi.uygun_odalari_bul(giris, cikis, kisi, tip)` |
| Oda tipine göre filtreleme *(Ek Özellik)* | Tarih girmeden veya tarihle birlikte yalnızca istenen oda tipinin (Tek Kişilik, Çift Kişilik, Aile Odası, Suit) listelenmesi | Müşteri Paneli → **Odalar ve Arama** | `ModernSecici`, `MusteriPaneli.ara()`, `OtelSistemi.odalari_getir(tip)` |
| Oda seçimi ve bilgi kartı güncelleme | Rezervasyon yapılacak odanın özelliklerinin form yanında açıkça görüntülenmesi | **Odalar ve Arama** → **Rezervasyon Yap** | `MusteriPaneli._oda_secildi()`, `MusteriPaneli._rezervasyona_gec()`, `OtelSistemi.oda_bul(oda_no)` |
| Canlı ücret ve 7+ gece indirim önizlemesi | Giriş–çıkış tarihlerine göre gece sayısı, indirim ve toplam tutarın anlık hesaplanıp gösterilmesi | Müşteri Paneli → **Rezervasyon Yap** | `MusteriPaneli._ucret_onizleme_guncelle()`, `OtelSistemi.ucret_hesapla(oda_no, giris, cikis)` |
| Rezervasyon onay özeti ve kayıt oluşturma | Kayıt öncesi özet onayının alınması, müşteri bilgilerinin doğrulanması ve benzersiz rezervasyon numarası (`ANT-100X`) üretilmesi | Müşteri Paneli → **Rezervasyon Yap** | `MusteriPaneli.rezervasyon_yap()`, `MusteriPaneli.onay_ozeti_goster()`, `MusteriPaneli._basari_penceresi_goster()`, `OtelSistemi.rezervasyon_olustur()` |
| Rezervasyon numarası ile sorgulama | Müşterinin rezervasyon numarasıyla (büyük/küçük harf veya yalnızca sayı ile) kendi kaydını görüntülemesi | Müşteri Paneli → **Rezervasyonum** | `MusteriPaneli.rezervasyon_sorgula()`, `MusteriPaneli._sorgu_kartini_doldur()`, `OtelSistemi.rezervasyon_bul(rez_no)` |
| Onaylı rezervasyon iptali | Aktif rezervasyonun kullanıcı onayı alınarak iptal edilmesi ve odanın tekrar müsait duruma geçmesi | Müşteri Paneli → **Rezervasyonum** | `MusteriPaneli.rezervasyon_iptal_et()`, `OtelSistemi.rezervasyon_iptal(rez_no)`, `MusteriPaneli._tabloyu_sessiz_yenile()` |
| Hatalı girişlerin yakalanması ve kullanıcı bilgilendirmesi | Programın geçersiz tarih, kapasite aşımı, çakışma veya bulunamayan kayıtta kapanmaması | Tüm Ekranlar ve Sekmeler | `hata_goster(hata)`, `OtelHatasi` alt sınıfları (`TarihHatasi`, `KapasiteHatasi`, `CakismaHatasi`, `GecersizGirisHatasi`, `KayitBulunamadiHatasi`) |

---

## 2. Arayüz Tasarımı

### 2.1 Renk Paleti ve Antalya / Akdeniz Teması Seçimi

Otelin Antalya'da konumlanması sebebiyle arayüzde Akdeniz'in ferah atmosferini yansıtan **pastel mavi, saf beyaz ve siyah** dengesine dayalı modern bir tasarım dili benimsenmiştir. Tüm renkler, yazı tipleri ve ortak bileşenler tek merkezden ([stil.py](../stil.py)) yönetilmektedir; böylece ekip genelinde görsel bütünlük sağlanmış ve tek noktadan bakım kolaylığı elde edilmiştir.

| Kullanım Alanı | Renk Adı | Hex Kodu | Tasarım Gerekçesi |
| --- | --- | --- | --- |
| Ana arka plan (`kum`, `beyaz`) | Saf Beyaz | `#FFFFFF` | Geniş, ferah ve göz yormayan modern otel web sitesi hissi verir. |
| Kart ve form yüzeyi (`kart`) | Çok Açık Buz Mavisi | `#F7FAFD` | Beyaz zemin üzerinde formları ve bilgi kartlarını yumuşakça ayırır. |
| Zebra satırlar ve üst/alt şerit (`gri_acik`, `kum_koyu`) | Pastel Gökyüzü Mavisi | `#EEF5FB` / `#DCEAF5` | Tablo satırlarının gözle takibini kolaylaştırır, Akdeniz havası katar. |
| Ana aksiyon butonları (`portakal` / hover) | Pastel Akdeniz Mavisi | `#5B9BD5` / `#3D7DB8` | Önemli butonları (*Müşteri Paneli*, *Uygun Oda Ara*, *Rezervasyon Yap*) belirginleştirir; fare üstüne gelince birkaç ton koyulaşarak geri bildirim verir. |
| Üst barlar, tablo başlıkları ve aktif sekme çizgisi (`deniz`) | Derin Pastel Mavi | `#2F5D8C` / `#1F446B` | Hiyerarşiyi güçlendirir ve beyaz başlık metinleriyle yüksek okunabilirlik sağlar. |
| Başlıklar, ana metinler ve yönetici vurgusu (`yazi`, `lacivert`) | Net Siyah & Antrasit | `#111827` / `#1A222D` | Mavi ve beyazla keskin, modern ve kurumsal bir kontrast oluşturur. |
| Durum göstergeleri (`yesil`, `kirmizi`) | Pastel Deniz Yeşili / Mercan Kırmızısı | `#2F936F` / `#D45D63` | `AKTİF` ve `İPTAL EDİLDİ` durumları ile iptal butonunu anında ayırt ettirir. |

Yazı tipi olarak geometrik, sade ve çağdaş bir görünüm sunan **Century Gothic** seçilmiştir. Uygulama açılışında pencere ekranın ortasında `1100x700` boyutunda açılır ve düzenin bozulmaması için `minsize(950, 620)` alt sınırı uygulanır.

### 2.2 Ekran Düzeni ve Modern Bileşenler

Uygulama tek pencere (`Uygulama(tk.Tk)`) mimarisi üzerine kurulmuştur. Ekranlar `BasePanel` sınıfından miras alır ve `Uygulama.goster(ad, yon)` metodu ile tıklanan butonun konumuna göre akıcı yatay kayma animasyonuyla değişir.

- **Ana Ekran (`AnaEkran`):** Üstte pastel mavi şerit, ortada otel başlığı ve `gorseller/` klasöründeki `otel.png`–`otel7.png` (+ `ana.png`) fotoğraflarını sırayla gösteren `800x300` slayt penceresi bulunur. Fotoğraf alanı ortadan ikiye bölünerek sol yarı önceki resme, sağ yarı sonraki resme geçecek şekilde yapılandırılmış ve kenarlara yuvarlaksız, gölgeli minimal oklar yerleştirilmiştir. Ayrıca her fotoğrafın pikselleri saf Tkinter (`PhotoImage.get`) ile örneklenerek baskın pastel rengi hesaplanır ve çerçeve rengi her geçişte kademeli (*gradual*) olarak yeni fotoğrafa uyum sağlar.
- **Müşteri Paneli (`MusteriPaneli`):** Geleneksel sekmeler yerine modern, alt çizgili ve hover efektli özel bir 3 sekmeli çubuk (**ODALAR VE ARAMA**, **REZERVASYON YAP**, **REZERVASYONUM**) tasarlanmıştır. Standart Tkinter bileşenlerinin eski görünümünü aşmak amacıyla standart kütüphane dışına çıkmadan üç yeniden kullanılabilir özel sınıf geliştirilmiştir: odaklanınca kenarlığı belirginleşen **`ModernGiris`**, `− 2 +` biçiminde kişi sayısı seçtiren **`ModernSayac`** ve özel pastel açılır menü sunan **`ModernSecici`**.

### 2.3 Kullanılabilirlik Kararları

- **Varsayılan Değerler ve Akış Sürekliliği:** Giriş ve çıkış tarih kutuları açılışta yarın ve 3 gün sonrası olarak otomatik doldurulur. Arama sekmesinde girilen tarih ve kişi sayısı, oda seçildiğinde rezervasyon formuna otomatik aktarılır; böylece kullanıcı aynı veriyi iki kez yazmak zorunda kalmaz.
- **Canlı Ücret Önizlemesi ve Onay Özeti:** Kullanıcı tarihleri yazarken ücret önizlemesi anlık güncellenir. Rezervasyon kaydı öncesinde `onay_ozeti_goster` ile oda, tarihler, gece sayısı, gecelik ücret, varsa 7+ gece indirimi ve toplam tutar özetlenerek açık onay (`Evet/Hayır`) istenir; yanlışlıkla rezervasyon oluşturulması önlenir.
- **Geri Alınamaz İşlem Koruması (İptal Onayı):** *Rezervasyonum* sekmesindeki *"Rezervasyonu İptal Et"* butonu yalnızca aktif kayıtlarda etkindir; iptal edilmiş kayıtlarda görsel ve işlevsel olarak devre dışı bırakılır. İptal öncesinde `messagebox.askyesno` ile ikinci onay alınır.
- **Kapanmayan Hata Yönetimi:** Tüm sistem çağrıları `try/except` bloklarıyla sarılmıştır. İş kurallarından kaynaklanan `OtelHatasi` türündeki hatalar anlaşılır uyarı pencereleriyle (`hata_goster`) gösterilir; program hiçbir hatalı girişte çökmez.

---

## 3. Akış Şemaları (draw.io Çizim Yönergeleri ve Mermaid Kodları)

> [!NOTE]
> **draw.io Şekil Standardı:**  
> **Oval** = Başlangıç / Bitiş · **Paralelkenar** = Giriş / Çıkış · **Dikdörtgen** = İşlem · **Baklava** = Karar  
> Mermaid kodlarını draw.io'da hazır şekillere dönüştürmek için **app.diagrams.net → Arrange → Insert → Advanced → Mermaid** yolunu izleyip aşağıdaki kod bloklarını yapıştırmanız yeterlidir.

### 3.1 Genel Program Akışı

**draw.io Adım Adım Kutu Listesi:**
1. **(Oval)** Başlangıç
2. **(İşlem)** `OtelSistemi()` başlatılır, JSON verileri (`odalar.json`, `rezervasyonlar.json`, `admin.json`) okunur.
3. **(Karar)** Veri okuma hatası (`OtelHatasi`) oluştu mu?
   - **Evet →** **(Giriş/Çıkış)** Hata penceresi göster → **(Oval)** Bitiş.
   - **Hayır →** 4. adıma geç.
4. **(İşlem)** `Uygulama` penceresi ve tema (`stil_uygula`) kurulur; `AnaEkran`, `MusteriPaneli`, `AdminGiris`, `AdminPaneli` eklenir.
5. **(Giriş/Çıkış)** Ana Ekran (`AnaEkran`) ve otel fotoğraf slaytı gösterilir.
6. **(Karar)** Kullanıcı hangi işlemi seçti?
   - **Müşteri Paneli →** **(İşlem)** `MusteriPaneli` açılır (Odalar ve Arama / Rezervasyon Yap / Rezervasyonum) → *Ana Sayfa* tıklanırsa 5. adıma döner.
   - **Yönetici Girişi →** **(İşlem)** `AdminGiris` ekranı açılır → **(Karar)** Giriş doğru mu?
     - **Hayır →** **(Giriş/Çıkış)** Hatalı giriş uyarısı → `AdminGiris` ekranında kal.
     - **Evet →** **(İşlem)** `AdminPaneli` açılır → *Çıkış* tıklanırsa 5. adıma döner.
   - **Pencereyi Kapat →** **(Oval)** Bitiş.

```mermaid
flowchart TD
    S(["Başlangıç"]) --> A["OtelSistemi başlatılır ve JSON dosyaları okunur"]
    A --> B{"Veri okuma hatası var mı?"}
    B -->|Evet| E[/"Hata mesajı gösterilir"/] --> Z(["Bitiş"])
    B -->|Hayır| C["Uygulama penceresi, tema ve ekranlar kurulur"]
    C --> D[/"Ana Ekran ve otel galerisi gösterilir"/]
    D --> K{"Kullanıcı seçimi"}
    K -->|Müşteri Paneli| M["Müşteri Paneli açılır (Arama / Rezervasyon / Sorgu)"]
    M -->|Ana Sayfa| D
    K -->|Yönetici Girişi| G[/"Kullanıcı adı ve şifre girilir"/]
    G --> GK{"Admin bilgileri doğru mu?"}
    GK -->|Hayır| GH[/"Hatalı giriş uyarısı gösterilir"/] --> G
    GK -->|Evet| AP["Yönetici Paneli açılır"]
    AP -->|Çıkış| D
    K -->|Kapat| Z
```

---

### 3.2 Uygun Oda Arama Akışı

**draw.io Adım Adım Kutu Listesi:**
1. **(Oval)** Başlangıç
2. **(Giriş/Çıkış)** Kullanıcı giriş tarihi, çıkış tarihi, kişi sayısı ve oda tipini girer; *Uygun Oda Ara* butonuna basar.
3. **(Karar)** Giriş ve çıkış tarihlerinin ikisi de boş mu?
   - **Evet →** **(İşlem)** `sistem.odalari_getir(tip)` ile yalnızca oda tipine göre filtrele → 6. adıma geç.
   - **Hayır →** 4. adıma geç.
4. **(İşlem)** `sistem.uygun_odalari_bul(giris, cikis, kisi, tip)` çağrılır (tarih biçimi, geçmiş tarih, ters tarih, kişi sayısı ve çakışma kontrolleri).
5. **(Karar)** Doğrulama hatası (`TarihHatasi` / `GecersizGirisHatasi`) oluştu mu?
   - **Evet →** **(Giriş/Çıkış)** `hata_goster(e)` ile uyarı gösterilir → **(Oval)** Bitiş (program kapanmaz).
   - **Hayır →** 6. adıma geç.
6. **(İşlem)** Tablo temizlenir (`tablo.delete`) ve bulunan odalar zebra desenle tabloya yazılır; arama bilgileri rezervasyon formuna kopyalanır.
7. **(Karar)** Listelenen oda sayısı 0 mı?
   - **Evet →** **(Giriş/Çıkış)** *"Bu tarihlerde uygun oda yok."* bilgi mesajı gösterilir → **(Oval)** Bitiş.
   - **Hayır →** **(Giriş/Çıkış)** Uygun odalar ve toplam oda sayısı ekranda gösterilir → **(Oval)** Bitiş.

```mermaid
flowchart TD
    S(["Başlangıç"]) --> I[/"Giriş, çıkış, kişi sayısı ve oda tipi alınır"/]
    I --> K1{"İki tarih kutusu da boş mu?"}
    K1 -->|Evet| F1["odalari_getir(tip) ile tip filtresi uygulanır"] --> T
    K1 -->|Hayır| F2["uygun_odalari_bul(giris, cikis, kisi, tip) çağrılır"]
    F2 --> K2{"Tarih veya kişi hatası var mı?"}
    K2 -->|Evet| H[/"hata_goster ile uyarı penceresi açılır"/] --> Z(["Bitiş"])
    K2 -->|Hayır| T["Tablo temizlenir ve uygun odalar listelenir"]
    T --> K3{"Uygun oda sayısı 0 mı?"}
    K3 -->|Evet| B[/"Bu tarihlerde uygun oda yok mesajı gösterilir"/] --> Z
    K3 -->|Hayır| O[/"Bulunan odalar ve oda sayısı gösterilir"/] --> Z
```

---

### 3.3 Rezervasyon Oluşturma Akışı

**draw.io Adım Adım Kutu Listesi:**
1. **(Oval)** Başlangıç
2. **(Giriş/Çıkış)** Kullanıcı tablodan bir oda seçer, müşteri formunu (Ad, Soyad, Telefon, Kişi, Giriş, Çıkış) doldurur ve *Şimdi Rezervasyon Yap* butonuna basar.
3. **(Karar)** Tablodan bir oda seçilmiş mi?
   - **Hayır →** **(Giriş/Çıkış)** *"Önce Odalar ve Arama sekmesinden bir oda seçin."* uyarısı → **(Oval)** Bitiş.
   - **Evet →** 4. adıma geç.
4. **(İşlem)** `sistem.ucret_hesapla(oda_no, giris, cikis)` çağrılır (gece, ara toplam, 7+ gece indirimi, toplam).
5. **(Karar)** Tarih hatası oluştu mu?
   - **Evet →** **(Giriş/Çıkış)** `hata_goster(e)` ile uyarı gösterilir → **(Oval)** Bitiş.
   - **Hayır →** 6. adıma geç.
6. **(Karar)** `onay_ozeti_goster` penceresinde kullanıcı **Evet** dedi mi?
   - **Hayır →** **(Oval)** Bitiş (kayıt oluşturulmaz).
   - **Evet →** 7. adıma geç.
7. **(İşlem)** `sistem.rezervasyon_olustur(...)` çağrılır (ad/soyad, 11 haneli telefon, kapasite, tarih çakışması kontrol edilir ve JSON'a yazılır).
8. **(Karar)** Kayıt sırasında hata (`GecersizGirisHatasi`, `KapasiteHatasi`, `CakismaHatasi`, `TarihHatasi`) oluştu mu?
   - **Evet →** **(Giriş/Çıkış)** `hata_goster(e)` ile uyarı gösterilir → **(Oval)** Bitiş.
   - **Hayır →** 9. adıma geç.
9. **(Giriş/Çıkış)** Başarı penceresinde yeni rezervasyon numarası (`ANT-100X`) gösterilir.
10. **(İşlem)** Rezervasyon formu temizlenir ve oda tablosu sessizce yenilenir → **(Oval)** Bitiş.

```mermaid
flowchart TD
    S(["Başlangıç"]) --> I[/"Oda seçilir; ad, soyad, telefon, tarih ve kişi girilir"/]
    I --> K1{"Oda seçilmiş mi?"}
    K1 -->|Hayır| U1[/"Önce oda seçin uyarısı gösterilir"/] --> Z(["Bitiş"])
    K1 -->|Evet| H1["ucret_hesapla ile gece, indirim ve toplam hesaplanır"]
    H1 --> K2{"Tarih hatası oluştu mu?"}
    K2 -->|Evet| E1[/"hata_goster ile uyarı gösterilir"/] --> Z
    K2 -->|Hayır| K3{"Onay özetinde kullanıcı Evet dedi mi?"}
    K3 -->|Hayır| Z
    K3 -->|Evet| R["rezervasyon_olustur çağrılır ve JSON'a kaydedilir"]
    R --> K4{"Doğrulama, kapasite veya çakışma hatası var mı?"}
    K4 -->|Evet| E2[/"hata_goster ile uyarı gösterilir"/] --> Z
    K4 -->|Hayır| B[/"Başarı penceresinde ANT-XXXX numarası gösterilir"/]
    B --> T["Form temizlenir ve oda tablosu yenilenir"] --> Z
```

---

### 3.4 Rezervasyon Sorgulama ve İptal Akışı

**draw.io Adım Adım Kutu Listesi:**
1. **(Oval)** Başlangıç
2. **(Giriş/Çıkış)** Kullanıcı *Rezervasyonum* sekmesinde rezervasyon numarasını girer ve *Sorgula* butonuna basar (veya `Enter`).
3. **(İşlem)** `sistem.rezervasyon_bul(rez_no)` çağrılır.
4. **(Karar)** Kayıt bulundu mu?
   - **Hayır (`GecersizGirisHatasi` / `KayitBulunamadiHatasi`) →** **(İşlem)** Bilgi kartı temizlenir, iptal butonu pasifleştirilir → **(Giriş/Çıkış)** `hata_goster(e)` ile uyarı gösterilir → **(Oval)** Bitiş.
   - **Evet →** 5. adıma geç.
5. **(Giriş/Çıkış)** Detay kartı doldurulur (müşteri, telefon, oda, giriş/çıkış, gece, kişi, toplam ücret, durum rozeti).
6. **(Karar)** Rezervasyon durumu `AKTİF` mi?
   - **Hayır (`İPTAL EDİLDİ`) →** **(İşlem)** Kırmızı rozet gösterilir, *Rezervasyonu İptal Et* butonu pasif bırakılır → **(Oval)** Bitiş.
   - **Evet (`AKTİF`) →** **(İşlem)** Yeşil rozet gösterilir, *Rezervasyonu İptal Et* butonu etkinleştirilir.
7. **(Karar)** Kullanıcı *Rezervasyonu İptal Et* butonuna bastı ve onay penceresinde **Evet** dedi mi?
   - **Hayır →** **(Oval)** Bitiş (kayıt aktif kalır).
   - **Evet →** 8. adıma geç.
8. **(İşlem)** `sistem.rezervasyon_iptal(rez_no)` çağrılır ve JSON güncellenir; detay kartı kırmızı `İPTAL EDİLDİ` durumuna çekilir, iptal butonu pasifleşir, oda tablosu yenilenir.
9. **(Giriş/Çıkış)** *"Rezervasyon başarıyla iptal edildi."* bilgi mesajı gösterilir → **(Oval)** Bitiş.

```mermaid
flowchart TD
    S(["Başlangıç"]) --> I[/"Rezervasyon numarası girilir ve Sorgula seçilir"/]
    I --> B["rezervasyon_bul(rez_no) çağrılır"]
    B --> K1{"Rezervasyon bulundu mu?"}
    K1 -->|Hayır| T1["Kart temizlenir, iptal butonu pasifleştirilir"] --> E1[/"hata_goster ile uyarı gösterilir"/] --> Z(["Bitiş"])
    K1 -->|Evet| G[/"Rezervasyon detay kartı doldurulur"/]
    G --> K2{"Rezervasyon AKTİF mi?"}
    K2 -->|Hayır| P["Kırmızı İPTAL EDİLDİ rozeti ve pasif buton"] --> Z
    K2 -->|Evet| A["Yeşil AKTİF rozeti ve aktif İptal Et butonu"]
    A --> K3{"İptal Et seçilip onayda Evet dendi mi?"}
    K3 -->|Hayır| Z
    K3 -->|Evet| IP["rezervasyon_iptal(rez_no) çağrılır, kart ve tablo yenilenir"]
    IP --> O[/"İptal edildi bilgi mesajı gösterilir"/] --> Z
```

---

## 4. Ekran Görüntüsü Açıklamaları

Aşağıdaki şekil başlıkları ve açıklamaları, uygulamadan alacağınız ekran görüntülerinin hemen altına doğrudan yerleştirilmek üzere hazırlanmıştır:

- **[Şekil 1: Ana Karşılama Ekranı (`AnaEkran`)]**  
  Uygulamanın açılış ekranında pastel mavi-beyaz-siyah tema, Antalya otel fotoğraflarının sırayla aktığı slayt penceresi ve fotoğrafa göre kademeli renk değiştiren çerçeve yer almaktadır. Fotoğrafın sol ve sağ kenarındaki minimal oklarla görseller arasında geçiş yapılabilmekte, alttaki iki belirgin buton ile *Müşteri Paneli* ve *Yönetici Girişi* ekranlarına kaymalı animasyonla geçilmektedir.

- **[Şekil 2: Müşteri Paneli — Tüm Odaların Listelenmesi]**  
  *Odalar ve Arama* sekmesi açıldığında sistemdeki 12 oda (Tek Kişilik, Çift Kişilik, Aile Odası ve Suit) zebra desenli `Treeview` tablosunda oda numarası, tip, kapasite ve gecelik fiyat bilgileriyle listelenmektedir. Alt şeritte toplam oda sayısı gösterilmekte ve kullanıcı tek tık veya çift tıkla rezervasyon adımına geçebilmektedir.

- **[Şekil 3: Tarih ve Kişi Sayısına Göre Uygun Oda Arama Sonucu]**  
  Üstteki modern arama kartında giriş–çıkış tarihleri ve `− / +` kişi sayacı (`ModernSayac`) kullanılarak *Uygun Oda Ara* butonuna basıldığında, yalnızca seçilen tarihlerde başka rezervasyonla çakışmayan ve kapasitesi yeterli odalar tabloda kalmaktadır. Dolu veya kapasitesi yetersiz odalar otomatik olarak listeden elenmektedir.

- **[Şekil 4: Oda Tipine Göre Filtreleme (Ek Özellik)]**  
  Tarih alanları boş bırakılıp özel açılır menü (`ModernSecici`) üzerinden *Suit* gibi belirli bir oda tipi seçildiğinde, yalnızca o kategorideki odalar hızlıca filtrelenmektedir. Bu özellik, müşterinin tarih belirlemeden önce oda tiplerini ve fiyatlarını karşılaştırabilmesini sağlamaktadır.

- **[Şekil 5: Rezervasyon Formu ve Canlı Ücret Önizlemesi]**  
  *Rezervasyon Yap* sekmesinde sol taraftaki *Seçilen Oda* kartı seçili odanın bilgilerini sabit olarak gösterirken, sağ tarafta müşteri bilgileri ve tarih giriş alanları bulunmaktadır. Tarihler girildikçe alt bölümdeki *Canlı Ücret Önizlemesi* kutusu gece sayısını, varsa 7+ gece indirimini ve toplam tutarı `OtelSistemi` üzerinden anlık olarak göstermektedir.

- **[Şekil 6: Rezervasyon Onay Özeti Penceresi]**  
  *Şimdi Rezervasyon Yap* butonuna tıklandığında kayıt oluşturulmadan önce oda bilgisi, giriş–çıkış tarihleri, gece sayısı, gecelik fiyat, uygulanan 7+ gece indirimi ve toplam tutarı içeren onay penceresi açılmaktadır. Kullanıcı yalnızca *Evet* seçeneğini onayladığında rezervasyon kalıcı olarak JSON dosyasına kaydedilmektedir.

- **[Şekil 7: Başarılı Rezervasyon ve Numara Bildirim Penceresi]**  
  Onaylanan rezervasyon kaydedildikten sonra özel bilgi penceresi açılarak sistemin ürettiği benzersiz rezervasyon numarası (ör. `ANT-1007`) büyük ve belirgin biçimde gösterilmektedir. Pencere kapatıldığında form otomatik temizlenmekte ve rezerve edilen oda aynı tarihler için arama tablosundan düşmektedir.

- **[Şekil 8: Rezervasyon Sorgulama Kartı (`Rezervasyonum`)]**  
  Müşteri, rezervasyon numarasını girip *Sorgula* butonuna bastığında (veya `Enter` tuşunu kullandığında) iki sütunlu düzenli bilgi kartında müşteri, telefon, oda, tarihler, gece, kişi ve toplam ücret bilgileri görüntülenmektedir. Sağ üst köşedeki renkli rozet kaydın `AKTİF` (yeşil) veya `İPTAL EDİLDİ` (kırmızı) durumunu anında bildirmektedir.

- **[Şekil 9: Rezervasyon İptal Onayı ve Güncel Durum]**  
  Aktif bir rezervasyon görüntülendiğinde etkinleşen *Rezervasyonu İptal Et* butonuna basıldığında geri alınamaz işlem uyarısı içeren onay penceresi açılmaktadır. Onay sonrasında durum rozeti kırmızı `İPTAL EDİLDİ` olarak güncellenmekte, iptal butonu pasif hale gelmekte ve ilgili oda yeniden müsait duruma geçmektedir.

- **[Şekil 10: Hatalı Giriş Uyarı Mesajları]**  
  Geçersiz tarih biçimi, çıkış tarihinin girişten önce olması, kapasite aşımı, 11 haneden farklı telefon numarası, tarih çakışması veya bulunamayan rezervasyon numarası (`ANT-9999`) gibi tüm hatalı durumlarda program kapanmamaktadır. Her hata türü kullanıcıya anlaşılır Türkçe uyarı pencereleriyle bildirilmektedir.

---

## 5. Sunum İçeriği (5 Slayt + Konuşma Metinleri + Canlı Demo Sırası)

### Slayt 1: Ana Ekran ve Tasarım Dili
**Slayt Maddeleri:**
- Antalya / Akdeniz esintili **pastel mavi, saf beyaz ve siyah** modern tasarım (`stil.py`)
- Tek merkezden yönetilen renkler, **Century Gothic** yazı tipi ve yeniden kullanılabilir özel bileşenler (`ModernGiris`, `ModernSayac`, `ModernSecici`)
- `gorseller/` klasöründen otomatik yüklenen çoklu otel slaytı ve kademeli (*gradual*) çerçeve renk geçişi
- Tek pencere mimarisi (`Uygulama`) ve yönlü yatay kayma animasyonu

**Konuşma Metni (35 sn):**
> "Merhaba hocam, ben Mustafa Yiğit Koçer. Projemizde ana pencere mimarisi, görsel tasarım dili ve müşteri arayüzünün tamamından sorumluydum. Tüm renkleri, Century Gothic yazı tipini ve modern form bileşenlerini `stil.py` altında topladık; böylece ekip genelinde tutarlı, ferah ve göz yormayan pastel mavi-beyaz-siyah bir tema oluşturduk. Ana ekranda Antalya otel fotoğrafları arasında kaymalı slayt geçişi bulunuyor ve her fotoğrafın baskın rengine göre çerçeve rengi yumuşak şekilde değişiyor. Ayrıca ekranlar arası geçişlerde kaymalı animasyon ekleyerek masaüstü uygulamasını modern bir deneyime yaklaştırdık."

---

### Slayt 2: Müşteri Paneli ve Modern Arayüz Mimarisi
**Slayt Maddeleri:**
- `BasePanel` kalıtımıyla kurulan 3 sekmeli yapı: **Odalar ve Arama**, **Rezervasyon Yap**, **Rezervasyonum**
- Standart Tkinter dışında ek kütüphane kullanmadan geliştirilen özel sekme çubuğu, `− / +` kişi sayacı ve özel açılır liste
- Zebra desenli `Treeview` tablosu ve dinamik oda sayısı bilgisi
- Arayüz–mantık ayrımı: tüm işlemler yalnızca `self.sistem` (`OtelSistemi`) üzerinden çağrılır

**Konuşma Metni (35 sn):**
> "Müşteri panelini kullanıcıyı yormayacak şekilde üç net sekmeye ayırdım: Odalar ve Arama, Rezervasyon Yap ve Rezervasyonum. Ek kütüphane kullanma kısıtımız olduğu için sadece standart Tkinter ile modern görünen özel sekme çubuğu, artı-eksi kişi sayacı ve özel açılır menü sınıflarını kendimiz yazdık. Tasarım prensibi olarak arayüz katmanında hiçbir tarih veya ücret hesabı yapmadık; tüm veriler ve doğrulamalar Salim'in yazdığı `OtelSistemi` sınıfından çağrılıyor."

---

### Slayt 3: Uygun Oda Arama ve Oda Tipi Filtresi *(Ek Özelliğim)*
**Slayt Maddeleri:**
- Giriş–çıkış tarihleri ve kişi sayısına göre çakışmasız uygun oda sorgulama
- **Ek Özellik:** Tarih girmeden yalnızca oda tipine göre (`Tek Kişilik`, `Çift Kişilik`, `Aile Odası`, `Suit`) hızlı filtreleme
- Varsayılan tarih kolaylığı (yarın + 3 gün) ve tek tıkla *"Tümünü Göster"* sıfırlama
- Geçersiz tarih, ters tarih veya harfli kişi girişinde program kapanmadan uyarı

**Konuşma Metni (35 sn):**
> "İlk sekmede müşteriler giriş-çıkış tarihlerini ve kişi sayısını girerek o tarihlerde çakışması olmayan uygun odaları listeleyebiliyor. Kendi ek özelliğim olarak oda tipi filtresini ekledim: kullanıcı henüz tarih belirlememiş olsa bile tarih kutularını boş bırakıp örneğin sadece Suit odaları veya Aile Odalarını filtreleyerek kapasite ve fiyatları kıyaslayabiliyor. Hatalı bir tarih ya da metin girildiğinde ise `try/except` yapısıyla hata yakalanıp kullanıcıya anlaşılır uyarı gösteriliyor."

---

### Slayt 4: Rezervasyon Akışı, Canlı Önizleme ve Onay Özeti
**Slayt Maddeleri:**
- Tablodan seçilen odanın sol taraftaki **Seçilen Oda** kartına otomatik yansıması
- Arama tarihlerinin forma otomatik aktarılması ve **canlı ücret önizlemesi** (7+ gece %10 indirim dahil)
- Kayıt öncesi zorunlu **Rezervasyon Onay Özeti** penceresi
- Kayıt sonrası büyük vurgulu `ANT-100X` numarası, otomatik form temizliği ve tablo yenileme

**Konuşma Metni (40 sn):**
> "Müşteri tablodan bir odaya tıkladığında veya çift tıkladığında o odanın bilgileri sol taraftaki karta, tarihler ise sağdaki forma otomatik taşınıyor. Kullanıcı tarihleri değiştirdikçe alttaki canlı önizleme kutusu sistemden anlık hesaplama yaparak gece sayısını ve 7 gece üzerindeyse yüzde 10 indirimi hemen gösteriyor. Rezervasyon butonuna basıldığında doğrudan kayıt yapılmıyor; önce tüm detayları içeren bir onay özeti sunuluyor. Kullanıcı onayladığında kayıt JSON'a yazılıyor, benzersiz rezervasyon numarası ayrı bir pencerede gösteriliyor ve az önce tutulan oda arama listesinden anında düşüyor."

---

### Slayt 5: Rezervasyon Sorgulama ve Onaylı İptal
**Slayt Maddeleri:**
- `ANT-1001` ipuçlu sorgulama kutusu ve `Enter` tuşu desteği (küçük harf / sadece numara uyumlu)
- İki sütunlu detay kartı ve renkli durum rozeti: yeşil **`AKTİF`** / kırmızı **`İPTAL EDİLDİ`**
- Geri alınamaz işlem koruması: iptal öncesi `Emin misiniz?` onayı ve iptal sonrası pasifleşen buton
- İptal edilen odanın aynı tarihler için anında yeniden müsait duruma geçmesi

**Konuşma Metni (35 sn):**
> "Son sekme olan Rezervasyonum ekranında müşteri, kendisine verilen rezervasyon numarasıyla kaydını anında sorgulayabiliyor; küçük harfle ya da sadece rakam yazsa bile sistem kaydı buluyor. Bilgiler düzenli bir kartta listeleniyor ve durum aktifse yeşil, iptal edildiyse kırmızı rozetle vurgulanıyor. İptal et butonu yalnızca aktif kayıtlarda tıklanabiliyor ve mutlaka kullanıcıdan ikinci onay alıyor. İptal tamamlandığında kart anında güncelleniyor, buton pasifleşiyor ve oda diğer müşteriler için tekrar müsait hale geliyor."

---

### Canlı Demo Sırası (Sunumda 2 Dakikalık Akış)

1. **Ana Ekran:** Uygulamayı `python main.py` ile aç → sağ/sol oklarla 1–2 otel fotoğrafı değiştirip çerçeve renginin yumuşak geçişini göster → **Müşteri Paneli** butonuna tıkla (kayma animasyonunu göster).
2. **Oda Tipi Filtresi (Ek Özellik):** Tarihleri temizle → oda tipinden **Suit** seç → **Uygun Oda Ara** (sadece 301 ve 1905 gelsin) → **Tümünü Göster**'e bas.
3. **Hata Kontrolü:** Çıkış tarihini girişten önce yapıp **Uygun Oda Ara**'ya bas → uyarı penceresini göster (program kapanmıyor).
4. **Rezervasyon Oluşturma (7+ Gece İndirimli):** Varsayılan tarihleri 7+ gece olacak şekilde ayarla → uygun bir oda seç → **Bu Odayı Seç ve Rezervasyona Geç** → canlı indirim önizlemesini göster → Ad, Soyad, geçerli 11 haneli Telefon gir → **Şimdi Rezervasyon Yap** → Onay Özetinde **Evet** → üretilen `ANT-XXXX` numarasını göster.
5. **Sorgulama ve İptal:** **Rezervasyonum** sekmesine geç → yeni `ANT-XXXX` numarasını sorgula (`AKTİF` yeşil rozeti göster) → **Rezervasyonu İptal Et** → **Evet** → kırmızı `İPTAL EDİLDİ` rozetini ve pasifleşen butonu göster → olmayan bir numara (`ANT-9999`) sorgulayıp hata yönetimini göster.

---

## 6. Nasıl Denerim? (Son Kontrol Test Listesi)

1. `python main.py` komutunu çalıştırın; ana ekranda otel fotoğraflarının sol/sağ oklarla değiştiğini ve çerçevenin her fotoğrafta kademeli renk değiştirdiğini doğrulayın.
2. **Müşteri Paneli** butonuna basın; 12 odanın tabloda listelendiğini kontrol edin.
3. Tarih kutularını silip oda tipinden **Suit** seçin ve **Uygun Oda Ara**'ya basın; sadece 2 Suit odasının kaldığını görün.
4. Geçersiz tarih (`31.02.2027`) ve harfli kişi sayısı (`iki`) girerek uyarı penceresi çıktığını ve programın kapanmadığını test edin.
5. Geçerli 7+ gecelik tarih aralığıyla bir oda seçip **Rezervasyon Yap** sekmesine geçin; canlı ücret önizlemesinde indirimin göründüğünü kontrol edin.
6. Önce boş ad veya 10 haneli telefonla hata uyarısını, ardından geçerli bilgilerle onay özetini ve yeni `ANT-XXXX` başarı penceresini doğrulayın.
7. **Rezervasyonum** sekmesinde `ANT-1001` (aktif), `ant-1004` (iptal — buton pasif) ve `ANT-9999` (bulunamadı uyarısı + kart temizlenmesi) senaryolarını deneyin; ardından kendi oluşturduğunuz test rezervasyonunu iptal edin.

---

## 7. Sunumda Hocanın Sorabileceği 3 Soru ve Kısa Cevapları

1. **Soru:** *Arayüz sınıflarında neden hiç fiyat hesabı veya tarih çakışması kontrolü yazmadın?*  
   **Cevap:** Katmanlı mimari ve tek sorumluluk ilkesi gereği tüm iş mantığını `OtelSistemi` sınıfında tuttuk. Arayüz sadece kullanıcıdan girdiyi alıp `self.sistem` metotlarını çağırır ve sonucu gösterir; böylece örneğin indirim oranı değiştiğinde arayüz koduna hiç dokunulmadan tüm sistem güncellenir.

2. **Soru:** *Ana ekrandaki fotoğrafları neden `self.gorsel` ve `self.gorsel_kayitlari` içinde saklıyorsun; yerel değişken kullansan ne olurdu?*  
   **Cevap:** Tkinter'ın `PhotoImage` nesneleri Python tarafında bir referansla tutulmazsa metot bittiğinde çöp toplayıcı (garbage collector) tarafından bellekten silinir ve ekrandaki fotoğraf alanı boş görünür. Bu yüzden görselleri nesne özelliği (`self.`) üzerinde saklıyoruz.

3. **Soru:** *Standart Tkinter kullanmanıza rağmen `Spinbox` ve `Combobox` yerine neden `ModernSayac` ve `ModernSecici` sınıflarını yazdınız?*  
   **Cevap:** Proje kuralı gereği harici UI kütüphanesi (Pillow, customtkinter vb.) kullanmadık, ancak standart `Spinbox` ve `Combobox` bileşenleri eski Windows görünümünde kalıyordu. `tk.Frame` kalıtımıyla kendi OOP bileşenlerimizi yazarak hem ek kütüphane bağımlılığı olmadan modern görünüm sağladık hem de `.get()` / `.current()` metotlarıyla kod uyumluluğunu koruduk.

