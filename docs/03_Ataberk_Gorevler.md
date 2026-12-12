# Görev 3: Ataberk Mataracı (yönetici paneli)

> Önce [ana planı](00_ANA_PLAN.md) oku: kurulum, ortak mimari ve kurallar orada. Yapılacaklar ayrıca GitHub'da [Issues](https://github.com/darkapasha/otel-rezervasyon/issues) sekmesinde sana atanmış durumda. Bir görevi bitirince aşağıdaki kutucuğu işaretle ve issue'yu kapat.

## Yapay zeka ile nasıl çalışacaksın

Her görevin altındaki **🤖 Yapay zekaya yapıştır** kutusunu **sırayla** kullan. Kutudaki metnin tamamını kopyala, en alttaki "DOSYALARIM" kısmında yazan her dosyanın altına o dosyanın güncel içeriğini yapıştır (ya da dosyaları sohbete ekle), gönder. Gelen kodu dosyana yapıştır, `python main.py` ile çalıştır, "Nasıl denerim" listesini dene. Çalışıyorsa Commit + Push, sonra sıradaki kutu. Hata alırsan ana plandaki ["Hata aldım" promptunu](00_ANA_PLAN.md#yapay-zeka-ile-çalışma-herkes-okusun) aynı sohbette gönder.

Ataberk, otelin "arka ofisini" yapıyor. Ödevde en çok madde bu panelde, o yüzden sekmelerle düzenli ilerlemek önemli. Hesaplama yazmıyorsun: doluluk, gelir, arama, çakışma kontrolü `OtelSistemi`'de hazır.

## 3.0 Ekranlar

| Sekme | Ne gösterir | Kullanılan metot |
| --- | --- | --- |
| Giriş | Kullanıcı adı, şifre, hatalı girişte uyarı | `admin_giris` |
| Özet | Toplam oda, aktif rezervasyon, iptal, müşteri sayısı, toplam gelir, en çok tercih edilen tip, bugünün doluluğu | `istatistikler`, `doluluk` |
| Odalar | Tablo + ekle, güncelle, sil | `odalari_getir`, `oda_ekle`, `oda_guncelle`, `oda_sil` |
| Rezervasyonlar | Tablo, arama kutusu, detay, güncelle, iptal | `rezervasyon_ara`, `rezervasyon_bul`, `rezervasyon_guncelle`, `rezervasyon_iptal` |
| Müşteriler | Ad, soyad, telefon, rez no, oda, tarihler; arama | `musterileri_getir` |
| Doluluk | Tarih kutusu → dolu/boş odalar, oteldeki müşteriler, doluluk % | `doluluk` |
| Grafik | Önümüzdeki 14 günün doluluk grafiği | `doluluk` (3.8) |

## 3.1 Admin girişi (12 Aralık gece)

İskeletteki `arayuz_admin.py` giriş ekranını ve Odalar sekmesinin tablosunu içeriyor:

```python
import tkinter as tk
from tkinter import ttk
from arayuz_ana import BasePanel, hata_goster
from stil import FONTLAR, RENKLER


class AdminGiris(BasePanel):
    def __init__(self, uygulama, sistem):
        super().__init__(uygulama, sistem)
        tk.Label(self, text="Yönetici Girişi", font=FONTLAR["baslik"], bg=RENKLER["kum"]).pack(pady=(80, 20))
        self.kullanici = tk.Entry(self, font=FONTLAR["normal"])
        self.sifre = tk.Entry(self, font=FONTLAR["normal"], show="*")
        for etiket, kutu in (("Kullanıcı adı", self.kullanici), ("Şifre", self.sifre)):
            tk.Label(self, text=etiket, bg=RENKLER["kum"]).pack()
            kutu.pack(pady=(0, 10))
        self.buton(self, "Giriş", self.giris_yap).pack(pady=6)
        self.buton(self, "Ana Sayfa", lambda: uygulama.goster("ana")).pack()

    def yenile(self):
        self.kullanici.delete(0, tk.END)
        self.sifre.delete(0, tk.END)

    def giris_yap(self):
        if self.sistem.admin_giris(self.kullanici.get(), self.sifre.get()):
            self.uygulama.goster("admin")
        else:
            hata_goster(ValueError("Kullanıcı adı ya da şifre hatalı."))


class AdminPaneli(BasePanel):
    def __init__(self, uygulama, sistem):
        super().__init__(uygulama, sistem)
        ust = tk.Frame(self, bg=RENKLER["lacivert"])
        ust.pack(fill="x")
        tk.Label(ust, text="Yönetim", font=FONTLAR["alt_baslik"], bg=RENKLER["lacivert"],
                 fg=RENKLER["beyaz"]).pack(side="left", padx=12, pady=8)
        self.buton(ust, "Çıkış", lambda: uygulama.goster("ana")).pack(side="right", padx=8, pady=6)
        sekmeler = ttk.Notebook(self)
        sekmeler.pack(fill="both", expand=True, padx=10, pady=10)
        self.odalar_sekmesi = tk.Frame(sekmeler)
        sekmeler.add(self.odalar_sekmesi, text="Odalar")
        self.tablo = ttk.Treeview(self.odalar_sekmesi, columns=("no", "tip", "kap", "fiyat"), show="headings")
        for kolon, baslik in zip(("no", "tip", "kap", "fiyat"), ("Oda No", "Tip", "Kapasite", "Gecelik (TL)")):
            self.tablo.heading(kolon, text=baslik)
        self.tablo.pack(fill="both", expand=True)

    def yenile(self):
        self.tablo.delete(*self.tablo.get_children())
        for oda in self.sistem.odalari_getir():
            self.tablo.insert("", "end", values=(oda.oda_no, oda.tip, oda.kapasite, f"{oda.fiyat:.0f}"))
```

- [ ] Doğru bilgiyle (`admin` / `antalya07`) panel açılıyor, yanlışta uyarı çıkıyor ve panel açılmıyor.
- [ ] Şifre kutusu `show="*"` ile gizli.
- [ ] "Çıkış" ana ekrana dönüyor; tekrar girişte kutular boş (`yenile`).


**🤖 Yapay zekaya yapıştır** (promptu kopyala, en alttaki dosya adlarının altına o dosyaların güncel içeriğini yapıştır ya da dosyaları ekle, gönder. Gelen kodu dosyaya yapıştır, `python main.py` ile dene, çalışıyorsa Commit + Push):

```text
Sen deneyimli bir Python ve Tkinter geliştiricisisin. Bu işi baştan sona SEN yapacaksın: ben sadece verdiğin kodu dosyaya yapıştırıp çalıştıracağım. Yarım kod, "buraya kendin ekle", "..." ya da "geri kalanı aynı" YAZMA.

PROJE: Üniversite "Bilgisayar Programlama 2" dersi için 3 kişilik ekip olarak "Mini Otel Rezervasyon Sistemi" yazıyoruz. Otel Antalya'da. Ben Ataberk (Ataberk Mataracı); görevim: yönetici girişi ve yönetici paneli. Benim dosyalarım: arayuz_admin.py.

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
AdminGiris sınıfını (arayuz_admin.py) şık ve eksiksiz yap:
1. Koyu lacivert (RENKLER["lacivert"]) üst bar ile müşteri panelinden görsel olarak ayrılsın (ödev bunu istiyor). Ortada beyaz bir kart içinde: "Yönetici Girişi" başlığı, kilit simgesi (🔒 yazısı yeterli), Kullanıcı adı ve Şifre kutuları (şifre show="*"), "Şifreyi göster" Checkbutton'ı, "Giriş Yap" ve "Ana Sayfa" butonları.
2. Enter tuşu giriş yapsın. Boş alan varsa "Kullanıcı adı ve şifre boş bırakılamaz" uyarısı.
3. giris_yap(): self.sistem.admin_giris(kullanici, sifre) True ise uygulama.goster("admin"), değilse "Kullanıcı adı ya da şifre hatalı" uyarısı, şifre kutusu temizlensin, panel açılmasın. 3 hatalı denemeden sonra butonu 10 saniye pasif yap (after ile) ve bunu kullanıcıya yaz.
4. yenile(): her açılışta kutular boşalsın, imleç kullanıcı adı kutusuna gelsin.
5. AdminPaneli sınıfına şimdilik dokunma, olduğu gibi kalsın.
arayuz_admin.py'nin TAMAMINI ver.

CEVABIN ŞEKLİ:
1. Önce ne yaptığını 3-4 cümleyle anlat.
2. Sonra değiştirdiğin dosyanın TAMAMINI tek kod bloğunda ver (import'lar dahil, ben dosyanın içini silip bunu yapıştıracağım). Birden fazla dosya değiştiyse her birini ayrı blokta, başında dosya adıyla ver. (Bu iş rapor ya da açıklama ise kod yerine istenen metnin tamamını ver.)
3. Sonra "Nasıl denerim" başlığıyla adım adım test listesi yaz (ne tıklayınca ne görmeliyim, hatalı giriş denemeleri dahil).
4. En sonda sunumda hocanın bu kısımla ilgili sorabileceği 3 soru ve kısa cevaplarını yaz.

DOSYALARIM (güncel halleri aşağıda):
--- arayuz_admin.py ---
<arayuz_admin.py içeriğini buraya yapıştır>
--- arayuz_ana.py ---
<arayuz_ana.py içeriğini buraya yapıştır>
--- stil.py ---
<stil.py içeriğini buraya yapıştır>
```

## 3.2 Sekmeler

`ttk.Notebook` ile her bölüm ayrı bir sekme. Her sekme için ayrı bir metotta kur ki `__init__` şişmesin:

```python
self.sekmeler = ttk.Notebook(self)
self.sekmeler.pack(fill="both", expand=True, padx=10, pady=10)
self.ozet_sekmesini_kur()
self.oda_sekmesini_kur()
self.rezervasyon_sekmesini_kur()
self.musteri_sekmesini_kur()
self.doluluk_sekmesini_kur()
self.grafik_sekmesini_kur()

def yenile(self):          # panel her açıldığında
    self.ozeti_yenile()
    self.oda_tablosunu_yenile()
    self.rezervasyon_tablosunu_yenile()
    self.musteri_tablosunu_yenile()
```

Bir sekmede değişiklik yapılınca (oda silme, iptal) `self.yenile()` çağır, diğer sekmeler de güncellensin.


**🤖 Yapay zekaya yapıştır** (promptu kopyala, en alttaki dosya adlarının altına o dosyaların güncel içeriğini yapıştır ya da dosyaları ekle, gönder. Gelen kodu dosyaya yapıştır, `python main.py` ile dene, çalışıyorsa Commit + Push):

```text
Sen deneyimli bir Python ve Tkinter geliştiricisisin. Bu işi baştan sona SEN yapacaksın: ben sadece verdiğin kodu dosyaya yapıştırıp çalıştıracağım. Yarım kod, "buraya kendin ekle", "..." ya da "geri kalanı aynı" YAZMA.

PROJE: Üniversite "Bilgisayar Programlama 2" dersi için 3 kişilik ekip olarak "Mini Otel Rezervasyon Sistemi" yazıyoruz. Otel Antalya'da. Ben Ataberk (Ataberk Mataracı); görevim: yönetici girişi ve yönetici paneli. Benim dosyalarım: arayuz_admin.py.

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
AdminPaneli'nin iskeletini kur (AdminGiris'e dokunma):
1. Üstte koyu lacivert bar: solda "Yönetim Paneli · " + OTEL_ADI, sağda "Çıkış" butonu (uygulama.goster("ana")).
2. ttk.Notebook ile 6 sekme: Özet, Odalar, Rezervasyonlar, Müşteriler, Doluluk, Grafik. Her sekme ayrı metotta kurulsun: _ozet_sekmesi, _odalar_sekmesi, _rezervasyonlar_sekmesi, _musteriler_sekmesi, _doluluk_sekmesi, _grafik_sekmesi. Odalar sekmesine mevcut oda tablosunu taşı (self.tablo adı korunsun ya da self.oda_tablosu yap, ama yenile() çalışsın). Diğer sekmelere şimdilik "Yakında" etiketi koy.
3. yenile(): her sekmenin kendi yenileme metodunu çağırsın (_ozet_yenile, _odalar_yenile, ... henüz boş olanlar pass). Bir sekmede veri değişince (oda silme, iptal) self.yenile() çağrılacak, böylece tüm sekmeler güncel kalacak.
4. Yardımcı metot: tablo_olustur(ebeveyn, kolonlar, basliklar, genislikler) → Scrollbar'lı Treeview döndürsün; tüm sekmeler bunu kullanacak. tabloyu_temizle(tablo) da ekle.
arayuz_admin.py'nin TAMAMINI ver.

CEVABIN ŞEKLİ:
1. Önce ne yaptığını 3-4 cümleyle anlat.
2. Sonra değiştirdiğin dosyanın TAMAMINI tek kod bloğunda ver (import'lar dahil, ben dosyanın içini silip bunu yapıştıracağım). Birden fazla dosya değiştiyse her birini ayrı blokta, başında dosya adıyla ver. (Bu iş rapor ya da açıklama ise kod yerine istenen metnin tamamını ver.)
3. Sonra "Nasıl denerim" başlığıyla adım adım test listesi yaz (ne tıklayınca ne görmeliyim, hatalı giriş denemeleri dahil).
4. En sonda sunumda hocanın bu kısımla ilgili sorabileceği 3 soru ve kısa cevaplarını yaz.

DOSYALARIM (güncel halleri aşağıda):
--- arayuz_admin.py ---
<arayuz_admin.py içeriğini buraya yapıştır>
--- arayuz_ana.py ---
<arayuz_ana.py içeriğini buraya yapıştır>
--- stil.py ---
<stil.py içeriğini buraya yapıştır>
```

## 3.3 Özet dashboard (13 Aralık sabah)

- [ ] `self.sistem.istatistikler()` sözlüğündeki değerleri büyük kutucuklar (Label) halinde göster: Toplam Oda, Aktif Rezervasyon, İptal, Müşteri, Toplam Gelir (TL).
- [ ] Bugünün doluluğu: `self.sistem.doluluk(date.today())["oran"]`.
- [ ] Ödev uyarısı: bu değerler **asla kodda sabit yazılmaz**, hep `OtelSistemi`'den gelir.


**🤖 Yapay zekaya yapıştır** (promptu kopyala, en alttaki dosya adlarının altına o dosyaların güncel içeriğini yapıştır ya da dosyaları ekle, gönder. Gelen kodu dosyaya yapıştır, `python main.py` ile dene, çalışıyorsa Commit + Push):

```text
Sen deneyimli bir Python ve Tkinter geliştiricisisin. Bu işi baştan sona SEN yapacaksın: ben sadece verdiğin kodu dosyaya yapıştırıp çalıştıracağım. Yarım kod, "buraya kendin ekle", "..." ya da "geri kalanı aynı" YAZMA.

PROJE: Üniversite "Bilgisayar Programlama 2" dersi için 3 kişilik ekip olarak "Mini Otel Rezervasyon Sistemi" yazıyoruz. Otel Antalya'da. Ben Ataberk (Ataberk Mataracı); görevim: yönetici girişi ve yönetici paneli. Benim dosyalarım: arayuz_admin.py.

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
AdminPaneli'nin "Özet" sekmesini (_ozet_sekmesi + _ozet_yenile) yaz:
1. 3x2 kart düzeni (grid): Toplam Oda, Aktif Rezervasyon, İptal Edilen, Müşteri Sayısı, Toplam Gelir, En Çok Tercih Edilen Oda Tipi. Her kart beyaz zemin, üstte küçük gri başlık, altta büyük renkli sayı (FONTLAR'da yoksa ("Segoe UI", 26, "bold")). Gelir "45.000 TL" biçiminde binlik ayraçlı.
2. Kartların altında geniş bir "Bugünün doluluğu" şeridi: self.sistem.doluluk(date.today()) ile "12 odadan 3'ü dolu · %25" ve ttk.Progressbar ile görsel çubuk.
3. Altında "Son 5 rezervasyon" küçük tablosu (self.sistem.rezervasyon_ara("") listesinin sonu): Rez No, Müşteri, Oda, Giriş, Durum.
4. Değerlerin HİÇBİRİ kodda sabit olmasın; hepsi self.sistem.istatistikler() ve doluluk()'tan gelsin. _ozet_yenile() çağrılınca güncellensin.
arayuz_admin.py'nin TAMAMINI ver.

CEVABIN ŞEKLİ:
1. Önce ne yaptığını 3-4 cümleyle anlat.
2. Sonra değiştirdiğin dosyanın TAMAMINI tek kod bloğunda ver (import'lar dahil, ben dosyanın içini silip bunu yapıştıracağım). Birden fazla dosya değiştiyse her birini ayrı blokta, başında dosya adıyla ver. (Bu iş rapor ya da açıklama ise kod yerine istenen metnin tamamını ver.)
3. Sonra "Nasıl denerim" başlığıyla adım adım test listesi yaz (ne tıklayınca ne görmeliyim, hatalı giriş denemeleri dahil).
4. En sonda sunumda hocanın bu kısımla ilgili sorabileceği 3 soru ve kısa cevaplarını yaz.

DOSYALARIM (güncel halleri aşağıda):
--- arayuz_admin.py ---
<arayuz_admin.py içeriğini buraya yapıştır>
--- stil.py ---
<stil.py içeriğini buraya yapıştır>
```

## 3.4 Oda yönetimi (13 Aralık sabah)

- [ ] Tablonun altında dört kutu (oda no, tip için Combobox `ODA_TIPLERI`, kapasite, fiyat) ve Ekle / Güncelle / Sil butonları.
- [ ] Tablodan bir satır seçilince kutular o odanın bilgileriyle dolsun (`self.tablo.bind("<<TreeviewSelect>>", self.oda_secildi)`).
- [ ] Sil'den önce `askyesno` ile onay; aktif rezervasyonlu oda için `OtelSistemi` uyarı verir, sen sadece `hata_goster(e)` ile gösterirsin.
- [ ] Fiyat güncelleyince program kapatıp açıldığında yeni fiyat duruyor mu? (Ödev bunu özellikle istiyor.)


**🤖 Yapay zekaya yapıştır** (promptu kopyala, en alttaki dosya adlarının altına o dosyaların güncel içeriğini yapıştır ya da dosyaları ekle, gönder. Gelen kodu dosyaya yapıştır, `python main.py` ile dene, çalışıyorsa Commit + Push):

```text
Sen deneyimli bir Python ve Tkinter geliştiricisisin. Bu işi baştan sona SEN yapacaksın: ben sadece verdiğin kodu dosyaya yapıştırıp çalıştıracağım. Yarım kod, "buraya kendin ekle", "..." ya da "geri kalanı aynı" YAZMA.

PROJE: Üniversite "Bilgisayar Programlama 2" dersi için 3 kişilik ekip olarak "Mini Otel Rezervasyon Sistemi" yazıyoruz. Otel Antalya'da. Ben Ataberk (Ataberk Mataracı); görevim: yönetici girişi ve yönetici paneli. Benim dosyalarım: arayuz_admin.py.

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
AdminPaneli'nin "Odalar" sekmesini tamamla:
1. Üstte oda tablosu: Oda No, Tip, Kapasite, Gecelik Fiyat ("1.500 TL"), ve bugün dolu mu (doluluk'tan "Dolu"/"Boş").
2. Altında form: Oda No (Entry), Tip (Combobox, ODA_TIPLERI, state="readonly"), Kapasite (Spinbox 1-10), Gecelik Fiyat (Entry). Butonlar: Ekle, Güncelle, Sil, Temizle.
3. Tablodan satır seçilince (<<TreeviewSelect>>, metot adı oda_secildi) form o odanın bilgileriyle dolsun ve Oda No kutusu güncelleme sırasında kilitlensin (state="disabled"); Temizle ile açılsın.
4. Ekle → self.sistem.oda_ekle(no, tip, kapasite, fiyat); Güncelle → self.sistem.oda_guncelle(no, tip, kapasite, fiyat); Sil → önce askyesno("Oda silinsin mi?"), sonra self.sistem.oda_sil(no). Kontrolleri (aynı numara, aktif rezervasyonlu oda, sayı yerine yazı, negatif fiyat) OtelSistemi yapıyor; sen sadece try/except ile hata_goster(e).
5. Başarılı her işlemden sonra yeşil kısa bir bilgi yazısı ("105 numaralı oda güncellendi"), form temizlensin ve self.yenile() (tüm sekmeler güncellensin).
arayuz_admin.py'nin TAMAMINI ver. "Nasıl denerim" kısmında fiyat güncellemesinin program kapatılıp açılınca kaldığını nasıl test edeceğimi de yaz.

CEVABIN ŞEKLİ:
1. Önce ne yaptığını 3-4 cümleyle anlat.
2. Sonra değiştirdiğin dosyanın TAMAMINI tek kod bloğunda ver (import'lar dahil, ben dosyanın içini silip bunu yapıştıracağım). Birden fazla dosya değiştiyse her birini ayrı blokta, başında dosya adıyla ver. (Bu iş rapor ya da açıklama ise kod yerine istenen metnin tamamını ver.)
3. Sonra "Nasıl denerim" başlığıyla adım adım test listesi yaz (ne tıklayınca ne görmeliyim, hatalı giriş denemeleri dahil).
4. En sonda sunumda hocanın bu kısımla ilgili sorabileceği 3 soru ve kısa cevaplarını yaz.

DOSYALARIM (güncel halleri aşağıda):
--- arayuz_admin.py ---
<arayuz_admin.py içeriğini buraya yapıştır>
--- stil.py ---
<stil.py içeriğini buraya yapıştır>
```

## 3.5 Rezervasyon yönetimi (13 Aralık öğleden sonra)

- [ ] Tablo sütunları: Rez No, Müşteri, Oda, Giriş, Çıkış, Kişi, Toplam, Durum.
- [ ] Arama kutusu: her tuşta ya da "Ara" butonunda `self.sistem.rezervasyon_ara(metin)`.
- [ ] Detay: seçili rezervasyonun tüm bilgileri `messagebox.showinfo` ya da yan panelde.
- [ ] Güncelle: oda, giriş, çıkış, kişi kutuları → `rezervasyon_guncelle(...)`. Çakışma kontrolünü `OtelSistemi` yapıyor.
- [ ] İptal: `askyesno` → `rezervasyon_iptal(...)` → `self.yenile()`.


**🤖 Yapay zekaya yapıştır** (promptu kopyala, en alttaki dosya adlarının altına o dosyaların güncel içeriğini yapıştır ya da dosyaları ekle, gönder. Gelen kodu dosyaya yapıştır, `python main.py` ile dene, çalışıyorsa Commit + Push):

```text
Sen deneyimli bir Python ve Tkinter geliştiricisisin. Bu işi baştan sona SEN yapacaksın: ben sadece verdiğin kodu dosyaya yapıştırıp çalıştıracağım. Yarım kod, "buraya kendin ekle", "..." ya da "geri kalanı aynı" YAZMA.

PROJE: Üniversite "Bilgisayar Programlama 2" dersi için 3 kişilik ekip olarak "Mini Otel Rezervasyon Sistemi" yazıyoruz. Otel Antalya'da. Ben Ataberk (Ataberk Mataracı); görevim: yönetici girişi ve yönetici paneli. Benim dosyalarım: arayuz_admin.py.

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
AdminPaneli'nin "Rezervasyonlar" sekmesini yaz:
1. Üstte arama kutusu ("Rez no, ad, telefon ya da oda no ile ara") ve durum filtresi (Combobox: Tümü / Aktif / İptal). Her tuşta (<KeyRelease>) self.sistem.rezervasyon_ara(metin) ile tablo filtrelensin.
2. Tablo: Rez No, Müşteri, Telefon, Oda, Giriş, Çıkış, Gece, Kişi, Toplam, Durum. İptal edilenler gri ve üstü çizili gibi görünsün (tag ile gri yazı). Tarihler tarih_yaz ile.
3. Butonlar: Detay, Güncelle, İptal Et. Seçim yoksa uyarı.
 - Detay: tüm bilgiler (oda tipi, gecelik fiyat, gece, indirim varsa) düzgün bir messagebox.showinfo ya da Toplevel'de.
 - Güncelle: bir Toplevel pencere açılsın; Oda No (Combobox, tüm odalar), Giriş, Çıkış, Kişi kutuları mevcut değerlerle dolu; Kaydet → self.sistem.rezervasyon_guncelle(rez_no, oda_no, giris, cikis, kisi). Çakışma kontrolünü OtelSistemi yapıyor, hatayı göster. Başarılıysa yeni toplamı bildir, pencereyi kapat.
 - İptal Et: sadece aktiflerde; askyesno → self.sistem.rezervasyon_iptal(no).
4. Her işlemden sonra self.yenile().
5. Tablonun altında "Toplam 8 rezervasyon · 6 aktif · 2 iptal" bilgi satırı.
arayuz_admin.py'nin TAMAMINI ver.

CEVABIN ŞEKLİ:
1. Önce ne yaptığını 3-4 cümleyle anlat.
2. Sonra değiştirdiğin dosyanın TAMAMINI tek kod bloğunda ver (import'lar dahil, ben dosyanın içini silip bunu yapıştıracağım). Birden fazla dosya değiştiyse her birini ayrı blokta, başında dosya adıyla ver. (Bu iş rapor ya da açıklama ise kod yerine istenen metnin tamamını ver.)
3. Sonra "Nasıl denerim" başlığıyla adım adım test listesi yaz (ne tıklayınca ne görmeliyim, hatalı giriş denemeleri dahil).
4. En sonda sunumda hocanın bu kısımla ilgili sorabileceği 3 soru ve kısa cevaplarını yaz.

DOSYALARIM (güncel halleri aşağıda):
--- arayuz_admin.py ---
<arayuz_admin.py içeriğini buraya yapıştır>
--- stil.py ---
<stil.py içeriğini buraya yapıştır>
```

## 3.6 Müşteri listesi

- [ ] `musterileri_getir()` sözlüklerini tabloya bas: Ad, Soyad, Telefon, Rez No, Oda, Giriş, Çıkış.
- [ ] Arama: ad, telefon, rez no ya da oda no içinde geçen satırlar kalsın (liste üzerinde basit bir `if metin in ...` filtresi yeterli).


**🤖 Yapay zekaya yapıştır** (promptu kopyala, en alttaki dosya adlarının altına o dosyaların güncel içeriğini yapıştır ya da dosyaları ekle, gönder. Gelen kodu dosyaya yapıştır, `python main.py` ile dene, çalışıyorsa Commit + Push):

```text
Sen deneyimli bir Python ve Tkinter geliştiricisisin. Bu işi baştan sona SEN yapacaksın: ben sadece verdiğin kodu dosyaya yapıştırıp çalıştıracağım. Yarım kod, "buraya kendin ekle", "..." ya da "geri kalanı aynı" YAZMA.

PROJE: Üniversite "Bilgisayar Programlama 2" dersi için 3 kişilik ekip olarak "Mini Otel Rezervasyon Sistemi" yazıyoruz. Otel Antalya'da. Ben Ataberk (Ataberk Mataracı); görevim: yönetici girişi ve yönetici paneli. Benim dosyalarım: arayuz_admin.py.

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
AdminPaneli'nin "Müşteriler" sekmesini yaz:
1. self.sistem.musterileri_getir() sözlüklerini tabloya bas: Ad, Soyad, Telefon, Rez No, Oda, Giriş, Çıkış, Durum (giris/cikis date ise tarih_yaz ile).
2. Üstte arama kutusu: ad, soyad, telefon, rez no ya da oda no içinde aranan metin geçen satırlar kalsın (büyük/küçük harf duyarsız, Türkçe İ/ı için casefold kullan). "Sadece şu an oteldekiler" Checkbutton'ı: işaretliyse giriş <= bugün < çıkış ve durum aktif olanlar.
3. Kolon başlığına tıklayınca o kolona göre sıralansın (tekrar tıklayınca ters).
4. Altta "Toplam X kayıt, Y farklı müşteri (telefona göre)" yazısı.
arayuz_admin.py'nin TAMAMINI ver.

CEVABIN ŞEKLİ:
1. Önce ne yaptığını 3-4 cümleyle anlat.
2. Sonra değiştirdiğin dosyanın TAMAMINI tek kod bloğunda ver (import'lar dahil, ben dosyanın içini silip bunu yapıştıracağım). Birden fazla dosya değiştiyse her birini ayrı blokta, başında dosya adıyla ver. (Bu iş rapor ya da açıklama ise kod yerine istenen metnin tamamını ver.)
3. Sonra "Nasıl denerim" başlığıyla adım adım test listesi yaz (ne tıklayınca ne görmeliyim, hatalı giriş denemeleri dahil).
4. En sonda sunumda hocanın bu kısımla ilgili sorabileceği 3 soru ve kısa cevaplarını yaz.

DOSYALARIM (güncel halleri aşağıda):
--- arayuz_admin.py ---
<arayuz_admin.py içeriğini buraya yapıştır>
--- stil.py ---
<stil.py içeriğini buraya yapıştır>
```

## 3.7 Doluluk ekranı

- [ ] Tarih kutusu (GG.AA.YYYY) + "Göster" butonu.
- [ ] `sonuc = self.sistem.doluluk(tarih)` → iki tablo: dolu odalar (oda no, tip, müşteri adı, çıkış tarihi) ve boş odalar.
- [ ] Altta büyük yazıyla: "12 odadan 9'u dolu, doluluk oranı %75".


**🤖 Yapay zekaya yapıştır** (promptu kopyala, en alttaki dosya adlarının altına o dosyaların güncel içeriğini yapıştır ya da dosyaları ekle, gönder. Gelen kodu dosyaya yapıştır, `python main.py` ile dene, çalışıyorsa Commit + Push):

```text
Sen deneyimli bir Python ve Tkinter geliştiricisisin. Bu işi baştan sona SEN yapacaksın: ben sadece verdiğin kodu dosyaya yapıştırıp çalıştıracağım. Yarım kod, "buraya kendin ekle", "..." ya da "geri kalanı aynı" YAZMA.

PROJE: Üniversite "Bilgisayar Programlama 2" dersi için 3 kişilik ekip olarak "Mini Otel Rezervasyon Sistemi" yazıyoruz. Otel Antalya'da. Ben Ataberk (Ataberk Mataracı); görevim: yönetici girişi ve yönetici paneli. Benim dosyalarım: arayuz_admin.py.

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
AdminPaneli'nin "Doluluk" sekmesini yaz:
1. Üstte tarih kutusu (GG.AA.YYYY, varsayılan bugün), "Göster", "Bugün", "◀ Önceki gün", "Sonraki gün ▶" butonları.
2. sonuc = self.sistem.doluluk(tarih) → yan yana iki tablo: "Dolu Odalar" (Oda No, Tip, Müşteri (rez.musteri.tam_ad), Telefon, Çıkış tarihi) ve "Boş Odalar" (Oda No, Tip, Kapasite, Fiyat). Başlıklarda sayı: "Dolu Odalar (9)".
3. Altta büyük yazıyla "12 odadan 9'u dolu, doluluk oranı %75" ve ttk.Progressbar. Oran %80 üstüyse yazı turuncu.
4. Hatalı tarihte TarihHatasi hata_goster ile gösterilsin.
arayuz_admin.py'nin TAMAMINI ver.

CEVABIN ŞEKLİ:
1. Önce ne yaptığını 3-4 cümleyle anlat.
2. Sonra değiştirdiğin dosyanın TAMAMINI tek kod bloğunda ver (import'lar dahil, ben dosyanın içini silip bunu yapıştıracağım). Birden fazla dosya değiştiyse her birini ayrı blokta, başında dosya adıyla ver. (Bu iş rapor ya da açıklama ise kod yerine istenen metnin tamamını ver.)
3. Sonra "Nasıl denerim" başlığıyla adım adım test listesi yaz (ne tıklayınca ne görmeliyim, hatalı giriş denemeleri dahil).
4. En sonda sunumda hocanın bu kısımla ilgili sorabileceği 3 soru ve kısa cevaplarını yaz.

DOSYALARIM (güncel halleri aşağıda):
--- arayuz_admin.py ---
<arayuz_admin.py içeriğini buraya yapıştır>
--- stil.py ---
<stil.py içeriğini buraya yapıştır>
```

## 3.8 Ek özellik: Matplotlib doluluk grafiği (sadece temel her şey çalışınca)

Matplotlib kurulu değilse program çökmesin diye import `try` içinde. Başka bilgisayarda çalıştırma testinde bu önemli.

```python
import tkinter as tk
from datetime import date, timedelta

try:
    from matplotlib.figure import Figure
    from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
    MATPLOTLIB_VAR = True
except ImportError:
    MATPLOTLIB_VAR = False

def doluluk_grafigi_ciz(ebeveyn, sistem, gun_sayisi=14):
    """Bugünden itibaren gun_sayisi gün için doluluk oranı çizgi grafiği."""
    if not MATPLOTLIB_VAR:
        tk.Label(ebeveyn, text="Grafik için matplotlib kurulu değil (pip install matplotlib).").pack()
        return None
    gunler = [date.today() + timedelta(days=i) for i in range(gun_sayisi)]
    oranlar = [sistem.doluluk(g)["oran"] for g in gunler]
    fig = Figure(figsize=(7, 3), dpi=100)
    ax = fig.add_subplot()
    ax.plot([g.strftime("%d.%m") for g in gunler], oranlar, marker="o", color="#0E7490")
    ax.set_ylim(0, 100)
    ax.set_ylabel("Doluluk (%)")
    ax.set_title("Önümüzdeki günlerin doluluk oranı")
    ax.tick_params(axis="x", rotation=45)
    fig.tight_layout()
    tuval = FigureCanvasTkAgg(fig, master=ebeveyn)
    tuval.draw()
    tuval.get_tk_widget().pack(fill="both", expand=True)
    return tuval
```

- [ ] "Grafik" sekmesinde `doluluk_grafigi_ciz(self.grafik_sekmesi, self.sistem)` çağrılıyor.
- [ ] Yeni rezervasyondan sonra grafik güncelleniyor (eski tuvali `destroy()` edip yeniden çiz).


**🤖 Yapay zekaya yapıştır** (promptu kopyala, en alttaki dosya adlarının altına o dosyaların güncel içeriğini yapıştır ya da dosyaları ekle, gönder. Gelen kodu dosyaya yapıştır, `python main.py` ile dene, çalışıyorsa Commit + Push):

```text
Sen deneyimli bir Python ve Tkinter geliştiricisisin. Bu işi baştan sona SEN yapacaksın: ben sadece verdiğin kodu dosyaya yapıştırıp çalıştıracağım. Yarım kod, "buraya kendin ekle", "..." ya da "geri kalanı aynı" YAZMA.

PROJE: Üniversite "Bilgisayar Programlama 2" dersi için 3 kişilik ekip olarak "Mini Otel Rezervasyon Sistemi" yazıyoruz. Otel Antalya'da. Ben Ataberk (Ataberk Mataracı); görevim: yönetici girişi ve yönetici paneli. Benim dosyalarım: arayuz_admin.py.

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
Ek özelliğim: "Grafik" sekmesinde Matplotlib ile doluluk grafiği.
1. Dosyanın başında: try: import matplotlib; matplotlib.use("TkAgg"); from matplotlib.figure import Figure; from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg; MATPLOTLIB_VAR = True / except ImportError: MATPLOTLIB_VAR = False. Kurulu değilse sekmede "Grafik için: pip install matplotlib" yazsın, program çökmesin.
2. Modül seviyesinde doluluk_grafigi_ciz(cerceve, sistem, gun_sayisi=14) fonksiyonu: bugünden itibaren her gün için sistem.doluluk(gun)["oran"]; çubuk grafik, x ekseni "15.12" gibi kısa tarih, y ekseni 0-100 "%", başlık "Önümüzdeki 14 günün doluluk oranı". Çubuklar deniz mavisi, %80 ve üstü portakal; her çubuğun üstünde yüzde yazsın. plt.show KULLANMA; Figure + FigureCanvasTkAgg ile çerçevenin içine çiz, canvas'ı döndür.
3. Sekmede "7 gün / 14 gün / 30 gün" seçimi (Radiobutton) ve "Yenile" butonu. Yanına ikinci küçük grafik: oda tiplerine göre aktif rezervasyon sayısı (pasta grafik).
4. _grafik_yenile(): eski canvas'ı get_tk_widget().destroy() ile silip yeniden çizsin; self.yenile() çağrılınca grafik de güncellensin.
arayuz_admin.py'nin TAMAMINI ver. Sunumda anlatmam için grafik kodunun her bloğunu kısaca açıkla ve "pip install matplotlib" kurulumunu Windows için adım adım yaz.

CEVABIN ŞEKLİ:
1. Önce ne yaptığını 3-4 cümleyle anlat.
2. Sonra değiştirdiğin dosyanın TAMAMINI tek kod bloğunda ver (import'lar dahil, ben dosyanın içini silip bunu yapıştıracağım). Birden fazla dosya değiştiyse her birini ayrı blokta, başında dosya adıyla ver. (Bu iş rapor ya da açıklama ise kod yerine istenen metnin tamamını ver.)
3. Sonra "Nasıl denerim" başlığıyla adım adım test listesi yaz (ne tıklayınca ne görmeliyim, hatalı giriş denemeleri dahil).
4. En sonda sunumda hocanın bu kısımla ilgili sorabileceği 3 soru ve kısa cevaplarını yaz.

DOSYALARIM (güncel halleri aşağıda):
--- arayuz_admin.py ---
<arayuz_admin.py içeriğini buraya yapıştır>
--- stil.py ---
<stil.py içeriğini buraya yapıştır>
```

## 3.9 Sık hatalar

- Treeview'e tekrar doldururken satırlar ikileniyor → önce `self.tablo.delete(*self.tablo.get_children())`.
- Combobox'a yazı yazılabiliyor → `state="readonly"`.
- Matplotlib penceresi ayrı açılıyor → `plt.show()` değil, yukarıdaki gibi `FigureCanvasTkAgg` kullan.


**🤖 Yapay zekaya yapıştır** (promptu kopyala, en alttaki dosya adlarının altına o dosyaların güncel içeriğini yapıştır ya da dosyaları ekle, gönder. Gelen kodu dosyaya yapıştır, `python main.py` ile dene, çalışıyorsa Commit + Push):

```text
Sen deneyimli bir Python ve Tkinter geliştiricisisin. Bu işi baştan sona SEN yapacaksın: ben sadece verdiğin kodu dosyaya yapıştırıp çalıştıracağım. Yarım kod, "buraya kendin ekle", "..." ya da "geri kalanı aynı" YAZMA.

PROJE: Üniversite "Bilgisayar Programlama 2" dersi için 3 kişilik ekip olarak "Mini Otel Rezervasyon Sistemi" yazıyoruz. Otel Antalya'da. Ben Ataberk (Ataberk Mataracı); görevim: yönetici girişi ve yönetici paneli. Benim dosyalarım: arayuz_admin.py.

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
Yönetici tarafının son kontrolünü ve cilasını yap:
1. Dosyamda şu hataları ara ve düzelt: temizlenmeden doldurulan Treeview (satır ikilenmesi), readonly olmayan Combobox, plt.show ile ayrı pencere açılması, command=self.metot() (parantezli), aynı Frame içinde pack+grid, yakalanmayan hatalar, kodda sabit yazılmış sayılar, sekmeler arası yenile() eksikliği, kullanılmayan import'lar.
2. Tüm akışı zihinde test et: yanlış şifre, boş şifre, doğru giriş → özet → oda ekle (aynı numara, yazı ile fiyat) → güncelle → aktif rezervasyonlu oda sil → rezervasyon ara, güncelle (çakışan tarih), iptal → müşteriler araması → doluluk (hatalı tarih) → grafik → çıkış → tekrar giriş (kutular boş mu). Her birinde program kapanmadan anlaşılır mesaj çıkıyor mu?
3. Görsel cila: boşluklar tutarlı, pencere küçülünce düzen bozulmuyor, tüm yazılar Türkçe.
arayuz_admin.py'nin TAMAMINI ver ve neyi neden değiştirdiğini madde madde yaz.

CEVABIN ŞEKLİ:
1. Önce ne yaptığını 3-4 cümleyle anlat.
2. Sonra değiştirdiğin dosyanın TAMAMINI tek kod bloğunda ver (import'lar dahil, ben dosyanın içini silip bunu yapıştıracağım). Birden fazla dosya değiştiyse her birini ayrı blokta, başında dosya adıyla ver. (Bu iş rapor ya da açıklama ise kod yerine istenen metnin tamamını ver.)
3. Sonra "Nasıl denerim" başlığıyla adım adım test listesi yaz (ne tıklayınca ne görmeliyim, hatalı giriş denemeleri dahil).
4. En sonda sunumda hocanın bu kısımla ilgili sorabileceği 3 soru ve kısa cevaplarını yaz.

DOSYALARIM (güncel halleri aşağıda):
--- arayuz_admin.py ---
<arayuz_admin.py içeriğini buraya yapıştır>
--- arayuz_ana.py ---
<arayuz_ana.py içeriğini buraya yapıştır>
--- stil.py ---
<stil.py içeriğini buraya yapıştır>
```

## 3.10 Rapor ve sunum (13 Aralık akşam)

- [ ] Yönetici gereksinim analizi: yöneticinin yapabildiği işlemler ve karşıladıkları gereksinimler.
- [ ] Akış şemaları: yönetici giriş kontrolü ve tarih çakışması kontrolü (algoritmayı Salim'le birlikte kontrol edin).
- [ ] Giriş, özet, odalar, rezervasyonlar, müşteriler, doluluk ve grafik ekran görüntüleri, her birinin altında açıklama.
- [ ] Yanlış şifre ve aktif rezervasyonlu oda silme uyarılarının ekran görüntüleri.
- [ ] Sunumda kendi slaytların ve kapanış.


**🤖 Yapay zekaya yapıştır** (promptu kopyala, en alttaki dosya adlarının altına o dosyaların güncel içeriğini yapıştır ya da dosyaları ekle, gönder. Gelen kodu dosyaya yapıştır, `python main.py` ile dene, çalışıyorsa Commit + Push):

```text
Sen deneyimli bir Python ve Tkinter geliştiricisisin. Bu işi baştan sona SEN yapacaksın: ben sadece verdiğin kodu dosyaya yapıştırıp çalıştıracağım. Yarım kod, "buraya kendin ekle", "..." ya da "geri kalanı aynı" YAZMA.

PROJE: Üniversite "Bilgisayar Programlama 2" dersi için 3 kişilik ekip olarak "Mini Otel Rezervasyon Sistemi" yazıyoruz. Otel Antalya'da. Ben Ataberk (Ataberk Mataracı); görevim: yönetici girişi ve yönetici paneli. Benim dosyalarım: arayuz_admin.py.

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
Proje raporunun yönetici tarafı bölümlerini ve sunum slaytlarımı YAZ (Word'e yapıştırılacak düzende, akademik ama anlaşılır Türkçe):
1. Yönetici gereksinim analizi tablosu: İşlem | Karşıladığı ödev gereksinimi | Sekme | Kullanılan OtelSistemi metodu.
2. İki akış şemasını draw.io'da çizebileceğim şekilde adım adım tarif et: yönetici giriş kontrolü (hatalı deneme sayacı dahil) ve tarih çakışması kontrolü (Rezervasyon.cakisiyor_mu ve OtelSistemi.oda_musait_mi mantığına göre). Kutu tiplerini (oval, dikdörtgen, baklava, paralelkenar) ve Evet/Hayır oklarını yaz. Mermaid flowchart kodunu da ver.
3. Ekran görüntüsü açıklamaları: giriş ekranı, yanlış şifre uyarısı, özet, odalar (ekle/güncelle/sil), aktif rezervasyonlu oda silme uyarısı, rezervasyonlar (arama, güncelleme penceresi, iptal), müşteriler, doluluk, grafik. Her biri için "[Şekil X: ...]" ve 2-3 cümle.
4. Sunum: 5 slaytlık içerik (başlık + 3-4 madde) ve her slayt için 30-40 saniyelik konuşma metni: yönetici girişi ve güvenlik, özet ve gelir, oda ve rezervasyon yönetimi, doluluk, Matplotlib grafiği (ek özelliğim) + kapanış slaytı (teşekkür, ekip). Canlı demo sırasını da yaz.

CEVABIN ŞEKLİ:
1. Önce ne yaptığını 3-4 cümleyle anlat.
2. Sonra değiştirdiğin dosyanın TAMAMINI tek kod bloğunda ver (import'lar dahil, ben dosyanın içini silip bunu yapıştıracağım). Birden fazla dosya değiştiyse her birini ayrı blokta, başında dosya adıyla ver. (Bu iş rapor ya da açıklama ise kod yerine istenen metnin tamamını ver.)
3. Sonra "Nasıl denerim" başlığıyla adım adım test listesi yaz (ne tıklayınca ne görmeliyim, hatalı giriş denemeleri dahil).
4. En sonda sunumda hocanın bu kısımla ilgili sorabileceği 3 soru ve kısa cevaplarını yaz.

DOSYALARIM (güncel halleri aşağıda):
--- arayuz_admin.py ---
<arayuz_admin.py içeriğini buraya yapıştır>
--- sistem.py ---
<sistem.py içeriğini buraya yapıştır>
```
