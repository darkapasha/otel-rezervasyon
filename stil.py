# Tüm ekranlar renkleri, yazı tiplerini, kıvrımlı üst çubuğu, satır içi hata kartını ve
# modern bileşenleri tek merkezden (bu dosyadan) alır.
from pathlib import Path   # Görsel dosya yollarını işletim sisteminden bağımsız kurmak için
import tkinter as tk       # Modern özel giriş kutusu, sayaç, dalga başlık ve hata kartı için
from tkinter import ttk    # Tablo (Treeview) ve kaydırma çubuğu (Scrollbar) stil ayarları için

from hatalar import (      # Hata türüne göre satır içi hata kartına anlamlı başlık yazmak için
    CakismaHatasi,
    GecersizGirisHatasi,
    KapasiteHatasi,
    KayitBulunamadiHatasi,
    TarihHatasi,
)

# Otelin adını tek bir sabit değişkende tutuyoruz; ana ekran ve pencere başlığı buradan okur.
OTEL_ADI = "Mavi Koy Otel"

# Modern, temiz ve okunaklı yazı tipi ailesi
YAZI_TIPI = "Century Gothic"

# Oda tiplerine karşılık gelen oda fotoğraflarının dosya adları (gorseller/ klasöründe)
ODA_GORSELLERI = {
    "Tek Kişilik": "oda_tek.png",
    "Çift Kişilik": "oda_cift.png",
    "Aile Odası": "oda_aile.png",
    "Suit": "oda_suit.png",
}

# Beyaz zemin üstünde pastel mavi ve siyah kontrastından oluşan modern, ferah web sitesi paleti.
# Ekip uyumluluğu için mevcut anahtar isimleri (deniz, kum, portakal vb.) aynen korunmuştur.
RENKLER = {
    "deniz": "#2F5D8C",          # Derin pastel deniz mavisi: kıvrımlı başlıklar, aktif sekme çizgisi, tablo başlığı
    "deniz_koyu": "#1F446B",     # Fare koyu mavi buton/başlık üstüne gelince koyulaşan ton
    "deniz_acik": "#EBF4FC",     # Açık pastel gökyüzü mavisi: ücret önizleme ve yumuşak vurgu alanları
    "kum": "#FFFFFF",            # Saf beyaz ana arka plan (temiz, modern ve ferah web sitesi zemini)
    "kum_koyu": "#DCEAF5",       # Pastel buz mavisi: yumuşak dalga katmanları ve alt bilgi tonu
    "kart": "#F7FAFD",           # Beyaz zemin üstünde hafifçe ayrışan çok açık pastel mavi-beyaz yüzey
    "portakal": "#5B9BD5",       # Belirgin pastel Akdeniz mavisi: ana aksiyon butonları ve seçili tablo satırı
    "portakal_koyu": "#3D7DB8",  # Fare ana butonların üstüne gelince birkaç ton koyulaşan belirgin hover
    "lacivert": "#1A222D",       # Şık siyah-antrasit: yönetici ekranı dalga paneli ve vurgu butonu
    "yazi": "#111827",           # Net, modern siyah ana yazı ve başlık rengi
    "soluk_yazi": "#5A6B7D",     # Yardımcı açıklamalar, ipuçları ve alt bilgiler için soğuk arduvaz grisi
    "beyaz": "#FFFFFF",          # Saf beyaz metin ve kutu içi arka planı
    "gri_acik": "#EEF5FB",       # Tablodaki zebra satırları ve hafif hover alanları için çok açık pastel mavi
    "gri_kenar": "#D6E4F0",      # Yumuşak, göze batmayan ince pastel mavi ayraç/kenar çizgisi
    "kirmizi": "#C84B55",        # Yumuşak mercan-bordo kırmızısı: iptal butonu ve satır içi hata başlığı
    "kirmizi_koyu": "#A63740",   # Fare iptal butonunun üstüne gelince koyulaşan ton
    "kirmizi_acik": "#FDF0F1",   # Saydam hisli yumuşak kırmızı hata kartı zemini
    "kirmizi_kenar": "#EAB3B8",  # Satır içi hata kartının ince yumuşak kırmızı kenar çizgisi
    "kirmizi_yazi": "#6E262C",   # Hata kartı içindeki okunaklı koyu bordo açıklama metni
    "yesil": "#2F936F",          # Pastel deniz yeşili: aktif durum ve başarı başlıkları
    "yesil_acik": "#E7F6F0",     # Aktif rozetinin açık pastel yeşil arka planı
    "pasif_buton": "#D5DFE9",    # Tıklanamayan (devre dışı) butonlar için soluk buz grisi
}

# Uygulamanın her yerinde uyumlu ve modern görünüm sağlayan Century Gothic yazı tipi tanımları.
FONTLAR = {
    "baslik": (YAZI_TIPI, 19, "bold"),      # Ekran üst çubuğu ve büyük pencere başlıkları
    "sekme": (YAZI_TIPI, 12, "bold"),       # Müşteri panelindeki belirgin, büyük sayfa sekme adları
    "alt_baslik": (YAZI_TIPI, 12, "bold"),  # Bölüm başlıkları ve büyük önemli butonlar
    "kalin": (YAZI_TIPI, 10, "bold"),       # Normal butonlar, tablo başlıkları ve vurgulanan değerler
    "normal": (YAZI_TIPI, 10),              # Form etiketleri, metin kutuları ve tablo satırları
    "kucuk": (YAZI_TIPI, 9),                # Alt bilgi ve kısa yardımcı notlar
    "buyuk_sayi": (YAZI_TIPI, 24, "bold"),  # Ana ekran otel adı ve rezervasyon numarası vurgusu
}


def dalga_gorsel_yolu(dosya_adi):
    """gorseller/ klasöründeki pürüzsüz anti-alias dalga PNG görselinin dinamik yolunu döndürür."""
    return Path(__file__).resolve().parent / "gorseller" / dosya_adi


def oda_gorsel_yolu(oda_tipi):
    """Verilen oda tipine (Tek Kişilik, Suit vb.) ait görselin dinamik Path yolunu döndürür."""
    dosya_adi = ODA_GORSELLERI.get(oda_tipi)
    if not dosya_adi:
        return None
    return Path(__file__).resolve().parent / "gorseller" / dosya_adi


def _hata_basligi_bul(hata):
    """Yakalanan hata sınıfına göre satır içi hata kartında görünecek anlaşılır başlığı belirler."""
    if isinstance(hata, TarihHatasi):
        return "Tarih Hatası"
    if isinstance(hata, KapasiteHatasi):
        return "Kapasite Uyumsuzluğu"
    if isinstance(hata, CakismaHatasi):
        return "Oda Bu Tarihlerde Dolu"
    if isinstance(hata, KayitBulunamadiHatasi):
        return "Kayıt Bulunamadı"
    if isinstance(hata, GecersizGirisHatasi):
        return "Geçersiz Bilgi"
    return "İşlem Uyarısı"


class DalgaUstBar(tk.Canvas):
    """Pikselsiz, yüksek kaliteli anti-alias dalga PNG görseliyle modern web sitesi üst başlığı çizer."""

    def __init__(self, ebeveyn, baslik, alt_yazi="", renk=None, sag_buton_olustur=None, yukseklik=92):
        self.ana_renk = renk or RENKLER["deniz"]
        self.baslik = baslik
        self.alt_yazi = alt_yazi
        self.yukseklik = yukseklik
        self._dalga_gorsel = None

        super().__init__(
            ebeveyn,
            height=yukseklik,
            bg=RENKLER["kum"],
            highlightthickness=0,
            bd=0,
        )

        # Seçilen üst bar rengine uygun anti-alias dalga PNG görselini yüklüyoruz.
        dosya = "dalga_koyu.png" if self.ana_renk == RENKLER["lacivert"] else "dalga_mavi.png"
        yol = dalga_gorsel_yolu(dosya)
        if yol.exists():
            try:
                self._dalga_gorsel = tk.PhotoImage(file=str(yol))
            except tk.TclError:
                self._dalga_gorsel = None

        self.sag_buton = sag_buton_olustur(self) if sag_buton_olustur else None
        self.bind("<Configure>", self._ciz)

    def _ciz(self, olay=None):
        """Pencere genişledikçe pürüzsüz dalga PNG'sini, başlığı ve sağdaki butonu konumlandırır."""
        w = olay.width if olay else max(self.winfo_width(), 960)
        h = self.yukseklik
        self.delete("all")

        if self._dalga_gorsel is not None:
            # Pürüzsüz dalga PNG görselini üst sola sabitliyoruz (2000px genişlik tam ekranı kapsar).
            self.create_image(0, 0, anchor="nw", image=self._dalga_gorsel)
        else:
            # Görsel yoksa yedek olarak düz renkli üst şerit çizilir.
            self.create_rectangle(0, 0, w, h - 14, fill=self.ana_renk, outline="")

        baslik_y = 28 if self.alt_yazi else 38
        self.create_text(
            28,
            baslik_y,
            text=self.baslik,
            anchor="w",
            font=FONTLAR["baslik"],
            fill=RENKLER["beyaz"],
        )
        if self.alt_yazi:
            self.create_text(
                29,
                baslik_y + 24,
                text=self.alt_yazi,
                anchor="w",
                font=FONTLAR["kucuk"],
                fill="#DCEAF5",
            )

        if self.sag_buton is not None:
            self.create_window(w - 26, 38, anchor="e", window=self.sag_buton)


class InlineHataKarti(tk.Frame):
    """Popup alert açmak yerine ilgili bölümün içinde saydam hisli, yumuşak kırmızı hata kartı gösterir."""

    def __init__(self, ebeveyn):
        super().__init__(
            ebeveyn,
            bg=RENKLER["kirmizi_acik"],
            highlightbackground=RENKLER["kirmizi_kenar"],
            highlightthickness=1,
        )
        # Sol kenarda modern web uyarıları gibi 4 piksel yumuşak kırmızı vurgu şeridi
        tk.Frame(self, bg=RENKLER["kirmizi"], width=4).pack(side="left", fill="y")

        # Orta bölüm: üstte kalın hata başlığı, altta açıklayıcı hata mesajı
        metin_alani = tk.Frame(self, bg=RENKLER["kirmizi_acik"], padx=14, pady=9)
        metin_alani.pack(side="left", fill="both", expand=True)

        self.baslik_etiketi = tk.Label(
            metin_alani,
            text="",
            font=FONTLAR["kalin"],
            bg=RENKLER["kirmizi_acik"],
            fg=RENKLER["kirmizi"],
            anchor="w",
            justify="left",
        )
        self.baslik_etiketi.pack(fill="x")

        self.mesaj_etiketi = tk.Label(
            metin_alani,
            text="",
            font=FONTLAR["normal"],
            bg=RENKLER["kirmizi_acik"],
            fg=RENKLER["kirmizi_yazi"],
            anchor="w",
            justify="left",
            wraplength=760,
        )
        self.mesaj_etiketi.pack(fill="x", pady=(2, 0))

        # Sağda kullanıcı isterse kartı kapatabilsin diye minimal çarpı (✕) düğmesi
        kapat = tk.Label(
            self,
            text="✕",
            font=FONTLAR["kalin"],
            bg=RENKLER["kirmizi_acik"],
            fg=RENKLER["kirmizi"],
            padx=12,
            cursor="hand2",
        )
        kapat.pack(side="right", anchor="n", pady=8)
        kapat.bind("<Button-1>", lambda _e: self.gizle())
        # Kart dar bir alana yerleşirse (ör. giriş formu) mesaj kesilmesin, kart genişliğine göre alt satıra geçsin.
        self.bind("<Configure>", lambda olay: self.mesaj_etiketi.configure(wraplength=max(200, olay.width - 70)))

    def goster(self, hata, baslik=None, pack_kwargs=None):
        """Hata mesajını popup açmadan doğrudan bu bölümün içinde görünür hale getirir."""
        if isinstance(hata, Exception):
            baslik_metni = baslik or _hata_basligi_bul(hata)
            mesaj_metni = str(hata)
        else:
            baslik_metni = baslik or "Uyarı"
            mesaj_metni = str(hata)

        self.baslik_etiketi.configure(text=baslik_metni)
        self.mesaj_etiketi.configure(text=mesaj_metni)
        ayarlar = {"fill": "x", "pady": (4, 8)}
        if pack_kwargs:
            ayarlar.update(pack_kwargs)
        # Kart, genişleyen içerikten (tablo vb.) ÖNCE yerleşsin; yoksa pencerenin altına itilip görünmez.
        if "before" not in ayarlar and "after" not in ayarlar:
            for kardes in self.master.pack_slaves():
                if kardes is not self and str(kardes.pack_info().get("expand")) in ("1", "True"):
                    ayarlar["before"] = kardes
                    break
        if not self.winfo_ismapped():
            self.pack(**ayarlar)

    def gizle(self):
        """Hata çözüldüğünde veya sayfa yenilendiğinde hata kartını gizler."""
        if self.winfo_ismapped():
            self.pack_forget()


class ModernGiris(tk.Frame):
    """Kutusuz/ferah web hissi veren, odaklanınca alt ve kenar vurgusu belirginleşen modern giriş kutusu."""

    def __init__(self, ebeveyn, width=18, show="", ipucu=""):
        super().__init__(
            ebeveyn,
            bg=RENKLER["beyaz"],
            highlightbackground=RENKLER["gri_kenar"],  # Normal durumdaki çok hafif pastel mavi çizgi
            highlightcolor=RENKLER["portakal"],        # Odaklanınca canlı pastel mavi vurgu
            highlightthickness=1,
            padx=11,
            pady=7,
        )
        self._ipucu = ipucu
        self._ipucu_aktif = False

        # İçteki tk.Entry tamamen düz (flat) bırakılır; temiz çerçeveyi dıştaki Frame çizer.
        self.kutu = tk.Entry(
            self,
            width=width,
            font=FONTLAR["normal"],
            bg=RENKLER["beyaz"],
            fg=RENKLER["yazi"],
            insertbackground=RENKLER["deniz"],
            relief="flat",
            bd=0,
            show=show,
        )
        self.kutu.pack(fill="both", expand=True)

        self.kutu.bind("<FocusIn>", self._odak_geldi)
        self.kutu.bind("<FocusOut>", self._odak_gitti)
        self.bind("<Button-1>", lambda _e: self.kutu.focus_set())

        if ipucu:
            self.ipucu_goster()

    def _odak_geldi(self, _olay=None):
        """Kutuya tıklandığında kenar çizgisini maviyle vurgular ve varsa ipucu yazısını temizler."""
        self.configure(highlightbackground=RENKLER["portakal"], highlightthickness=2)
        if self._ipucu_aktif:
            self.kutu.delete(0, "end")
            self.kutu.configure(fg=RENKLER["yazi"])
            self._ipucu_aktif = False

    def _odak_gitti(self, _olay=None):
        """Kutudan çıkıldığında kenar çizgisini sakin haline döndürür; boşsa ipucunu geri koyar."""
        self.configure(highlightbackground=RENKLER["gri_kenar"], highlightthickness=1)
        if self._ipucu and not self.kutu.get().strip():
            self.ipucu_goster()

    def ipucu_goster(self):
        """Kutuyu temizleyip gri ipucu metnini (ör. ANT-1001) gösterir."""
        self.kutu.delete(0, "end")
        self.kutu.insert(0, self._ipucu)
        self.kutu.configure(fg=RENKLER["soluk_yazi"])
        self._ipucu_aktif = True

    def get(self):
        """İpucu görünüyorsa boş metin, aksi halde kullanıcının yazdığı metni döndürür."""
        if self._ipucu_aktif:
            return ""
        return self.kutu.get()

    def delete(self, baslangic, bitis=None):
        """Standart Entry.delete ile uyumlu temizleme metodu."""
        self._ipucu_aktif = False
        self.kutu.configure(fg=RENKLER["yazi"])
        self.kutu.delete(baslangic, bitis)

    def insert(self, indeks, metin):
        """Standart Entry.insert ile uyumlu yazma metodu; ipucu aktifse önce ipucunu temizler."""
        if self._ipucu_aktif:
            self.kutu.delete(0, "end")
            self._ipucu_aktif = False
        self.kutu.configure(fg=RENKLER["yazi"])
        self.kutu.insert(indeks, metin)

    def bind(self, olay=None, komut=None, add=None):
        """Klavye olaylarını (ör. <Return>, <KeyRelease>) doğrudan içteki Entry bileşenine bağlar."""
        return self.kutu.bind(olay, komut, add=add)


class ModernSayac(tk.Frame):
    """Eski Windows 7 Spinbox yerine modern otel sitelerindeki gibi [ -  2  + ] kişi sayısı sayacı."""

    def __init__(self, ebeveyn, min_deger=1, max_deger=6, baslangic=2, degisince=None):
        super().__init__(
            ebeveyn,
            bg=RENKLER["beyaz"],
            highlightbackground=RENKLER["gri_kenar"],
            highlightthickness=1,
        )
        self.min_deger = min_deger
        self.max_deger = max_deger
        self._degisince = degisince     # değer + / - ile değişince çağrılır (ör. canlı ücret önizlemesi)

        self.azalt_btn = tk.Button(
            self,
            text="−",
            command=self._azalt,
            font=FONTLAR["alt_baslik"],
            bg=RENKLER["gri_acik"],
            fg=RENKLER["deniz"],
            activebackground=RENKLER["kum_koyu"],
            activeforeground=RENKLER["yazi"],
            relief="flat",
            bd=0,
            width=2,
            pady=3,
            cursor="hand2",
        )
        self.azalt_btn.pack(side="left", fill="y")

        self.kutu = tk.Entry(
            self,
            width=3,
            justify="center",
            font=FONTLAR["kalin"],
            bg=RENKLER["beyaz"],
            fg=RENKLER["yazi"],
            insertbackground=RENKLER["deniz"],
            relief="flat",
            bd=0,
        )
        self.kutu.insert(0, str(baslangic))
        self.kutu.pack(side="left", padx=5, pady=5)

        self.artir_btn = tk.Button(
            self,
            text="+",
            command=self._artir,
            font=FONTLAR["alt_baslik"],
            bg=RENKLER["gri_acik"],
            fg=RENKLER["deniz"],
            activebackground=RENKLER["kum_koyu"],
            activeforeground=RENKLER["yazi"],
            relief="flat",
            bd=0,
            width=2,
            pady=3,
            cursor="hand2",
        )
        self.artir_btn.pack(side="left", fill="y")

        for btn in (self.azalt_btn, self.artir_btn):
            btn.bind("<Enter>", lambda _e, b=btn: b.configure(bg=RENKLER["kum_koyu"]))
            btn.bind("<Leave>", lambda _e, b=btn: b.configure(bg=RENKLER["gri_acik"]))

    def _azalt(self):
        try:
            mevcut = int(self.kutu.get().strip())
        except ValueError:
            mevcut = self.min_deger
        yeni = max(self.min_deger, mevcut - 1)
        self.delete(0, "end")
        self.insert(0, str(yeni))
        if self._degisince:
            self._degisince()

    def _artir(self):
        try:
            mevcut = int(self.kutu.get().strip())
        except ValueError:
            mevcut = self.min_deger
        yeni = min(self.max_deger, mevcut + 1)
        self.delete(0, "end")
        self.insert(0, str(yeni))
        if self._degisince:
            self._degisince()

    def get(self):
        return self.kutu.get()

    def delete(self, baslangic, bitis=None):
        self.kutu.delete(baslangic, bitis)

    def insert(self, indeks, metin):
        self.kutu.insert(indeks, metin)


class ModernSecici(tk.Frame):
    """Eski Windows 7 Combobox yerine özel pastel açılır menülü ve geri bildirimli modern oda tipi seçici."""

    def __init__(self, ebeveyn, degerler, genislik=16, degisince=None):
        super().__init__(
            ebeveyn,
            bg=RENKLER["beyaz"],
            highlightbackground=RENKLER["gri_kenar"],
            highlightthickness=1,
            cursor="hand2",
        )
        self.degerler = tuple(degerler)
        self._secili_indeks = 0
        self._acilir_pencere = None
        self._degisince = degisince  # Seçim değiştiğinde oda önizleme fotoğrafını güncellemek için callback

        self.metin_etiketi = tk.Label(
            self,
            text=self.degerler[0] if self.degerler else "",
            width=genislik,
            anchor="w",
            font=FONTLAR["normal"],
            bg=RENKLER["beyaz"],
            fg=RENKLER["yazi"],
            padx=11,
            pady=7,
            cursor="hand2",
        )
        self.metin_etiketi.pack(side="left", fill="both", expand=True)

        self.ok_etiketi = tk.Label(
            self,
            text="▾",
            font=FONTLAR["kalin"],
            bg=RENKLER["gri_acik"],
            fg=RENKLER["deniz"],
            padx=10,
            pady=7,
            cursor="hand2",
        )
        self.ok_etiketi.pack(side="right", fill="y")

        for parca in (self, self.metin_etiketi, self.ok_etiketi):
            parca.bind("<Button-1>", self._menu_ac_kapa)
            parca.bind("<Enter>", self._uzerine_geldi)
            parca.bind("<Leave>", self._uzerinden_ayrildi)

    def _uzerine_geldi(self, _olay=None):
        self.configure(highlightbackground=RENKLER["portakal"])
        self.ok_etiketi.configure(bg=RENKLER["kum_koyu"])

    def _uzerinden_ayrildi(self, _olay=None):
        if self._acilir_pencere is None:
            self.configure(highlightbackground=RENKLER["gri_kenar"])
        self.ok_etiketi.configure(bg=RENKLER["gri_acik"])

    def _menuyu_kapat(self, _olay=None):
        if self._acilir_pencere is not None:
            try:
                self._acilir_pencere.destroy()
            except tk.TclError:
                pass
            self._acilir_pencere = None
            self.configure(highlightbackground=RENKLER["gri_kenar"])

    def _menu_ac_kapa(self, _olay=None):
        if self._acilir_pencere is not None:
            self._menuyu_kapat()
            return

        self.update_idletasks()
        x = self.winfo_rootx()
        y = self.winfo_rooty() + self.winfo_height() + 2
        genislik = max(self.winfo_width(), 168)

        pencere = tk.Toplevel(self)
        pencere.overrideredirect(True)
        pencere.configure(
            bg=RENKLER["beyaz"],
            highlightbackground=RENKLER["portakal"],
            highlightthickness=1,
        )
        pencere.geometry(f"{genislik}x{len(self.degerler) * 35 + 6}+{x}+{y}")
        pencere.lift()
        self._acilir_pencere = pencere
        self.configure(highlightbackground=RENKLER["portakal"])

        for indeks, metin in enumerate(self.degerler):
            secili_mi = indeks == self._secili_indeks
            arka = RENKLER["deniz_acik"] if secili_mi else RENKLER["beyaz"]
            yazi_rengi = RENKLER["deniz"] if secili_mi else RENKLER["yazi"]
            satir = tk.Label(
                pencere,
                text=f"  {metin}",
                anchor="w",
                font=FONTLAR["kalin"] if secili_mi else FONTLAR["normal"],
                bg=arka,
                fg=yazi_rengi,
                pady=7,
                padx=6,
                cursor="hand2",
            )
            satir.pack(fill="x", padx=2, pady=1)

            satir.bind("<Enter>", lambda _e, s=satir: s.configure(bg=RENKLER["kum_koyu"], fg=RENKLER["yazi"]))
            satir.bind("<Leave>", lambda _e, s=satir, a=arka, yz=yazi_rengi: s.configure(bg=a, fg=yz))
            satir.bind("<Button-1>", lambda _e, i=indeks: self._sec(i))

        pencere.bind("<FocusOut>", self._menuyu_kapat)
        pencere.bind("<Escape>", self._menuyu_kapat)
        pencere.focus_force()

    def _sec(self, indeks):
        self.current(indeks)
        self._menuyu_kapat()
        if self._degisince:
            self._degisince(self.get())

    def current(self, indeks=None):
        if indeks is None:
            return self._secili_indeks
        if 0 <= indeks < len(self.degerler):
            self._secili_indeks = indeks
            self.metin_etiketi.configure(text=self.degerler[indeks])
        return self._secili_indeks

    def get(self):
        return self.degerler[self._secili_indeks] if self.degerler else ""


def stil_uygula(pencere):
    """Uygulama açılırken ttk bileşenlerine (tablo, kaydırma çubuğu) modern beyaz & pastel mavi temasını uygular."""
    stil = ttk.Style(pencere)
    stil.theme_use("clam")

    # --- Oda Tablosu (Treeview) satır görünümü ---
    stil.configure(
        "Treeview",
        background=RENKLER["beyaz"],
        fieldbackground=RENKLER["beyaz"],
        foreground=RENKLER["yazi"],
        font=FONTLAR["normal"],
        rowheight=38,
        borderwidth=0,
        relief="flat",
    )
    stil.map(
        "Treeview",
        background=[("selected", RENKLER["portakal"])],
        foreground=[("selected", RENKLER["beyaz"])],
    )

    # --- Tablo sütun başlıkları ---
    stil.configure(
        "Treeview.Heading",
        background=RENKLER["deniz"],
        foreground=RENKLER["beyaz"],
        font=FONTLAR["kalin"],
        relief="flat",
        borderwidth=0,
        padding=(12, 10),
    )
    stil.map(
        "Treeview.Heading",
        background=[("active", RENKLER["deniz_koyu"])],
    )

    # --- Diğer ekranlardaki ttk bileşenleri ---
    stil.configure("TNotebook", background=RENKLER["kum"], borderwidth=0)
    stil.configure(
        "TNotebook.Tab",
        background=RENKLER["gri_acik"],
        foreground=RENKLER["yazi"],
        font=FONTLAR["kalin"],
        padding=(18, 9),
        borderwidth=0,
    )
    stil.map(
        "TNotebook.Tab",
        background=[("selected", RENKLER["deniz"]), ("active", RENKLER["kum_koyu"])],
        foreground=[("selected", RENKLER["beyaz"]), ("active", RENKLER["yazi"])],
    )
    stil.configure(
        "TCombobox",
        fieldbackground=RENKLER["beyaz"],
        background=RENKLER["gri_acik"],
        foreground=RENKLER["yazi"],
        bordercolor=RENKLER["gri_kenar"],
        arrowcolor=RENKLER["deniz"],
        padding=5,
    )
    stil.configure(
        "TEntry",
        fieldbackground=RENKLER["beyaz"],
        foreground=RENKLER["yazi"],
        bordercolor=RENKLER["gri_kenar"],
        padding=5,
    )
    stil.configure(
        "TScrollbar",
        background=RENKLER["kum_koyu"],
        troughcolor=RENKLER["gri_acik"],
        bordercolor=RENKLER["gri_acik"],
        arrowcolor=RENKLER["deniz"],
        relief="flat",
        borderwidth=0,
    )
