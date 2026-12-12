# Görev 1: Ahmed Salim Otlu (çekirdek mantık ve veri katmanı)

> Önce [ana planı](00_ANA_PLAN.md) oku: kurulum, ortak mimari ve kurallar orada. Yapılacaklar ayrıca GitHub'da [Issues](https://github.com/darkapasha/otel-rezervasyon/issues) sekmesinde sana atanmış durumda. Bir görevi bitirince aşağıdaki kutucuğu işaretle ve issue'yu kapat.

**Durum (12 Aralık):** 1.1 bitti (repo ve iskelet). 1.3 bitti ve 1.4'ün bir kısmı yapıldı: [PR #1](https://github.com/darkapasha/otel-rezervasyon/pull/1) ile 70 senaryolu `test_sistem.py`, ek kontroller, ek istatistikler ve 6 örnek rezervasyon main'e girdi.

## Yapay zeka ile nasıl çalışacaksın

Her görevin altındaki **🤖 Yapay zekaya yapıştır** kutusunu **sırayla** kullan. Kutudaki metnin tamamını kopyala, en alttaki "DOSYALARIM" kısmında yazan her dosyanın altına o dosyanın güncel içeriğini yapıştır (ya da dosyaları sohbete ekle), gönder. Gelen kodu dosyana yapıştır, `python main.py` ile çalıştır, "Nasıl denerim" listesini dene. Çalışıyorsa Commit + Push, sonra sıradaki kutu. Hata alırsan ana plandaki ["Hata aldım" promptunu](00_ANA_PLAN.md#yapay-zeka-ile-çalışma-herkes-okusun) aynı sohbette gönder.

Salim üç şey teslim ediyor: herkesin kullandığı ortak sınıflar, JSON veri katmanı ve rezervasyon algoritması. Rapor ve sunumu birleştirmek de sende. İskelet hazır olduğu için asıl iş: kodu baştan sona anlamak, test etmek, eksikleri tamamlamak ve raporun teknik bölümlerini yazmak.

## 1.1 İskeleti repoya koy (12 Aralık gece, öncelik 1)

Repo açıldı ve iskelet yüklendi: https://github.com/darkapasha/otel-rezervasyon. Bu adım için prompt gerekmiyor.

Yiğit ve Ataberk bunu beklemeden ilerleyemez.

- [x] GitHub'da private `otel-rezervasyon` reposunu aç, Yiğit ve Ataberk'i ekle.
- [x] `otel-proje/iskelet/` içindeki dosyaları repoya koy, `python main.py` ile ana ekranın açıldığını gör.
- [x] `.gitignore` dosyası ekle, içine `__pycache__/` ve `*.tmp` yaz.
- [x] Commit and Push, gruba "iskelet hazır, Pull yapın" yaz.

## 1.2 Kodu anla (12 Aralık gece / 13 Aralık sabah)

Hoca algoritmayı sana soracak. Şu soruların cevabını kendi cümlelerinle verebilmelisin:

- [ ] Bir oda neden 12-17 Kasım'a verilmiyor ama 15-18 Kasım'a veriliyor? (`cakisiyor_mu`)
- [ ] Gece sayısı nasıl hesaplanıyor, neden JSON'daki `gece` alanına güvenilmiyor? (`Rezervasyon.gece` property'si)
- [ ] Rezervasyon numarası nasıl benzersiz oluyor? (`_yeni_rez_no`: en büyük numara + 1)
- [ ] Admin bir rezervasyonun tarihini değiştirince neden kendi kendisiyle çakışmıyor? (`haric_rez_no`)
- [ ] İptal edilen rezervasyon neden gelire ve doluluğa girmiyor? (`aktif_mi`)
- [ ] Yazarken program kapanırsa JSON neden bozulmuyor? (`.tmp` + `os.replace`)


**🤖 Yapay zekaya yapıştır** (promptu kopyala, en alttaki dosya adlarının altına o dosyaların güncel içeriğini yapıştır ya da dosyaları ekle, gönder. Gelen kodu dosyaya yapıştır, `python main.py` ile dene, çalışıyorsa Commit + Push):

```text
Sen deneyimli bir Python ve Tkinter geliştiricisisin. Bu işi baştan sona SEN yapacaksın: ben sadece verdiğin kodu dosyaya yapıştırıp çalıştıracağım. Yarım kod, "buraya kendin ekle", "..." ya da "geri kalanı aynı" YAZMA.

PROJE: Üniversite "Bilgisayar Programlama 2" dersi için 3 kişilik ekip olarak "Mini Otel Rezervasyon Sistemi" yazıyoruz. Otel Antalya'da. Ben Salim (Ahmed Salim Otlu); görevim: çekirdek mantık ve veri katmanı. Benim dosyalarım: hatalar.py, modeller.py, veri.py, sistem.py, main.py, test_sistem.py.

PROJENİN YAPISI (bunlar hazır ve çalışıyor, isimlerini değiştirme):
- Python 3.12+, sadece Tkinter (ttk dahil) ve standart kütüphane. Tek istisna: admin panelinde isteğe bağlı Matplotlib. Pillow, customtkinter vb. KULLANMA.
- Veriler data/ klasöründe JSON (odalar.json, rezervasyonlar.json, admin.json). Dosyalara sadece veri.py içindeki JsonDeposu dokunur.
- Tüm iş mantığı sistem.py içindeki OtelSistemi sınıfında. Metotları: odalari_getir(tip=None), oda_bul(oda_no), oda_ekle(oda_no, tip, kapasite, fiyat), oda_guncelle(oda_no, tip, kapasite, fiyat), oda_sil(oda_no), uygun_odalari_bul(giris, cikis, kisi, tip=None), ucret_hesapla(oda_no, giris, cikis) -> (gece, ara_toplam, indirim, toplam), rezervasyon_olustur(ad, soyad, telefon, oda_no, giris, cikis, kisi), rezervasyon_bul(rez_no), rezervasyon_iptal(rez_no), rezervasyon_guncelle(rez_no, oda_no, giris, cikis, kisi), rezervasyon_ara(metin), admin_giris(kullanici, sifre) -> bool, musterileri_getir() -> sözlük listesi (ad, soyad, telefon, rez_no, oda_no, giris, cikis, durum), doluluk(tarih) -> {"dolu": [(oda, rez)], "bos": [oda], "oran": yüzde}, istatistikler() -> {toplam_oda, toplam_rezervasyon, aktif, iptal, musteri_sayisi, gelir, en_cok_tercih_edilen_tip}.
- modeller.py: Oda (oda_no, tip, kapasite, fiyat), Musteri (ad, soyad, telefon, tam_ad), Rezervasyon (rez_no, musteri, oda_no, giris, cikis, kisi, toplam, durum, gece, aktif_mi, cakisiyor_mu), ODA_TIPLERI, tarih_coz(metin), tarih_yaz(gun). Tarihler arayüzde GG.AA.YYYY metni, içeride date.
- hatalar.py: OtelHatasi ve alt sınıfları (GecersizGirisHatasi, TarihHatasi, KayitBulunamadiHatasi, VeriHatasi...). OtelSistemi hatalı her durumda bunlardan birini fırlatır.
- arayuz_ana.py: Uygulama(tk.Tk) penceresi (sayfa_ekle, goster("ana" / "musteri" / "admin_giris" / "admin")), BasePanel(tk.Frame) (self.uygulama, self.sistem, yenile(), buton(ebeveyn, yazi, komut)), AnaEkran, hata_goster(hata) fonksiyonu.
- stil.py: OTEL_ADI, RENKLER (deniz #0E7490, kum #FAF3E3, portakal #F28C28, lacivert #1E293B, yazi, beyaz), FONTLAR (baslik, alt_baslik, normal).
- 12 oda: 101-103 Tek Kişilik, 104-106 Çift Kişilik, 201-204 Aile Odası, 301 ve 1905 Suit. Rezervasyon no ANT-1001 biçiminde. 7+ gece %10 indirim. Admin: admin / antalya07.

KURALLAR:
1. Mevcut sınıf, metot ve değişken isimlerini değiştirme; ekip aynı isimlerle çalışıyor.
2. Sadece benim dosyamı yaz. OtelSistemi'nde olmayan bir şey gerekirse onu uydurma; cevabın sonunda "Salim'den iste:" başlığıyla ne gerektiğini yaz.
3. Arayüz hesap yapmaz, her şeyi self.sistem üzerinden çağırır. Hiçbir sayı kodda sabit yazılmaz.
4. Program hiçbir hatalı girişte kapanmamalı: try/except ile yakala, hata_goster(e) ile göster.
5. Dosya yolu gerekirse Path(__file__).resolve().parent ile kur, sabit yol (C:\Users\...) yazma.
6. Aynı Frame içinde pack ve grid karıştırma. command=self.metot (parantezsiz). Görselleri self ile sakla. Treeview'i doldurmadan önce temizle.
7. Kod OOP olsun (not kriteri): her ekran sınıf, her bölüm ayrı metot. Türkçe değişken isimleri, kısa Türkçe yorumlar, öğrenci kodu gibi sade.

YAPILACAK İŞ:
Bu bölümde kod yazmayacaksın; bana kodu ÖĞRETECEKSİN. Sunumda hoca rezervasyon algoritmasını bana soracak (15 puan). Aşağıdaki dosyaları oku ve şunları hazırla:
A) Her dosyanın görevini ve sınıflar arası ilişkiyi (hangi sınıf hangisini kullanıyor) basit bir şemayla anlat.
B) Şu 6 soruyu, ilgili kod satırlarını alıntılayıp örnek tarihlerle cevapla. Her cevabın sonunda sunumda söyleyeceğim 1-2 cümlelik "ezber cevap" ver:
 1. Bir oda 10-15 Kasım'da doluyken neden 12-17 Kasım'a verilmiyor ama 15-18 Kasım'a veriliyor? (Rezervasyon.cakisiyor_mu, koşulu formül olarak da yaz)
 2. Gece sayısı nasıl hesaplanıyor, neden JSON'daki "gece" alanına güvenilmiyor? (Rezervasyon.gece property'si)
 3. Rezervasyon numarası nasıl benzersiz oluyor? (_yeni_rez_no)
 4. Admin bir rezervasyonun tarihini değiştirince neden kendi kendisiyle çakışmıyor? (haric_rez_no)
 5. İptal edilen rezervasyon neden gelire ve doluluğa girmiyor? (aktif_mi)
 6. Yazarken program kapanırsa JSON neden bozulmuyor? (.tmp + os.replace)
C) Kodda OOP'nin nerede kullanıldığını tablo yap: kalıtım, kapsülleme (property/setter), sınıf metodu (from_dict), özel hata sınıfları, __str__/__eq__.
D) Hocanın sorabileceği 10 zor soru ve kısa cevapları.
E) Kodda gördüğün bir hata ya da eksik varsa listele ve düzeltilmiş metodun tamamını ver.

CEVABIN ŞEKLİ:
1. Önce ne yaptığını 3-4 cümleyle anlat.
2. Sonra değiştirdiğin dosyanın TAMAMINI tek kod bloğunda ver (import'lar dahil, ben dosyanın içini silip bunu yapıştıracağım). Birden fazla dosya değiştiyse her birini ayrı blokta, başında dosya adıyla ver. (Bu iş rapor ya da açıklama ise kod yerine istenen metnin tamamını ver.)
3. Sonra "Nasıl denerim" başlığıyla adım adım test listesi yaz (ne tıklayınca ne görmeliyim, hatalı giriş denemeleri dahil).
4. En sonda sunumda hocanın bu kısımla ilgili sorabileceği 3 soru ve kısa cevaplarını yaz.

DOSYALARIM (güncel halleri aşağıda):
--- modeller.py ---
<modeller.py içeriğini buraya yapıştır>
--- sistem.py ---
<sistem.py içeriğini buraya yapıştır>
--- veri.py ---
<veri.py içeriğini buraya yapıştır>
--- hatalar.py ---
<hatalar.py içeriğini buraya yapıştır>
```

## 1.3 Test dosyası (13 Aralık sabah)

Arayüzsüz, saniyeler içinde tüm mantığı deneyen bir dosya. Hem hata bulursun hem de rapordaki test tablosunun "gerçekleşen" sütunu buradan çıkar.

```python


**🤖 Yapay zekaya yapıştır** (promptu kopyala, en alttaki dosya adlarının altına o dosyaların güncel içeriğini yapıştır ya da dosyaları ekle, gönder. Gelen kodu dosyaya yapıştır, `python main.py` ile dene, çalışıyorsa Commit + Push):

```text
Sen deneyimli bir Python ve Tkinter geliştiricisisin. Bu işi baştan sona SEN yapacaksın: ben sadece verdiğin kodu dosyaya yapıştırıp çalıştıracağım. Yarım kod, "buraya kendin ekle", "..." ya da "geri kalanı aynı" YAZMA.

PROJE: Üniversite "Bilgisayar Programlama 2" dersi için 3 kişilik ekip olarak "Mini Otel Rezervasyon Sistemi" yazıyoruz. Otel Antalya'da. Ben Salim (Ahmed Salim Otlu); görevim: çekirdek mantık ve veri katmanı. Benim dosyalarım: hatalar.py, modeller.py, veri.py, sistem.py, main.py, test_sistem.py.

PROJENİN YAPISI (bunlar hazır ve çalışıyor, isimlerini değiştirme):
- Python 3.12+, sadece Tkinter (ttk dahil) ve standart kütüphane. Tek istisna: admin panelinde isteğe bağlı Matplotlib. Pillow, customtkinter vb. KULLANMA.
- Veriler data/ klasöründe JSON (odalar.json, rezervasyonlar.json, admin.json). Dosyalara sadece veri.py içindeki JsonDeposu dokunur.
- Tüm iş mantığı sistem.py içindeki OtelSistemi sınıfında. Metotları: odalari_getir(tip=None), oda_bul(oda_no), oda_ekle(oda_no, tip, kapasite, fiyat), oda_guncelle(oda_no, tip, kapasite, fiyat), oda_sil(oda_no), uygun_odalari_bul(giris, cikis, kisi, tip=None), ucret_hesapla(oda_no, giris, cikis) -> (gece, ara_toplam, indirim, toplam), rezervasyon_olustur(ad, soyad, telefon, oda_no, giris, cikis, kisi), rezervasyon_bul(rez_no), rezervasyon_iptal(rez_no), rezervasyon_guncelle(rez_no, oda_no, giris, cikis, kisi), rezervasyon_ara(metin), admin_giris(kullanici, sifre) -> bool, musterileri_getir() -> sözlük listesi (ad, soyad, telefon, rez_no, oda_no, giris, cikis, durum), doluluk(tarih) -> {"dolu": [(oda, rez)], "bos": [oda], "oran": yüzde}, istatistikler() -> {toplam_oda, toplam_rezervasyon, aktif, iptal, musteri_sayisi, gelir, en_cok_tercih_edilen_tip}.
- modeller.py: Oda (oda_no, tip, kapasite, fiyat), Musteri (ad, soyad, telefon, tam_ad), Rezervasyon (rez_no, musteri, oda_no, giris, cikis, kisi, toplam, durum, gece, aktif_mi, cakisiyor_mu), ODA_TIPLERI, tarih_coz(metin), tarih_yaz(gun). Tarihler arayüzde GG.AA.YYYY metni, içeride date.
- hatalar.py: OtelHatasi ve alt sınıfları (GecersizGirisHatasi, TarihHatasi, KayitBulunamadiHatasi, VeriHatasi...). OtelSistemi hatalı her durumda bunlardan birini fırlatır.
- arayuz_ana.py: Uygulama(tk.Tk) penceresi (sayfa_ekle, goster("ana" / "musteri" / "admin_giris" / "admin")), BasePanel(tk.Frame) (self.uygulama, self.sistem, yenile(), buton(ebeveyn, yazi, komut)), AnaEkran, hata_goster(hata) fonksiyonu.
- stil.py: OTEL_ADI, RENKLER (deniz #0E7490, kum #FAF3E3, portakal #F28C28, lacivert #1E293B, yazi, beyaz), FONTLAR (baslik, alt_baslik, normal).
- 12 oda: 101-103 Tek Kişilik, 104-106 Çift Kişilik, 201-204 Aile Odası, 301 ve 1905 Suit. Rezervasyon no ANT-1001 biçiminde. 7+ gece %10 indirim. Admin: admin / antalya07.

KURALLAR:
1. Mevcut sınıf, metot ve değişken isimlerini değiştirme; ekip aynı isimlerle çalışıyor.
2. Sadece benim dosyamı yaz. OtelSistemi'nde olmayan bir şey gerekirse onu uydurma; cevabın sonunda "Salim'den iste:" başlığıyla ne gerektiğini yaz.
3. Arayüz hesap yapmaz, her şeyi self.sistem üzerinden çağırır. Hiçbir sayı kodda sabit yazılmaz.
4. Program hiçbir hatalı girişte kapanmamalı: try/except ile yakala, hata_goster(e) ile göster.
5. Dosya yolu gerekirse Path(__file__).resolve().parent ile kur, sabit yol (C:\Users\...) yazma.
6. Aynı Frame içinde pack ve grid karıştırma. command=self.metot (parantezsiz). Görselleri self ile sakla. Treeview'i doldurmadan önce temizle.
7. Kod OOP olsun (not kriteri): her ekran sınıf, her bölüm ayrı metot. Türkçe değişken isimleri, kısa Türkçe yorumlar, öğrenci kodu gibi sade.

YAPILACAK İŞ:
test_sistem.py'yi genişlet ve rapora hazır hale getir:
1. Mevcut testleri koru. Şu senaryoları da dene(...) satırı olarak ekle: boş ad, boş telefon, harf içeren telefon, geçmiş tarihli rezervasyon, aynı gün giriş-çıkış, olmayan odaya rezervasyon, iptal edilmiş rezervasyonu tekrar iptal, rezervasyon güncellemede başka rezervasyonla çakışma, kendi tarihini değiştirirken kendisiyle çakışmama, iptal edilen rezervasyonun tarihine yeni rezervasyon yapılabilmesi, kapasite tam sınırda (ör. Çift Kişilik'e 2 kişi), oda fiyatı güncelleme, aktif rezervasyonu olmayan odayı silme, doluluk oranı, uygun_odalari_bul ile tip filtresi.
2. Her testin yanına beklenen sonucu yaz ve çıktıda "BEKLENEN / GERÇEKLEŞEN / UYUMLU MU" görünsün; sonda "X testten Y'si beklendiği gibi" özeti çıksın.
3. Testler gerçek data/ klasörüne dokunmasın (tempfile ile geçici klasör).
4. Bir test beklenmedik sonuç verirse sistem.py'de neyin düzeltilmesi gerektiğini yaz ve düzeltilmiş sistem.py'nin TAMAMINI da ver.
5. Rapordaki "Test senaryoları" bölümüne koyacağım tabloyu Markdown olarak hazırla: No | Test | Girdi | Beklenen | Gerçekleşen.

CEVABIN ŞEKLİ:
1. Önce ne yaptığını 3-4 cümleyle anlat.
2. Sonra değiştirdiğin dosyanın TAMAMINI tek kod bloğunda ver (import'lar dahil, ben dosyanın içini silip bunu yapıştıracağım). Birden fazla dosya değiştiyse her birini ayrı blokta, başında dosya adıyla ver. (Bu iş rapor ya da açıklama ise kod yerine istenen metnin tamamını ver.)
3. Sonra "Nasıl denerim" başlığıyla adım adım test listesi yaz (ne tıklayınca ne görmeliyim, hatalı giriş denemeleri dahil).
4. En sonda sunumda hocanın bu kısımla ilgili sorabileceği 3 soru ve kısa cevaplarını yaz.

DOSYALARIM (güncel halleri aşağıda):
--- test_sistem.py ---
<test_sistem.py içeriğini buraya yapıştır>
--- sistem.py ---
<sistem.py içeriğini buraya yapıştır>
--- modeller.py ---
<modeller.py içeriğini buraya yapıştır>
--- hatalar.py ---
<hatalar.py içeriğini buraya yapıştır>
```

# test_sistem.py
import tempfile
from datetime import date, timedelta

from hatalar import OtelHatasi
from sistem import OtelSistemi
from veri import JsonDeposu

sistem = OtelSistemi(JsonDeposu(tempfile.mkdtemp()))   # gerçek data/ klasörüne dokunmaz
gun = lambda n: (date.today() + timedelta(days=n)).strftime("%d.%m.%Y")


def dene(aciklama, fonksiyon, *args):
    try:
        sonuc = fonksiyon(*args)
        print("BAŞARILI   ", aciklama, "->", sonuc)
    except OtelHatasi as e:
        print("REDDEDİLDİ ", aciklama, "->", type(e).__name__, ":", e)


dene("İlk rezervasyon", sistem.rezervasyon_olustur, "Ayşe", "Yılmaz", "05551234567", 104, gun(10), gun(15), 2)
dene("Çakışan tarih", sistem.rezervasyon_olustur, "Ali", "Kaya", "05551112233", 104, gun(12), gun(17), 2)
dene("Çıkış günü giriş", sistem.rezervasyon_olustur, "Ali", "Kaya", "05551112233", 104, gun(15), gun(18), 2)
dene("Kapasite aşımı", sistem.rezervasyon_olustur, "Ali", "Kaya", "05551112233", 101, gun(1), gun(2), 3)
dene("Kişi yerine metin", sistem.rezervasyon_olustur, "Ali", "Kaya", "05551112233", 101, gun(1), gun(2), "iki")
dene("Negatif kişi", sistem.rezervasyon_olustur, "Ali", "Kaya", "05551112233", 101, gun(1), gun(2), -1)
dene("Olmayan tarih", sistem.rezervasyon_olustur, "Ali", "Kaya", "05551112233", 101, "31.02.2027", gun(2), 1)
dene("Çıkış girişten önce", sistem.rezervasyon_olustur, "Ali", "Kaya", "05551112233", 101, gun(3), gun(2), 1)
dene("Olmayan rezervasyon", sistem.rezervasyon_bul, "ANT-9999")
dene("Aynı numaralı oda", sistem.oda_ekle, 104, "Suit", 2, 5000)
dene("Aktif rezervasyonlu odayı silme", sistem.oda_sil, 104)
dene("7 gece indirimi", sistem.ucret_hesapla, 101, gun(1), gun(8))
dene("İptal", sistem.rezervasyon_iptal, "ANT-1001")
dene("İstatistik", sistem.istatistikler)
```

Beklenen: çakışan tarih, kapasite, metin, negatif, olmayan tarih, ters tarih, olmayan rezervasyon, aynı oda ve aktif rezervasyonlu oda silme REDDEDİLDİ; diğerleri BAŞARILI. 7 gece için `(7, 10500.0, 1050.0, 9450.0)` görmelisin.

- [x] `test_sistem.py`'yi yaz ve çalıştır, çıktının ekran görüntüsünü al (rapora girecek).
- [x] Bir test beklenmedik sonuç verirse düzelt ve gruba yaz.

## 1.4 Eksikleri tamamla ve birleştir (13 Aralık gün içinde)

- [ ] Yiğit ya da Ataberk yeni bir metoda ihtiyaç duyarsa `sistem.py`'ye sen ekle ve gruba duyur.
- [ ] Gelen kodu Pull edip `python main.py` ile uçtan uca dene: rezervasyon yap → admin panelinde gör → iptal et → müşteri panelinde oda tekrar uygun.
- [ ] Teslimden önce `data/` klasörünü temizle: 12 oda + 4-5 gerçekçi örnek rezervasyon (1-2 tanesi iptal) kalsın, ekranlar boş görünmesin.
- [ ] `README.md`: nasıl çalıştırılır (`python main.py`), admin kullanıcı adı ve şifresi, Matplotlib'in isteğe bağlı olduğu.


**🤖 Yapay zekaya yapıştır** (promptu kopyala, en alttaki dosya adlarının altına o dosyaların güncel içeriğini yapıştır ya da dosyaları ekle, gönder. Gelen kodu dosyaya yapıştır, `python main.py` ile dene, çalışıyorsa Commit + Push):

```text
Sen deneyimli bir Python ve Tkinter geliştiricisisin. Bu işi baştan sona SEN yapacaksın: ben sadece verdiğin kodu dosyaya yapıştırıp çalıştıracağım. Yarım kod, "buraya kendin ekle", "..." ya da "geri kalanı aynı" YAZMA.

PROJE: Üniversite "Bilgisayar Programlama 2" dersi için 3 kişilik ekip olarak "Mini Otel Rezervasyon Sistemi" yazıyoruz. Otel Antalya'da. Ben Salim (Ahmed Salim Otlu); görevim: çekirdek mantık ve veri katmanı. Benim dosyalarım: hatalar.py, modeller.py, veri.py, sistem.py, main.py, test_sistem.py.

PROJENİN YAPISI (bunlar hazır ve çalışıyor, isimlerini değiştirme):
- Python 3.12+, sadece Tkinter (ttk dahil) ve standart kütüphane. Tek istisna: admin panelinde isteğe bağlı Matplotlib. Pillow, customtkinter vb. KULLANMA.
- Veriler data/ klasöründe JSON (odalar.json, rezervasyonlar.json, admin.json). Dosyalara sadece veri.py içindeki JsonDeposu dokunur.
- Tüm iş mantığı sistem.py içindeki OtelSistemi sınıfında. Metotları: odalari_getir(tip=None), oda_bul(oda_no), oda_ekle(oda_no, tip, kapasite, fiyat), oda_guncelle(oda_no, tip, kapasite, fiyat), oda_sil(oda_no), uygun_odalari_bul(giris, cikis, kisi, tip=None), ucret_hesapla(oda_no, giris, cikis) -> (gece, ara_toplam, indirim, toplam), rezervasyon_olustur(ad, soyad, telefon, oda_no, giris, cikis, kisi), rezervasyon_bul(rez_no), rezervasyon_iptal(rez_no), rezervasyon_guncelle(rez_no, oda_no, giris, cikis, kisi), rezervasyon_ara(metin), admin_giris(kullanici, sifre) -> bool, musterileri_getir() -> sözlük listesi (ad, soyad, telefon, rez_no, oda_no, giris, cikis, durum), doluluk(tarih) -> {"dolu": [(oda, rez)], "bos": [oda], "oran": yüzde}, istatistikler() -> {toplam_oda, toplam_rezervasyon, aktif, iptal, musteri_sayisi, gelir, en_cok_tercih_edilen_tip}.
- modeller.py: Oda (oda_no, tip, kapasite, fiyat), Musteri (ad, soyad, telefon, tam_ad), Rezervasyon (rez_no, musteri, oda_no, giris, cikis, kisi, toplam, durum, gece, aktif_mi, cakisiyor_mu), ODA_TIPLERI, tarih_coz(metin), tarih_yaz(gun). Tarihler arayüzde GG.AA.YYYY metni, içeride date.
- hatalar.py: OtelHatasi ve alt sınıfları (GecersizGirisHatasi, TarihHatasi, KayitBulunamadiHatasi, VeriHatasi...). OtelSistemi hatalı her durumda bunlardan birini fırlatır.
- arayuz_ana.py: Uygulama(tk.Tk) penceresi (sayfa_ekle, goster("ana" / "musteri" / "admin_giris" / "admin")), BasePanel(tk.Frame) (self.uygulama, self.sistem, yenile(), buton(ebeveyn, yazi, komut)), AnaEkran, hata_goster(hata) fonksiyonu.
- stil.py: OTEL_ADI, RENKLER (deniz #0E7490, kum #FAF3E3, portakal #F28C28, lacivert #1E293B, yazi, beyaz), FONTLAR (baslik, alt_baslik, normal).
- 12 oda: 101-103 Tek Kişilik, 104-106 Çift Kişilik, 201-204 Aile Odası, 301 ve 1905 Suit. Rezervasyon no ANT-1001 biçiminde. 7+ gece %10 indirim. Admin: admin / antalya07.

KURALLAR:
1. Mevcut sınıf, metot ve değişken isimlerini değiştirme; ekip aynı isimlerle çalışıyor.
2. Sadece benim dosyamı yaz. OtelSistemi'nde olmayan bir şey gerekirse onu uydurma; cevabın sonunda "Salim'den iste:" başlığıyla ne gerektiğini yaz.
3. Arayüz hesap yapmaz, her şeyi self.sistem üzerinden çağırır. Hiçbir sayı kodda sabit yazılmaz.
4. Program hiçbir hatalı girişte kapanmamalı: try/except ile yakala, hata_goster(e) ile göster.
5. Dosya yolu gerekirse Path(__file__).resolve().parent ile kur, sabit yol (C:\Users\...) yazma.
6. Aynı Frame içinde pack ve grid karıştırma. command=self.metot (parantezsiz). Görselleri self ile sakla. Treeview'i doldurmadan önce temizle.
7. Kod OOP olsun (not kriteri): her ekran sınıf, her bölüm ayrı metot. Türkçe değişken isimleri, kısa Türkçe yorumlar, öğrenci kodu gibi sade.

YAPILACAK İŞ:
Ekip arkadaşlarımın kodu geldi, birleştirme ve teslim hazırlığı yapıyorum:
1. Arayüz dosyalarında çağrılan ama sistem.py'de olmayan ya da yanlış parametreyle çağrılan her OtelSistemi metodunu bul. Eksik metotları sistem.py'ye ekle ve sistem.py'nin TAMAMINI ver. Arayüz dosyalarında yanlış çağrı varsa hangi satırın nasıl düzeltileceğini (arkadaşıma ileteceğim) yaz.
2. main.py'de tüm sayfaların eklendiğini, program açılışında veri hatası olursa düzgün mesaj verdiğini kontrol et; gerekirse main.py'nin TAMAMINI ver.
3. Teslim için yeni data/rezervasyonlar.json'un TAMAMINI üret: 5 gerçekçi Türk isimli rezervasyon (2 tanesi "iptal"), tarihler 15 Aralık 2026 - 20 Ocak 2027 arası, birbiriyle çakışmayan, farklı oda tiplerinde, biri 7+ gece (indirimli), ANT-1001'den başlayan numaralar. Alan adları ve tarih biçimi modeller.py'deki Rezervasyon.to_dict() ile BİREBİR aynı olsun; toplam ücretleri oda fiyatlarına göre doğru hesapla.
4. README.md'yi gözden geçir; eksik varsa (çalıştırma, admin bilgisi, Matplotlib isteğe bağlı, ekran görüntüsü yeri, klasör yapısı) README'nin TAMAMINI ver.
5. Son olarak uçtan uca test listesi yaz: müşteri rezervasyon yapar → admin panelinde görünür → admin iptal eder → müşteri panelinde oda tekrar uygun → program kapatılıp açılınca veriler duruyor.

CEVABIN ŞEKLİ:
1. Önce ne yaptığını 3-4 cümleyle anlat.
2. Sonra değiştirdiğin dosyanın TAMAMINI tek kod bloğunda ver (import'lar dahil, ben dosyanın içini silip bunu yapıştıracağım). Birden fazla dosya değiştiyse her birini ayrı blokta, başında dosya adıyla ver. (Bu iş rapor ya da açıklama ise kod yerine istenen metnin tamamını ver.)
3. Sonra "Nasıl denerim" başlığıyla adım adım test listesi yaz (ne tıklayınca ne görmeliyim, hatalı giriş denemeleri dahil).
4. En sonda sunumda hocanın bu kısımla ilgili sorabileceği 3 soru ve kısa cevaplarını yaz.

DOSYALARIM (güncel halleri aşağıda):
--- main.py ---
<main.py içeriğini buraya yapıştır>
--- sistem.py ---
<sistem.py içeriğini buraya yapıştır>
--- modeller.py ---
<modeller.py içeriğini buraya yapıştır>
--- arayuz_ana.py ---
<arayuz_ana.py içeriğini buraya yapıştır>
--- arayuz_musteri.py ---
<arayuz_musteri.py içeriğini buraya yapıştır>
--- arayuz_admin.py ---
<arayuz_admin.py içeriğini buraya yapıştır>
--- data/odalar.json ---
<data/odalar.json içeriğini buraya yapıştır>
--- data/rezervasyonlar.json ---
<data/rezervasyonlar.json içeriğini buraya yapıştır>
--- README.md ---
<README.md içeriğini buraya yapıştır>
```

## 1.5 Rapor (13 Aralık akşam)

- [ ] Giriş: amaç, kapsam, çözülen problem, kullanıcı rolleri, kullanılan teknolojiler (Python, Tkinter, JSON, Matplotlib).
- [ ] Yazılım tasarımı ve kod organizasyonu: dosya tablosu, sınıflar, "Not kriterleri" bölümündeki OOP tablosu.
- [ ] Veri yapıları: oda, müşteri ve rezervasyonun nesne ve sözlük olarak nasıl tutulduğu, neden JSON.
- [ ] Tarih ve oda uygunluğu algoritması: çakışma koşulu, örnek tarihlerle tablo, kapasite kontrolü, gece ve ücret hesabı, indirim.
- [ ] Dosya yapısı: üç JSON dosyasının örnek içeriği, ne zaman okunup yazıldığı, güvenli yazma.
- [ ] Test senaryoları tablosu (beklenen / gerçekleşen).
- [ ] Herkesin bölümünü tek dosyada birleştir, başlık numaralarını ve şekil numaralarını düzelt.


**🤖 Yapay zekaya yapıştır** (promptu kopyala, en alttaki dosya adlarının altına o dosyaların güncel içeriğini yapıştır ya da dosyaları ekle, gönder. Gelen kodu dosyaya yapıştır, `python main.py` ile dene, çalışıyorsa Commit + Push):

```text
Sen deneyimli bir Python ve Tkinter geliştiricisisin. Bu işi baştan sona SEN yapacaksın: ben sadece verdiğin kodu dosyaya yapıştırıp çalıştıracağım. Yarım kod, "buraya kendin ekle", "..." ya da "geri kalanı aynı" YAZMA.

PROJE: Üniversite "Bilgisayar Programlama 2" dersi için 3 kişilik ekip olarak "Mini Otel Rezervasyon Sistemi" yazıyoruz. Otel Antalya'da. Ben Salim (Ahmed Salim Otlu); görevim: çekirdek mantık ve veri katmanı. Benim dosyalarım: hatalar.py, modeller.py, veri.py, sistem.py, main.py, test_sistem.py.

PROJENİN YAPISI (bunlar hazır ve çalışıyor, isimlerini değiştirme):
- Python 3.12+, sadece Tkinter (ttk dahil) ve standart kütüphane. Tek istisna: admin panelinde isteğe bağlı Matplotlib. Pillow, customtkinter vb. KULLANMA.
- Veriler data/ klasöründe JSON (odalar.json, rezervasyonlar.json, admin.json). Dosyalara sadece veri.py içindeki JsonDeposu dokunur.
- Tüm iş mantığı sistem.py içindeki OtelSistemi sınıfında. Metotları: odalari_getir(tip=None), oda_bul(oda_no), oda_ekle(oda_no, tip, kapasite, fiyat), oda_guncelle(oda_no, tip, kapasite, fiyat), oda_sil(oda_no), uygun_odalari_bul(giris, cikis, kisi, tip=None), ucret_hesapla(oda_no, giris, cikis) -> (gece, ara_toplam, indirim, toplam), rezervasyon_olustur(ad, soyad, telefon, oda_no, giris, cikis, kisi), rezervasyon_bul(rez_no), rezervasyon_iptal(rez_no), rezervasyon_guncelle(rez_no, oda_no, giris, cikis, kisi), rezervasyon_ara(metin), admin_giris(kullanici, sifre) -> bool, musterileri_getir() -> sözlük listesi (ad, soyad, telefon, rez_no, oda_no, giris, cikis, durum), doluluk(tarih) -> {"dolu": [(oda, rez)], "bos": [oda], "oran": yüzde}, istatistikler() -> {toplam_oda, toplam_rezervasyon, aktif, iptal, musteri_sayisi, gelir, en_cok_tercih_edilen_tip}.
- modeller.py: Oda (oda_no, tip, kapasite, fiyat), Musteri (ad, soyad, telefon, tam_ad), Rezervasyon (rez_no, musteri, oda_no, giris, cikis, kisi, toplam, durum, gece, aktif_mi, cakisiyor_mu), ODA_TIPLERI, tarih_coz(metin), tarih_yaz(gun). Tarihler arayüzde GG.AA.YYYY metni, içeride date.
- hatalar.py: OtelHatasi ve alt sınıfları (GecersizGirisHatasi, TarihHatasi, KayitBulunamadiHatasi, VeriHatasi...). OtelSistemi hatalı her durumda bunlardan birini fırlatır.
- arayuz_ana.py: Uygulama(tk.Tk) penceresi (sayfa_ekle, goster("ana" / "musteri" / "admin_giris" / "admin")), BasePanel(tk.Frame) (self.uygulama, self.sistem, yenile(), buton(ebeveyn, yazi, komut)), AnaEkran, hata_goster(hata) fonksiyonu.
- stil.py: OTEL_ADI, RENKLER (deniz #0E7490, kum #FAF3E3, portakal #F28C28, lacivert #1E293B, yazi, beyaz), FONTLAR (baslik, alt_baslik, normal).
- 12 oda: 101-103 Tek Kişilik, 104-106 Çift Kişilik, 201-204 Aile Odası, 301 ve 1905 Suit. Rezervasyon no ANT-1001 biçiminde. 7+ gece %10 indirim. Admin: admin / antalya07.

KURALLAR:
1. Mevcut sınıf, metot ve değişken isimlerini değiştirme; ekip aynı isimlerle çalışıyor.
2. Sadece benim dosyamı yaz. OtelSistemi'nde olmayan bir şey gerekirse onu uydurma; cevabın sonunda "Salim'den iste:" başlığıyla ne gerektiğini yaz.
3. Arayüz hesap yapmaz, her şeyi self.sistem üzerinden çağırır. Hiçbir sayı kodda sabit yazılmaz.
4. Program hiçbir hatalı girişte kapanmamalı: try/except ile yakala, hata_goster(e) ile göster.
5. Dosya yolu gerekirse Path(__file__).resolve().parent ile kur, sabit yol (C:\Users\...) yazma.
6. Aynı Frame içinde pack ve grid karıştırma. command=self.metot (parantezsiz). Görselleri self ile sakla. Treeview'i doldurmadan önce temizle.
7. Kod OOP olsun (not kriteri): her ekran sınıf, her bölüm ayrı metot. Türkçe değişken isimleri, kısa Türkçe yorumlar, öğrenci kodu gibi sade.

YAPILACAK İŞ:
Proje raporunun teknik bölümlerini YAZ. Ödev "detaylı yazılım proje dokümanı" istiyor, kısa rapor kabul edilmiyor. Akademik ama anlaşılır Türkçe, Word'e yapıştırılacak düzende (başlıklar numaralı, tablolar Markdown). Toplam en az 8-10 sayfa tutacak uzunlukta yaz:
1. Giriş: projenin amacı, kapsamı, çözülen problem, kullanıcı rolleri (müşteri, yönetici), kullanılan teknolojiler (Python, Tkinter, JSON, Matplotlib) ve neden seçildikleri.
2. Yazılım tasarımı ve kod organizasyonu: dosya tablosu (Dosya | Sorumlu | Görevi), sınıf listesi ve her sınıfın sorumluluğu, sınıflar arası ilişki (metin halinde UML sınıf diyagramı tarifi), katmanlı mimari (arayüz → OtelSistemi → JsonDeposu → JSON), OOP kullanımı tablosu (kalıtım, kapsülleme, property, sınıf metodu, özel hatalar, polimorfizm: BasePanel.yenile).
3. Veri yapıları: Oda, Musteri, Rezervasyon nesneleri ve JSON'daki karşılıkları (örnek JSON ile), neden JSON.
4. Tarih ve oda uygunluğu algoritması: çakışma koşulu formülü, 5-6 örnek tarihle Çakışır mı tablosu, kapasite kontrolü, gece ve ücret hesabı, 7+ gece %10 indirim örneği, sözde kod (pseudocode).
5. Dosya yapısı: üç JSON dosyasının örnek içeriği, ne zaman okunup yazıldığı, .tmp + os.replace ile güvenli yazma.
6. Hata yönetimi: özel hata sınıfları hiyerarşisi ve hangi durumda hangisinin fırlatıldığı tablosu.
7. Test senaryoları tablosu (No | Test | Girdi | Beklenen | Gerçekleşen) test çıktısına göre.
8. Sonuç ve geliştirme önerileri.
Koddan emin olmadığın bir şey yazma; emin değilsen "[kontrol et]" diye işaretle. Şekil yerlerini "[Şekil X: ...]" diye belirt.

CEVABIN ŞEKLİ:
1. Önce ne yaptığını 3-4 cümleyle anlat.
2. Sonra değiştirdiğin dosyanın TAMAMINI tek kod bloğunda ver (import'lar dahil, ben dosyanın içini silip bunu yapıştıracağım). Birden fazla dosya değiştiyse her birini ayrı blokta, başında dosya adıyla ver. (Bu iş rapor ya da açıklama ise kod yerine istenen metnin tamamını ver.)
3. Sonra "Nasıl denerim" başlığıyla adım adım test listesi yaz (ne tıklayınca ne görmeliyim, hatalı giriş denemeleri dahil).
4. En sonda sunumda hocanın bu kısımla ilgili sorabileceği 3 soru ve kısa cevaplarını yaz.

DOSYALARIM (güncel halleri aşağıda):
--- hatalar.py ---
<hatalar.py içeriğini buraya yapıştır>
--- modeller.py ---
<modeller.py içeriğini buraya yapıştır>
--- veri.py ---
<veri.py içeriğini buraya yapıştır>
--- sistem.py ---
<sistem.py içeriğini buraya yapıştır>
--- test_sistem.py çıktısı ---
<test_sistem.py çıktısı içeriğini buraya yapıştır>
--- 00_ANA_PLAN.md (Not kriterleri bölümü) ---
<00_ANA_PLAN.md (Not kriterleri bölümü) içeriğini buraya yapıştır>
```
