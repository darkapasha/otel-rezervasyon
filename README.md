# Mini Otel Rezervasyon Sistemi

Antalya'daki Mavi Koy Otel için Python ve Tkinter ile yazılmış masaüstü rezervasyon uygulaması.
Bilgisayar Programlama 2 dersi proje ödevi (2026-2027).

Müşteri odaları listeleyip uygun oda arayabilir, rezervasyon yapabilir, rezervasyonunu sorgulayıp iptal edebilir.
Ana sayfada otelin imkanları (havuz, plaj, restoran, spa vb.) listelenir. Müşteri Görüş ve Öneri sekmesinden
puan vererek yorum, öneri, soru ya da şikayet gönderebilir.
Yönetici şifreyle girip odaları, rezervasyonları, müşterileri, gelen yorum ve önerileri, doluluğu ve geliri yönetir.

Ek özellikler:

- **Doluluk takvimi:** seçilen odanın dolu günleri aylık takvimde kırmızı görünür; takvimden giriş ve çıkış günü seçilebilir.
- **Sezon fiyatı:** Haziran-Eylül arasındaki her gece %50 fazla fiyatlanır.
- **Ekstra hizmetler:** kahvaltı (kişi/gece), havalimanı transferi, spa paketi (kişi başı) rezervasyona eklenebilir.
- **Rezervasyon fişi:** rezervasyondan sonra ve sorgulamada fiş gösterilir, `.txt` olarak kaydedilebilir.
- **Giriş / çıkış (check-in / check-out):** rezervasyon durumu Bekliyor → Konaklıyor → Tamamlandı olarak ilerler.
- **Oda bakımda:** bakımdaki oda aramada çıkmaz, rezervasyon alınmaz; doluluk ekranında ayrı gösterilir ve doluluk oranı kullanılabilir odalara göre hesaplanır.
- **İşlem kaydı:** kim, ne zaman, ne yaptı `data/islem_kaydi.json` dosyasında tutulur; yönetim panelinden aranabilir.
Tüm veriler `data/` klasöründeki JSON dosyalarında saklanır; program kapanıp açılınca kaybolmaz.

## Ekip için: önce buradan başlayın

1. **[docs/00_ANA_PLAN.md](docs/00_ANA_PLAN.md)**: herkes önce bunu okur (kurulum, ortak mimari, kurallar, takvim, yapay zeka ile çalışma).
2. Sonra kendi görev dosyanız (her görevin altında yapay zekaya yapıştırılacak hazır prompt var):
   - Salim: [docs/01_Salim_Gorevler.md](docs/01_Salim_Gorevler.md)
   - Yiğit: [docs/02_Yigit_Gorevler.md](docs/02_Yigit_Gorevler.md)
   - Ataberk: [docs/03_Ataberk_Gorevler.md](docs/03_Ataberk_Gorevler.md)
3. Yapılacaklar: [Issues](https://github.com/darkapasha/otel-rezervasyon/issues) (herkese atanmış) ve [Yapılacaklar panosu](https://github.com/users/darkapasha/projects/1) (Todo / In Progress / Done). İşe başlayınca kartı In Progress'e çekin.

## Teslim dosyaları

- [teslim/Proje_Raporu.docx](teslim/Proje_Raporu.docx) (PDF'i de yanında)
- [teslim/Proje_Sunumu.pptx](teslim/Proje_Sunumu.pptx) (konuşma notlarında herkesin anlatacağı kısım ve olası hoca soruları var)

## Ekip

| Kişi | Sorumluluk | Dosyalar |
| --- | --- | --- |
| Ahmed Salim Otlu | Çekirdek mantık, veri katmanı, rezervasyon algoritması, rapor birleştirme | `hatalar.py`, `modeller.py`, `veri.py`, `sistem.py`, `main.py`, `test_sistem.py` |
| Mustafa Yiğit Koçer | Ana pencere, tasarım, müşteri paneli | `stil.py`, `arayuz_ana.py`, `arayuz_musteri.py`, `gorseller/` |
| Ataberk Mataracı | Yönetici girişi ve yönetici paneli | `arayuz_admin.py` |

## Çalıştırma

Gereken: Python 3.12 veya daha yeni (Tkinter Python ile birlikte gelir).

```
python main.py
```

Mac/Linux'ta `python3 main.py`. Program ilk açılışta `data/` klasörünü ve JSON dosyalarını kendisi oluşturur.

İsteğe bağlı: yönetici panelindeki doluluk grafiği için Matplotlib.

```
pip install matplotlib
```

Matplotlib kurulu değilse program yine çalışır.

Arayüz olmadan çekirdek mantığı hızlıca test etmek için:

```
python test_sistem.py
```

Sonunda "156/156 test geçti." yazmalı.

## Yönetici girişi

| Kullanıcı adı | Şifre |
| --- | --- |
| `admin` | `antalya07` |

Yönetim panelindeki **Şifre Değiştir** butonuyla şifre değiştirilebilir.

## Güvenlik

- Şifre `admin.json` içinde açık yazılmaz; PBKDF2-SHA256 ile tuzlanmış özeti saklanır. Eski düz şifreli dosya
  ilk açılışta otomatik olarak özete çevrilir.
- Arka arkaya 3 hatalı girişte yönetici girişi 30 saniye kilitlenir.
- Yönetim paneli girişsiz açılamaz; 10 dakika işlem yapılmazsa oturum kendiliğinden kapanır.
- Yeni şifre en az 8 karakter olmalı, harf ve rakam içermeli.
- Ad/soyad en fazla 40 karakter, yorumlar 10-500 karakter; görünmeyen kontrol karakterleri temizlenir.
- Elle bozulmuş bir JSON kaydı programı çökertmez, hangi dosyada kaçıncı kaydın bozuk olduğu söylenir.

## Klasör yapısı

```
otel-rezervasyon/
  main.py               programı başlatır
  hatalar.py            kendi hata sınıflarımız
  modeller.py           Oda, Musteri, Rezervasyon, Yorum sınıfları
  veri.py               JSON okuma ve güvenli yazma (JsonDeposu)
  sistem.py             OtelSistemi: tüm iş mantığı, otel imkanları listesi
  stil.py               renkler, yazı tipleri, otel adı
  arayuz_ana.py         Uygulama penceresi, BasePanel, AnaEkran
  arayuz_musteri.py     MusteriPaneli
  arayuz_admin.py       AdminGiris, AdminPaneli
  test_sistem.py        arayüzsüz hızlı test
  gorseller/            otel görselleri (PNG)
  data/                 kayıt dosyaları
    odalar.json
    rezervasyonlar.json
    admin.json          (şifre özetli)
    yorumlar.json       müşteri yorum ve önerileri
    islem_kaydi.json    işlem kaydı (log)
  docs/                 ödev tanımı, ana plan ve kişi başı görev dosyaları
```

## Oda tipleri ve odalar

| Tip | Odalar |
| --- | --- |
| Tek Kişilik | 101, 102, 103 |
| Çift Kişilik | 104, 105, 106 |
| Aile Odası | 201, 202, 203, 204 |
| Suit | 301, 1905 |

Rezervasyon numaraları `ANT-1001`, `ANT-1002` biçimindedir. 7 gece ve üzeri konaklamalarda %10 indirim uygulanır.
Giriş tarihi en fazla 1 yıl, çıkış tarihi en fazla 2 yıl sonrası olabilir.

Gecelik fiyatlar (sezon dışı): Tek Kişilik 3.000 TL, Çift Kişilik 4.500 TL, Aile Odası 7.000 TL, Suit 12.000 TL.
Ekstra hizmetler: kahvaltı 450 TL (kişi/gece), havalimanı transferi 1.500 TL, spa ve hamam paketi 3.000 TL (kişi).

## Ekip için çalışma kuralları

- Her çalışmaya başlamadan önce **Pull**, bitirince **Commit + Push**.
- Herkes kendi dosyasında çalışır. Başkasının dosyasına dokunmak gerekirse önce gruba yazılır.
- Sınıf ve metot isimleri `docs/00_ANA_PLAN.md` içindeki "Ortak mimari" bölümüyle birebir aynı olmalı.
- Dosya yolları her zaman `Path(__file__).parent` ile kurulur; kendi bilgisayarınıza özel yol (`C:\Users\...`) yazılmaz.
- Commit mesajı ne yaptığınızı söylesin: `Müşteri paneline oda tipi filtresi eklendi` gibi.
- Yapılacaklar ayrıca [Issues](https://github.com/darkapasha/otel-rezervasyon/issues) sekmesinde, herkese atanmış olarak duruyor. Görevi bitirince issue'yu kapatın.
