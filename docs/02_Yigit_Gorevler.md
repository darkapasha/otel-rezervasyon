# Görev 2: Mustafa Yiğit Koçer (müşteri arayüzü ve tasarım)

> Önce [ana planı](00_ANA_PLAN.md) oku: kurulum, ortak mimari ve kurallar orada. Yapılacaklar ayrıca GitHub'da [Issues](https://github.com/darkapasha/otel-rezervasyon/issues) sekmesinde sana atanmış durumda. Bir görevi bitirince aşağıdaki kutucuğu işaretle ve issue'yu kapat.

## Yapay zeka ile nasıl çalışacaksın

Her görevin altındaki **🤖 Yapay zekaya yapıştır** kutusunu **sırayla** kullan. Kutudaki metnin tamamını kopyala, en alttaki "DOSYALARIM" kısmında yazan her dosyanın altına o dosyanın güncel içeriğini yapıştır (ya da dosyaları sohbete ekle), gönder. Gelen kodu dosyana yapıştır, `python main.py` ile çalıştır, "Nasıl denerim" listesini dene. Çalışıyorsa Commit + Push, sonra sıradaki kutu. Hata alırsan ana plandaki ["Hata aldım" promptunu](00_ANA_PLAN.md#yapay-zeka-ile-çalışma-herkes-okusun) aynı sohbette gönder.

Yiğit, kullanıcının ilk gördüğü her şeyi yapıyor: ana ekran, tasarım dili ve müşteri paneli. Hoca ilk buna bakacak. Tarih hesabı, çakışma ya da JSON yazmıyorsun; hepsini `self.sistem` üzerinden hazır metot olarak çağırıyorsun.

## 2.0 Ekranlar

| Ekran | Sınıf | Ne gösterir |
| --- | --- | --- |
| Ana giriş | `AnaEkran` (`arayuz_ana.py`) | Otel adı, Antalya görseli, "Müşteri Paneli" ve "Yönetici Girişi" butonları |
| Müşteri paneli | `MusteriPaneli` (`arayuz_musteri.py`) | Odalar tablosu, uygun oda arama, rezervasyon formu, sorgulama ve iptal |

Müşteri panelinin içi için önerimiz `ttk.Notebook` ile üç sekme: **Odalar ve Arama**, **Rezervasyon Yap**, **Rezervasyonum**. Ya da tek sayfada üst üste; tasarım senin kararın.

## 2.1 İlk iş (12 Aralık gece)

- [ ] "Ortak kurulum"u bitir, `python main.py` ekran görüntüsünü gruba at.
- [ ] `stil.py`'deki renkleri ve yazı tiplerini beğenmediysen değiştir. Herkes oradan okuduğu için tek yerden değişir.
- [ ] Telifsiz bir Antalya/otel görseli bul (Unsplash, Pexels), **önceden** 800x300 gibi uygun boyuta küçült ve `gorseller/ana.png` olarak kaydet.


**🤖 Yapay zekaya yapıştır** (promptu kopyala, en alttaki dosya adlarının altına o dosyaların güncel içeriğini yapıştır ya da dosyaları ekle, gönder. Gelen kodu dosyaya yapıştır, `python main.py` ile dene, çalışıyorsa Commit + Push):

```text
Sen deneyimli bir Python ve Tkinter geliştiricisisin. Bu işi baştan sona SEN yapacaksın: ben sadece verdiğin kodu dosyaya yapıştırıp çalıştıracağım. Yarım kod, "buraya kendin ekle", "..." ya da "geri kalanı aynı" YAZMA.

PROJE: Üniversite "Bilgisayar Programlama 2" dersi için 3 kişilik ekip olarak "Mini Otel Rezervasyon Sistemi" yazıyoruz. Otel Antalya'da. Ben Yiğit (Mustafa Yiğit Koçer); görevim: ana pencere, tasarım ve müşteri paneli. Benim dosyalarım: stil.py, arayuz_ana.py, arayuz_musteri.py, gorseller/.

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
Uygulamanın tasarım dilini kur. Antalya teması: deniz mavisi, kum beji, portakal turuncusu. Sade ama şık ve modern görünsün, hoca ilk buna bakacak.
1. stil.py: mevcut OTEL_ADI, RENKLER ve FONTLAR anahtarlarını KORU, yanına gerekenleri ekle (ör. "deniz_koyu", "portakal_koyu" hover için, "gri_acik" tablo satırı için, "kirmizi" hata/iptal için, "yesil" başarılı için; FONTLAR'a "buyuk_sayi", "kucuk"). Bir stil_uygula(pencere) fonksiyonu yaz: ttk.Style ile "clam" temasını seç; Treeview (satır yüksekliği 28, başlık deniz mavisi zemin beyaz yazı, seçili satır portakal), Treeview.Heading, TNotebook ve TNotebook.Tab (seçili sekme deniz mavisi), TCombobox, TEntry, TScrollbar stillerini RENKLER'den ayarla.
2. arayuz_ana.py: Uygulama.__init__ içinde stil_uygula(self) çağır, pencere başlığı OTEL_ADI, pencere boyutu 1100x700, minsize 950x620, ekranın ortasında açılsın. BasePanel.buton metodu üzerine gelince (Enter/Leave) koyu turuncuya dönsün. BasePanel'e başlık çubuğu yapan yardımcı bir ust_bar(yazi, renk) metodu ekle (diğer paneller kullanabilsin), içinde sağda "Ana Sayfa" butonu olsun.
3. Başka hiçbir sınıfın ya da metodun adını değiştirme; hata_goster, Uygulama.sayfa_ekle, goster aynen kalsın.
Ayrıca: Unsplash ya da Pexels'ten telifsiz bir Antalya/deniz/otel görselini 800x300 PNG olarak Windows'ta ek program kurmadan (Paint: Yeniden Boyutlandır + Kırp) nasıl hazırlayıp gorseller/ana.png olarak kaydedeceğimi adım adım yaz.

CEVABIN ŞEKLİ:
1. Önce ne yaptığını 3-4 cümleyle anlat.
2. Sonra değiştirdiğin dosyanın TAMAMINI tek kod bloğunda ver (import'lar dahil, ben dosyanın içini silip bunu yapıştıracağım). Birden fazla dosya değiştiyse her birini ayrı blokta, başında dosya adıyla ver. (Bu iş rapor ya da açıklama ise kod yerine istenen metnin tamamını ver.)
3. Sonra "Nasıl denerim" başlığıyla adım adım test listesi yaz (ne tıklayınca ne görmeliyim, hatalı giriş denemeleri dahil).
4. En sonda sunumda hocanın bu kısımla ilgili sorabileceği 3 soru ve kısa cevaplarını yaz.

DOSYALARIM (güncel halleri aşağıda):
--- stil.py ---
<stil.py içeriğini buraya yapıştır>
--- arayuz_ana.py ---
<arayuz_ana.py içeriğini buraya yapıştır>
```

## 2.2 Ana ekran görseli

`tk.PhotoImage` PNG açabilir, ek kütüphane gerekmez. Ama görseli büyütüp küçültemez, o yüzden dosyayı önceden doğru boyutta hazırla.

```python
from pathlib import Path

GORSEL_KLASORU = Path(__file__).resolve().parent / "gorseller"


**🤖 Yapay zekaya yapıştır** (promptu kopyala, en alttaki dosya adlarının altına o dosyaların güncel içeriğini yapıştır ya da dosyaları ekle, gönder. Gelen kodu dosyaya yapıştır, `python main.py` ile dene, çalışıyorsa Commit + Push):

```text
Sen deneyimli bir Python ve Tkinter geliştiricisisin. Bu işi baştan sona SEN yapacaksın: ben sadece verdiğin kodu dosyaya yapıştırıp çalıştıracağım. Yarım kod, "buraya kendin ekle", "..." ya da "geri kalanı aynı" YAZMA.

PROJE: Üniversite "Bilgisayar Programlama 2" dersi için 3 kişilik ekip olarak "Mini Otel Rezervasyon Sistemi" yazıyoruz. Otel Antalya'da. Ben Yiğit (Mustafa Yiğit Koçer); görevim: ana pencere, tasarım ve müşteri paneli. Benim dosyalarım: stil.py, arayuz_ana.py, arayuz_musteri.py, gorseller/.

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
AnaEkran sınıfını (arayuz_ana.py) şık bir karşılama ekranına çevir:
1. Yerleşim (yukarıdan aşağı, ortalı): büyük otel adı (stil.OTEL_ADI, deniz mavisi), altında turuncu "Antalya" ve kısa bir slogan ("Akdeniz'in kalbinde huzurlu bir konaklama" gibi), ortada gorseller/ana.png görseli, altında yan yana iki büyük buton: "Müşteri Paneli" (uygulama.goster("musteri")) ve "Yönetici Girişi" (uygulama.goster("admin_giris")), en altta küçük gri yazıyla "Bilgisayar Programlama 2 Projesi".
2. Görsel: tk.PhotoImage ile, yol Path(__file__).resolve().parent / "gorseller" / "ana.png". self.gorsel olarak sakla (neden gerektiğini yorumla açıkla). Dosya yoksa ya da açılamazsa (tk.TclError) program çökmesin; görselin yerine deniz mavisi zeminli, 800x300 boyutunda içinde beyaz "☀ Antalya" yazan bir Frame/Canvas göster.
3. AnaEkran.yenile() boş kalabilir ama metot dursun.
Sadece arayuz_ana.py'nin TAMAMINI ver (Uygulama, BasePanel, hata_goster dahil, onları bozmadan).

CEVABIN ŞEKLİ:
1. Önce ne yaptığını 3-4 cümleyle anlat.
2. Sonra değiştirdiğin dosyanın TAMAMINI tek kod bloğunda ver (import'lar dahil, ben dosyanın içini silip bunu yapıştıracağım). Birden fazla dosya değiştiyse her birini ayrı blokta, başında dosya adıyla ver. (Bu iş rapor ya da açıklama ise kod yerine istenen metnin tamamını ver.)
3. Sonra "Nasıl denerim" başlığıyla adım adım test listesi yaz (ne tıklayınca ne görmeliyim, hatalı giriş denemeleri dahil).
4. En sonda sunumda hocanın bu kısımla ilgili sorabileceği 3 soru ve kısa cevaplarını yaz.

DOSYALARIM (güncel halleri aşağıda):
--- stil.py ---
<stil.py içeriğini buraya yapıştır>
--- arayuz_ana.py ---
<arayuz_ana.py içeriğini buraya yapıştır>
```

# AnaEkran.__init__ içinde, başlıktan önce:
try:
    self.gorsel = tk.PhotoImage(file=GORSEL_KLASORU / "ana.png")   # self. ile sakla!
    tk.Label(self, image=self.gorsel, bg=RENKLER["kum"]).pack(pady=(20, 0))
except tk.TclError:
    pass    # görsel yoksa program yine açılır
```

`self.gorsel` yerine düz `gorsel` yazarsan Python değişkeni silince görsel boş görünür. En sık yapılan Tkinter hatası budur.

## 2.3 Odaları listeleme ve uygun oda arama

İskeletteki `arayuz_musteri.py` bu kısmı içeriyor; sen tasarımını ve yerleşimini düzenleyeceksin.

```python
import tkinter as tk
from tkinter import messagebox, ttk

from arayuz_ana import BasePanel, hata_goster
from modeller import ODA_TIPLERI
from stil import FONTLAR, RENKLER


class MusteriPaneli(BasePanel):
    def __init__(self, uygulama, sistem):
        super().__init__(uygulama, sistem)
        self.buton(self, "Ana Sayfa", lambda: uygulama.goster("ana")).pack(anchor="w", padx=10, pady=8)

        # --- arama formu ---
        form = tk.Frame(self, bg=RENKLER["kum"])
        form.pack(fill="x", padx=10)
        self.giris = self.etiketli_kutu(form, "Giriş (GG.AA.YYYY)", 0)
        self.cikis = self.etiketli_kutu(form, "Çıkış (GG.AA.YYYY)", 1)
        self.kisi = self.etiketli_kutu(form, "Kişi", 2)
        tk.Label(form, text="Oda tipi", bg=RENKLER["kum"]).grid(row=0, column=3)
        self.tip = ttk.Combobox(form, values=("Tümü",) + ODA_TIPLERI, state="readonly", width=14)
        self.tip.current(0)
        self.tip.grid(row=1, column=3, padx=4)
        self.buton(form, "Uygun Oda Ara", self.ara).grid(row=1, column=4, padx=8)

        # --- oda tablosu (Treeview + Scrollbar) ---
        kutu = tk.Frame(self)
        kutu.pack(fill="both", expand=True, padx=10, pady=10)
        kolonlar = ("no", "tip", "kapasite", "fiyat")
        self.tablo = ttk.Treeview(kutu, columns=kolonlar, show="headings", height=10)
        for kolon, baslik in zip(kolonlar, ("Oda No", "Tip", "Kapasite", "Gecelik (TL)")):
            self.tablo.heading(kolon, text=baslik)
            self.tablo.column(kolon, anchor="center")
        kaydirma = ttk.Scrollbar(kutu, orient="vertical", command=self.tablo.yview)
        self.tablo.configure(yscrollcommand=kaydirma.set)
        self.tablo.pack(side="left", fill="both", expand=True)
        kaydirma.pack(side="right", fill="y")

    def etiketli_kutu(self, ebeveyn, yazi, sutun):
        tk.Label(ebeveyn, text=yazi, bg=RENKLER["kum"]).grid(row=0, column=sutun, padx=4)
        kutu = tk.Entry(ebeveyn, width=14)
        kutu.grid(row=1, column=sutun, padx=4)
        return kutu

    def tabloyu_doldur(self, odalar):
        self.tablo.delete(*self.tablo.get_children())
        for oda in odalar:
            self.tablo.insert("", "end", values=(oda.oda_no, oda.tip, oda.kapasite, f"{oda.fiyat:.0f}"))

    def yenile(self):
        self.tabloyu_doldur(self.sistem.odalari_getir())

    def ara(self):
        try:
            odalar = self.sistem.uygun_odalari_bul(self.giris.get(), self.cikis.get(),
                                                   self.kisi.get(), self.tip.get())
        except Exception as e:
            hata_goster(e)
            return
        self.tabloyu_doldur(odalar)
        if not odalar:
            messagebox.showinfo("Sonuç", "Bu tarihlerde uygun oda yok.")

    def onay_ozeti_goster(self, oda_no):
        """Rezervasyondan önce özet gösterir, kullanıcı Evet derse True döner."""
        gece, ara_toplam, indirim, toplam = self.sistem.ucret_hesapla(
            oda_no, self.giris.get(), self.cikis.get())
        oda = self.sistem.oda_bul(oda_no)
        metin = (f"Oda: {oda}\nGiriş: {self.giris.get()}   Çıkış: {self.cikis.get()}\n"
                 f"Gece: {gece}   Gecelik: {oda.fiyat:.0f} TL\n")
        if indirim:
            metin += f"Ara toplam: {ara_toplam:.0f} TL\n7+ gece indirimi: -{indirim:.0f} TL\n"
        metin += f"TOPLAM: {toplam:.0f} TL\n\nRezervasyon oluşturulsun mu?"
        return messagebox.askyesno("Rezervasyon özeti", metin)
```

- [ ] Panel açılınca tüm odalar tabloda görünüyor (`yenile`).
- [ ] Tarih, kişi ve tip girip "Uygun Oda Ara" → sadece uygun odalar kalıyor.
- [ ] Hatalı girişte uyarı penceresi çıkıyor, program kapanmıyor.


**🤖 Yapay zekaya yapıştır** (promptu kopyala, en alttaki dosya adlarının altına o dosyaların güncel içeriğini yapıştır ya da dosyaları ekle, gönder. Gelen kodu dosyaya yapıştır, `python main.py` ile dene, çalışıyorsa Commit + Push):

```text
Sen deneyimli bir Python ve Tkinter geliştiricisisin. Bu işi baştan sona SEN yapacaksın: ben sadece verdiğin kodu dosyaya yapıştırıp çalıştıracağım. Yarım kod, "buraya kendin ekle", "..." ya da "geri kalanı aynı" YAZMA.

PROJE: Üniversite "Bilgisayar Programlama 2" dersi için 3 kişilik ekip olarak "Mini Otel Rezervasyon Sistemi" yazıyoruz. Otel Antalya'da. Ben Yiğit (Mustafa Yiğit Koçer); görevim: ana pencere, tasarım ve müşteri paneli. Benim dosyalarım: stil.py, arayuz_ana.py, arayuz_musteri.py, gorseller/.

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
MusteriPaneli'ni (arayuz_musteri.py) baştan düzenle. Mevcut metot isimleri (etiketli_kutu, tabloyu_doldur, yenile, ara, onay_ozeti_goster) KALSIN.
1. Üstte BasePanel'deki ust_bar varsa onu kullanarak "Müşteri Paneli" başlığı ve "Ana Sayfa" butonu; yoksa kendin yap.
2. ttk.Notebook ile üç sekme: "Odalar ve Arama", "Rezervasyon Yap", "Rezervasyonum". Her sekme ayrı metotta kurulsun: _odalar_sekmesi(), _rezervasyon_sekmesi(), _sorgu_sekmesi(). Bu adımda son ikisine sadece "Yakında" etiketi koy (sonraki adımlarda dolduracağım).
3. "Odalar ve Arama" sekmesi: arama formu (giriş tarihi, çıkış tarihi GG.AA.YYYY, kişi sayısı Spinbox 1-6, oda tipi Combobox: "Tümü" + ODA_TIPLERI, state="readonly") + "Uygun Oda Ara" ve "Tümünü Göster" butonları. Giriş kutusu varsayılan olarak yarının, çıkış 3 gün sonrasının tarihiyle dolu gelsin.
4. Altında Treeview tablo + dikey Scrollbar: Oda No, Tip, Kapasite, Gecelik Fiyat ("1.500 TL" biçiminde). Satırlar zebra (tag ile bir açık bir koyu). Tablonun altında "12 oda listeleniyor" gibi bir bilgi yazısı.
5. ara(): tarihler boşsa ve sadece tip seçiliyse self.sistem.odalari_getir(tip) ile filtrele (bu benim ek özelliğim: oda tipine göre filtre). Tarihler doluysa self.sistem.uygun_odalari_bul(giris, cikis, kisi, tip). Sonuç boşsa "Bu tarihlerde uygun oda yok" bilgisi. Hata olursa hata_goster(e).
6. yenile(): panel her açıldığında tüm odaları göstersin.
7. onay_ozeti_goster mevcut haliyle kalsın.
arayuz_musteri.py'nin TAMAMINI ver.

CEVABIN ŞEKLİ:
1. Önce ne yaptığını 3-4 cümleyle anlat.
2. Sonra değiştirdiğin dosyanın TAMAMINI tek kod bloğunda ver (import'lar dahil, ben dosyanın içini silip bunu yapıştıracağım). Birden fazla dosya değiştiyse her birini ayrı blokta, başında dosya adıyla ver. (Bu iş rapor ya da açıklama ise kod yerine istenen metnin tamamını ver.)
3. Sonra "Nasıl denerim" başlığıyla adım adım test listesi yaz (ne tıklayınca ne görmeliyim, hatalı giriş denemeleri dahil).
4. En sonda sunumda hocanın bu kısımla ilgili sorabileceği 3 soru ve kısa cevaplarını yaz.

DOSYALARIM (güncel halleri aşağıda):
--- arayuz_musteri.py ---
<arayuz_musteri.py içeriğini buraya yapıştır>
--- arayuz_ana.py ---
<arayuz_ana.py içeriğini buraya yapıştır>
--- stil.py ---
<stil.py içeriğini buraya yapıştır>
```

## 2.4 Rezervasyon formu ve onay özeti (13 Aralık öğlene kadar)

Akış: kullanıcı tablodan bir oda seçer → ad, soyad, telefon girer → "Rezervasyon Yap" → onay özeti (`onay_ozeti_goster`, iskelette hazır) → Evet derse `rezervasyon_olustur`.

```python
def rezervasyon_yap(self):
    secili = self.tablo.selection()
    if not secili:
        messagebox.showwarning("Uyarı", "Önce tablodan bir oda seçin.")
        return
    oda_no = self.tablo.item(secili[0])["values"][0]
    try:
        if not self.onay_ozeti_goster(oda_no):
            return
        rez = self.sistem.rezervasyon_olustur(self.ad.get(), self.soyad.get(), self.telefon.get(),
                                              oda_no, self.giris.get(), self.cikis.get(), self.kisi.get())
    except Exception as e:
        hata_goster(e)
        return
    messagebox.showinfo("Rezervasyon tamam", f"Rezervasyon numaranız: {rez.rez_no}\nBu numarayı saklayın.")
    self.ara()      # tablo güncellensin, az önce alınan oda listeden düşsün
```

- [ ] Ad, soyad, telefon kutuları.
- [ ] Onay özetinde oda, giriş, çıkış, gece, gecelik fiyat, (varsa) indirim ve toplam görünüyor. Ödev bunu açıkça istiyor.
- [ ] Başarılı rezervasyondan sonra rezervasyon numarası gösteriliyor ve form temizleniyor.


**🤖 Yapay zekaya yapıştır** (promptu kopyala, en alttaki dosya adlarının altına o dosyaların güncel içeriğini yapıştır ya da dosyaları ekle, gönder. Gelen kodu dosyaya yapıştır, `python main.py` ile dene, çalışıyorsa Commit + Push):

```text
Sen deneyimli bir Python ve Tkinter geliştiricisisin. Bu işi baştan sona SEN yapacaksın: ben sadece verdiğin kodu dosyaya yapıştırıp çalıştıracağım. Yarım kod, "buraya kendin ekle", "..." ya da "geri kalanı aynı" YAZMA.

PROJE: Üniversite "Bilgisayar Programlama 2" dersi için 3 kişilik ekip olarak "Mini Otel Rezervasyon Sistemi" yazıyoruz. Otel Antalya'da. Ben Yiğit (Mustafa Yiğit Koçer); görevim: ana pencere, tasarım ve müşteri paneli. Benim dosyalarım: stil.py, arayuz_ana.py, arayuz_musteri.py, gorseller/.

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
MusteriPaneli'nin "Rezervasyon Yap" sekmesini (_rezervasyon_sekmesi) yaz:
1. Sol tarafta "Seçilen oda" kartı: kullanıcı "Odalar ve Arama" sekmesindeki tablodan bir oda seçince (<<TreeviewSelect>>) bu kartta oda no, tip, kapasite, gecelik fiyat görünsün. Ayrıca Odalar sekmesine "Bu Odayı Seç ve Rezervasyona Geç" butonu ekle, basınca bu sekmeye geçsin.
2. Sağ tarafta form: Ad, Soyad, Telefon (Entry), giriş ve çıkış tarihi ile kişi sayısı (arama formundakiler buraya otomatik kopyalansın ama değiştirilebilsin). Form altında canlı ücret önizleme: tarihler geçerliyse self.sistem.ucret_hesapla ile "5 gece x 2.500 TL = 12.500 TL" (7+ gece ise indirimli hali) yazsın; geçersizse boş kalsın.
3. "Rezervasyon Yap" butonu: oda seçilmemişse uyarı. Sonra onay_ozeti_goster(oda_no) ile özet göster (onay_ozeti_goster'ı bu sekmedeki tarih kutularını kullanacak şekilde güncelle; özet: oda, giriş, çıkış, gece, gecelik fiyat, varsa %10 indirim, toplam). Evet derse self.sistem.rezervasyon_olustur(ad, soyad, telefon, oda_no, giris, cikis, kisi).
4. Başarılıysa ayrı bir şık bilgi penceresi (Toplevel ya da messagebox): "Rezervasyonunuz alındı! Rezervasyon numaranız: ANT-1003. Lütfen not alın." Sonra form temizlensin, oda tablosu yenilensin.
5. Tüm hatalar (boş alan, kapasite, çakışma, hatalı tarih) yakalanıp hata_goster(e) ile gösterilsin, program kapanmasın.
arayuz_musteri.py'nin TAMAMINI ver.

CEVABIN ŞEKLİ:
1. Önce ne yaptığını 3-4 cümleyle anlat.
2. Sonra değiştirdiğin dosyanın TAMAMINI tek kod bloğunda ver (import'lar dahil, ben dosyanın içini silip bunu yapıştıracağım). Birden fazla dosya değiştiyse her birini ayrı blokta, başında dosya adıyla ver. (Bu iş rapor ya da açıklama ise kod yerine istenen metnin tamamını ver.)
3. Sonra "Nasıl denerim" başlığıyla adım adım test listesi yaz (ne tıklayınca ne görmeliyim, hatalı giriş denemeleri dahil).
4. En sonda sunumda hocanın bu kısımla ilgili sorabileceği 3 soru ve kısa cevaplarını yaz.

DOSYALARIM (güncel halleri aşağıda):
--- arayuz_musteri.py ---
<arayuz_musteri.py içeriğini buraya yapıştır>
--- arayuz_ana.py ---
<arayuz_ana.py içeriğini buraya yapıştır>
--- stil.py ---
<stil.py içeriğini buraya yapıştır>
```

## 2.5 Sorgulama ve iptal (13 Aralık öğleden sonra)

- [ ] Rezervasyon numarası kutusu + "Sorgula" butonu → `self.sistem.rezervasyon_bul(no)`.
- [ ] Bulunursa göster: rezervasyon no, müşteri (`rez.musteri.tam_ad`, telefon), oda bilgisi (`self.sistem.oda_bul(rez.oda_no)`), giriş, çıkış (`tarih_yaz(rez.giris)`), gece (`rez.gece`), toplam, durum.
- [ ] "İptal Et" butonu: önce `messagebox.askyesno("Emin misiniz?", ...)`, sonra `self.sistem.rezervasyon_iptal(no)`, durum yazısı "iptal" olarak güncellenir.
- [ ] Olmayan numarada `KayitBulunamadiHatasi` uyarısı çıkıyor.


**🤖 Yapay zekaya yapıştır** (promptu kopyala, en alttaki dosya adlarının altına o dosyaların güncel içeriğini yapıştır ya da dosyaları ekle, gönder. Gelen kodu dosyaya yapıştır, `python main.py` ile dene, çalışıyorsa Commit + Push):

```text
Sen deneyimli bir Python ve Tkinter geliştiricisisin. Bu işi baştan sona SEN yapacaksın: ben sadece verdiğin kodu dosyaya yapıştırıp çalıştıracağım. Yarım kod, "buraya kendin ekle", "..." ya da "geri kalanı aynı" YAZMA.

PROJE: Üniversite "Bilgisayar Programlama 2" dersi için 3 kişilik ekip olarak "Mini Otel Rezervasyon Sistemi" yazıyoruz. Otel Antalya'da. Ben Yiğit (Mustafa Yiğit Koçer); görevim: ana pencere, tasarım ve müşteri paneli. Benim dosyalarım: stil.py, arayuz_ana.py, arayuz_musteri.py, gorseller/.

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
MusteriPaneli'nin "Rezervasyonum" sekmesini (_sorgu_sekmesi) yaz:
1. Ortada rezervasyon numarası kutusu (placeholder gibi gri "ANT-1001" ipucu) + "Sorgula" butonu; Enter tuşu da sorgulasın. self.sistem.rezervasyon_bul(no) kullan (büyük/küçük harf ve boşluğu OtelSistemi hallediyor).
2. Bulunursa düzenli bir bilgi kartı: Rezervasyon No, Müşteri (rez.musteri.tam_ad), Telefon, Oda (self.sistem.oda_bul(rez.oda_no) ile no ve tip), Giriş ve Çıkış (tarih_yaz ile GG.AA.YYYY), Gece (rez.gece), Kişi, Toplam Ücret ("12.500 TL"), Durum. Durum aktifse yeşil "AKTİF", iptalse kırmızı "İPTAL EDİLDİ".
3. "Rezervasyonu İptal Et" butonu: sadece aktif rezervasyonda etkin. Önce messagebox.askyesno("Emin misiniz?", "ANT-1001 numaralı rezervasyon iptal edilecek. Bu işlem geri alınamaz."), Evet ise self.sistem.rezervasyon_iptal(no), kart yenilensin, buton pasifleşsin, bilgi mesajı çıksın.
4. Olmayan numarada KayitBulunamadiHatasi hata_goster ile gösterilsin ve kart temizlensin.
5. Panel her açıldığında (yenile) bu sekmedeki kutu ve kart temizlensin.
arayuz_musteri.py'nin TAMAMINI ver.

CEVABIN ŞEKLİ:
1. Önce ne yaptığını 3-4 cümleyle anlat.
2. Sonra değiştirdiğin dosyanın TAMAMINI tek kod bloğunda ver (import'lar dahil, ben dosyanın içini silip bunu yapıştıracağım). Birden fazla dosya değiştiyse her birini ayrı blokta, başında dosya adıyla ver. (Bu iş rapor ya da açıklama ise kod yerine istenen metnin tamamını ver.)
3. Sonra "Nasıl denerim" başlığıyla adım adım test listesi yaz (ne tıklayınca ne görmeliyim, hatalı giriş denemeleri dahil).
4. En sonda sunumda hocanın bu kısımla ilgili sorabileceği 3 soru ve kısa cevaplarını yaz.

DOSYALARIM (güncel halleri aşağıda):
--- arayuz_musteri.py ---
<arayuz_musteri.py içeriğini buraya yapıştır>
--- arayuz_ana.py ---
<arayuz_ana.py içeriğini buraya yapıştır>
--- stil.py ---
<stil.py içeriğini buraya yapıştır>
```

## 2.6 Sık hatalar

- Buton tıklanınca hemen çalışıyor ya da hiç çalışmıyor → `command=self.ara()` değil `command=self.ara` yazılır (parantezsiz).
- `pack` ile `grid` aynı Frame içinde karışırsa pencere donar → bir Frame'in içinde sadece birini kullan.
- Treeview'den seçili satır: `self.tablo.item(self.tablo.selection()[0])["values"]`. Sayılar `int` olarak gelir.
- Görsel görünmüyor → `self.gorsel` ile sakla (2.2).


**🤖 Yapay zekaya yapıştır** (promptu kopyala, en alttaki dosya adlarının altına o dosyaların güncel içeriğini yapıştır ya da dosyaları ekle, gönder. Gelen kodu dosyaya yapıştır, `python main.py` ile dene, çalışıyorsa Commit + Push):

```text
Sen deneyimli bir Python ve Tkinter geliştiricisisin. Bu işi baştan sona SEN yapacaksın: ben sadece verdiğin kodu dosyaya yapıştırıp çalıştıracağım. Yarım kod, "buraya kendin ekle", "..." ya da "geri kalanı aynı" YAZMA.

PROJE: Üniversite "Bilgisayar Programlama 2" dersi için 3 kişilik ekip olarak "Mini Otel Rezervasyon Sistemi" yazıyoruz. Otel Antalya'da. Ben Yiğit (Mustafa Yiğit Koçer); görevim: ana pencere, tasarım ve müşteri paneli. Benim dosyalarım: stil.py, arayuz_ana.py, arayuz_musteri.py, gorseller/.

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
Müşteri tarafının son kontrolünü ve cilasını yap:
1. Dosyalarımda şu hataları ara ve düzelt: command=self.metot() (parantezli), aynı Frame içinde pack+grid karışımı, self ile saklanmayan görseller, temizlenmeden doldurulan Treeview, yakalanmayan hatalar, sabit yazılmış sayılar, kullanılmayan import'lar.
2. Tüm akışı zihinde test et: ana ekran → müşteri paneli → arama (geçerli, geçersiz tarih, harf girilmiş kişi, ters tarih) → oda seç → rezervasyon (boş ad, kapasite aşımı, çakışma) → sorgula → iptal → tekrar iptal. Her birinde program kapanmadan anlaşılır mesaj çıkıyor mu?
3. Görsel cila: boşluklar (padx/pady) tutarlı, pencere küçültülünce düzen bozulmuyor, tüm yazılar Türkçe ve düzgün.
Düzelttiğin her dosyanın TAMAMINI ver ve neyi neden değiştirdiğini madde madde yaz.

CEVABIN ŞEKLİ:
1. Önce ne yaptığını 3-4 cümleyle anlat.
2. Sonra değiştirdiğin dosyanın TAMAMINI tek kod bloğunda ver (import'lar dahil, ben dosyanın içini silip bunu yapıştıracağım). Birden fazla dosya değiştiyse her birini ayrı blokta, başında dosya adıyla ver. (Bu iş rapor ya da açıklama ise kod yerine istenen metnin tamamını ver.)
3. Sonra "Nasıl denerim" başlığıyla adım adım test listesi yaz (ne tıklayınca ne görmeliyim, hatalı giriş denemeleri dahil).
4. En sonda sunumda hocanın bu kısımla ilgili sorabileceği 3 soru ve kısa cevaplarını yaz.

DOSYALARIM (güncel halleri aşağıda):
--- arayuz_ana.py ---
<arayuz_ana.py içeriğini buraya yapıştır>
--- arayuz_musteri.py ---
<arayuz_musteri.py içeriğini buraya yapıştır>
--- stil.py ---
<stil.py içeriğini buraya yapıştır>
```

## 2.7 Rapor ve sunum (13 Aralık akşam)

- [ ] Müşteri gereksinim analizi: müşterinin yapabildiği işlemler ve hangi gereksinimi karşıladıkları.
- [ ] Akış şemaları: genel program akışı, uygun oda arama, rezervasyon oluşturma, rezervasyon iptali. draw.io (app.diagrams.net) ücretsiz; başlangıç/bitiş oval, karar baklava, işlem dikdörtgen, hata durumları ayrı ok.
- [ ] Ana ekran ve müşteri ekranlarının ekran görüntüleri, her birinin altına 2-3 cümle açıklama.
- [ ] Müşteri tarafı hata mesajlarının ekran görüntüleri.
- [ ] Sunumda kendi slaytların: ana ekran, müşteri paneli, oda tipi filtresi.


**🤖 Yapay zekaya yapıştır** (promptu kopyala, en alttaki dosya adlarının altına o dosyaların güncel içeriğini yapıştır ya da dosyaları ekle, gönder. Gelen kodu dosyaya yapıştır, `python main.py` ile dene, çalışıyorsa Commit + Push):

```text
Sen deneyimli bir Python ve Tkinter geliştiricisisin. Bu işi baştan sona SEN yapacaksın: ben sadece verdiğin kodu dosyaya yapıştırıp çalıştıracağım. Yarım kod, "buraya kendin ekle", "..." ya da "geri kalanı aynı" YAZMA.

PROJE: Üniversite "Bilgisayar Programlama 2" dersi için 3 kişilik ekip olarak "Mini Otel Rezervasyon Sistemi" yazıyoruz. Otel Antalya'da. Ben Yiğit (Mustafa Yiğit Koçer); görevim: ana pencere, tasarım ve müşteri paneli. Benim dosyalarım: stil.py, arayuz_ana.py, arayuz_musteri.py, gorseller/.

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
Proje raporunun müşteri tarafı bölümlerini ve sunum slaytlarımı YAZ (Word'e yapıştırılacak düzende, akademik ama anlaşılır Türkçe):
1. Müşteri gereksinim analizi: müşterinin yapabildiği her işlem için tablo: İşlem | Karşıladığı ödev gereksinimi | Ekran/Sekme | Kullanılan sınıf ve metot.
2. Arayüz tasarımı: renk paleti ve neden Antalya teması, ekran düzeni, kullanılabilirlik kararları (onay özeti, iptal onayı, hata mesajları).
3. Dört akış şemasını draw.io'da (app.diagrams.net) çizebileceğim şekilde adım adım tarif et: genel program akışı, uygun oda arama, rezervasyon oluşturma, rezervasyon iptali. Her şema için sırayla kutuları yaz ve tipini belirt (Başlangıç/Bitiş = oval, İşlem = dikdörtgen, Karar = baklava, Giriş/Çıkış = paralelkenar), karar kutularının Evet/Hayır oklarının nereye gittiğini ve hata durumlarını yaz. İstersen draw.io'ya içe aktarılabilecek Mermaid flowchart kodunu da ver.
4. Ekran görüntüsü açıklamaları: ana ekran, oda listesi, arama sonucu, oda tipi filtresi, rezervasyon formu, onay özeti, başarı mesajı, sorgulama kartı, iptal onayı, hata mesajları. Her biri için "[Şekil X: ...]" başlığı ve 2-3 cümle açıklama.
5. Sunum: 5 slaytlık içerik (başlık + 3-4 madde) ve her slayt için 30-40 saniyelik konuşma metni: ana ekran ve tasarım, müşteri paneli, oda tipi filtresi (ek özelliğim), rezervasyon akışı, sorgulama ve iptal. Canlı demo sırasını da yaz.

CEVABIN ŞEKLİ:
1. Önce ne yaptığını 3-4 cümleyle anlat.
2. Sonra değiştirdiğin dosyanın TAMAMINI tek kod bloğunda ver (import'lar dahil, ben dosyanın içini silip bunu yapıştıracağım). Birden fazla dosya değiştiyse her birini ayrı blokta, başında dosya adıyla ver. (Bu iş rapor ya da açıklama ise kod yerine istenen metnin tamamını ver.)
3. Sonra "Nasıl denerim" başlığıyla adım adım test listesi yaz (ne tıklayınca ne görmeliyim, hatalı giriş denemeleri dahil).
4. En sonda sunumda hocanın bu kısımla ilgili sorabileceği 3 soru ve kısa cevaplarını yaz.

DOSYALARIM (güncel halleri aşağıda):
--- arayuz_ana.py ---
<arayuz_ana.py içeriğini buraya yapıştır>
--- arayuz_musteri.py ---
<arayuz_musteri.py içeriğini buraya yapıştır>
--- stil.py ---
<stil.py içeriğini buraya yapıştır>
```
