# Tüm ekranlar renkleri, yazı tiplerini, modern özel bileşenleri ve otel adını bu dosyadan alır.
# Böylece bir rengi veya bileşen stilini değiştirdiğimizde bütün uygulama aynı anda güncellenir.
import tkinter as tk       # Modern özel giriş kutusu, sayaç ve açılır liste bileşenleri için
from tkinter import ttk    # Tablo (Treeview) ve kaydırma çubuğu (Scrollbar) stil ayarları için

# Otelin adını tek bir sabit değişkende tutuyoruz; ana ekran ve pencere başlığı buradan okur.
OTEL_ADI = "Otel Adı Burada"

# Referans görseldeki modern geometrik stile uygun, temiz ve okunaklı yazı tipi ailesi
YAZI_TIPI = "Century Gothic"

# Beyaz zemin üstünde pastel mavi ve siyah kontrastından oluşan modern, ferah otel renk paleti.
# Ekip uyumluluğu için mevcut anahtar isimleri (deniz, kum, portakal vb.) aynen korunmuştur.
RENKLER = {
    "deniz": "#2F5D8C",          # Belirgin pastel koyu mavi: üst barlar, aktif sekme çizgisi ve tablo başlıkları
    "deniz_koyu": "#1F446B",     # Fare koyu mavi buton/başlık üstüne gelince belirgin koyulaşan ton
    "deniz_acik": "#EBF4FC",     # Açık pastel gökyüzü mavisi: ücret önizleme ve vurgu kutuları
    "kum": "#FFFFFF",            # Saf beyaz ana arka plan (temiz, modern ve göz yormayan zemin)
    "kum_koyu": "#DCEAF5",       # Pastel buz mavisi: ana ekran üst/alt şeritleri ve kaydırma tutamacı
    "kart": "#F7FAFD",           # Beyaz zemin üstünde zarifçe ayrışan çok açık pastel mavi-beyaz kart zemini
    "portakal": "#5B9BD5",       # Belirgin pastel Akdeniz mavisi: ana aksiyon butonları ve seçili tablo satırı
    "portakal_koyu": "#3D7DB8",  # Fare ana butonların üstüne gelince birkaç ton koyulaşan belirgin mavi hover
    "lacivert": "#1A222D",       # Şık koyu siyah-antrasit: yönetici giriş butonu ve yönetici üst çubuğu
    "yazi": "#111827",           # Net, modern siyah ana yazı ve başlık rengi
    "soluk_yazi": "#5A6B7D",     # Yardımcı açıklamalar, ipuçları ve alt bilgiler için soğuk arduvaz grisi
    "beyaz": "#FFFFFF",          # Saf beyaz metin ve kutu içi arka planı
    "gri_acik": "#EEF5FB",       # Tablodaki zebra satırları ve pasif alanlar için çok açık pastel mavi
    "gri_kenar": "#C7DAEA",      # Kartların ve metin kutularının ince, zarif pastel mavi kenar çizgisi
    "kirmizi": "#D45D63",        # Pastel mercan kırmızısı: iptal butonu ve iptal durumu
    "kirmizi_koyu": "#B24349",   # Fare iptal butonunun üstüne gelince birkaç ton koyulaşan hover rengi
    "kirmizi_acik": "#FCECEE",   # İptal edildi rozetinin açık pastel pembe arka planı
    "yesil": "#2F936F",          # Pastel deniz yeşili: aktif durum ve başarı başlıkları
    "yesil_acik": "#E7F6F0",     # Aktif rozetinin açık pastel yeşil arka planı
    "pasif_buton": "#D5DFE9",    # Tıklanamayan (devre dışı) butonlar için soluk buz grisi
}

# Uygulamanın her yerinde uyumlu ve modern görünüm sağlayan Century Gothic yazı tipi tanımları.
FONTLAR = {
    "baslik": (YAZI_TIPI, 19, "bold"),      # Ekran üst çubuğu ve büyük pencere başlıkları
    "alt_baslik": (YAZI_TIPI, 12, "bold"),  # Kart başlıkları ve büyük önemli butonlar
    "kalin": (YAZI_TIPI, 10, "bold"),       # Normal butonlar, tablo başlıkları ve vurgulanan değerler
    "normal": (YAZI_TIPI, 10),              # Form etiketleri, metin kutuları ve tablo satırları
    "kucuk": (YAZI_TIPI, 9),                # Alt bilgi ve kısa yardımcı notlar
    "buyuk_sayi": (YAZI_TIPI, 24, "bold"),  # Ana ekran otel adı ve rezervasyon numarası vurgusu
}


class ModernGiris(tk.Frame):
    """Eski Windows 7 metin kutusu yerine iç boşluklu ve odaklanınca çerçevesi belirginleşen modern giriş kutusu."""

    def __init__(self, ebeveyn, width=18, show="", ipucu=""):
        super().__init__(
            ebeveyn,
            bg=RENKLER["beyaz"],
            highlightbackground=RENKLER["gri_kenar"],  # Normal durumdaki ince pastel taş kenarlık
            highlightcolor=RENKLER["deniz"],           # Kutuya tıklanınca koyulaşan aktif odak çizgisi
            highlightthickness=1,
            padx=10,
            pady=6,
        )
        self._ipucu = ipucu
        self._ipucu_aktif = False

        # İçteki tk.Entry tamamen çerçevesiz (flat) bırakılır; modern çerçeveyi dıştaki Frame çizer.
        self.kutu = tk.Entry(
            self,
            width=width,
            font=FONTLAR["normal"],
            bg=RENKLER["beyaz"],
            fg=RENKLER["yazi"],
            insertbackground=RENKLER["deniz"],  # Yanıp sönen imleç rengi
            relief="flat",
            bd=0,
            show=show,
        )
        self.kutu.pack(fill="both", expand=True)

        # Odaklanınca çerçeveyi belirginleştir, çıkınca sakin haline döndür.
        self.kutu.bind("<FocusIn>", self._odak_geldi)
        self.kutu.bind("<FocusOut>", self._odak_gitti)
        self.bind("<Button-1>", lambda _e: self.kutu.focus_set())

        if ipucu:
            self.ipucu_goster()

    def _odak_geldi(self, _olay=None):
        """Kutuya tıklandığında kenar çizgisini belirginleştirir ve varsa ipucu yazısını temizler."""
        self.configure(highlightbackground=RENKLER["deniz"], highlightthickness=2)
        if self._ipucu_aktif:
            self.kutu.delete(0, "end")
            self.kutu.configure(fg=RENKLER["yazi"])
            self._ipucu_aktif = False

    def _odak_gitti(self, _olay=None):
        """Kutudan çıkıldığında kenar çizgisini inceltir; boşsa ve ipucu tanımlıysa ipucunu geri yazar."""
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

    def __init__(self, ebeveyn, min_deger=1, max_deger=6, baslangic=2):
        super().__init__(
            ebeveyn,
            bg=RENKLER["beyaz"],
            highlightbackground=RENKLER["gri_kenar"],
            highlightthickness=1,
        )
        self.min_deger = min_deger
        self.max_deger = max_deger

        # Sol azaltma (-) butonu
        self.azalt_btn = tk.Button(
            self,
            text="−",
            command=self._azalt,
            font=FONTLAR["alt_baslik"],
            bg=RENKLER["gri_acik"],
            fg=RENKLER["yazi"],
            activebackground=RENKLER["kum_koyu"],
            activeforeground=RENKLER["yazi"],
            relief="flat",
            bd=0,
            width=2,
            pady=2,
            cursor="hand2",
        )
        self.azalt_btn.pack(side="left", fill="y")

        # Ortadaki sayı giriş alanı: hem +/- ile değişir hem istenirse elle değer yazılabilir.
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
        self.kutu.pack(side="left", padx=4, pady=4)

        # Sağ artırma (+) butonu
        self.artir_btn = tk.Button(
            self,
            text="+",
            command=self._artir,
            font=FONTLAR["alt_baslik"],
            bg=RENKLER["gri_acik"],
            fg=RENKLER["yazi"],
            activebackground=RENKLER["kum_koyu"],
            activeforeground=RENKLER["yazi"],
            relief="flat",
            bd=0,
            width=2,
            pady=2,
            cursor="hand2",
        )
        self.artir_btn.pack(side="left", fill="y")

        # +/- butonları üstüne gelince hafifçe koyulaşsın.
        for btn in (self.azalt_btn, self.artir_btn):
            btn.bind("<Enter>", lambda _e, b=btn: b.configure(bg=RENKLER["kum_koyu"]))
            btn.bind("<Leave>", lambda _e, b=btn: b.configure(bg=RENKLER["gri_acik"]))

    def _azalt(self):
        """Mevcut sayıyı minimum sınırın altına düşürmeden 1 azaltır."""
        try:
            mevcut = int(self.kutu.get().strip())
        except ValueError:
            mevcut = self.min_deger
        yeni = max(self.min_deger, mevcut - 1)
        self.delete(0, "end")
        self.insert(0, str(yeni))

    def _artir(self):
        """Mevcut sayıyı maksimum sınırın üstüne çıkmadan 1 artırır."""
        try:
            mevcut = int(self.kutu.get().strip())
        except ValueError:
            mevcut = self.min_deger
        yeni = min(self.max_deger, mevcut + 1)
        self.delete(0, "end")
        self.insert(0, str(yeni))

    def get(self):
        """Kutudaki metni döndürür (Spinbox.get ile birebir uyumlu)."""
        return self.kutu.get()

    def delete(self, baslangic, bitis=None):
        """Kutudaki metni siler."""
        self.kutu.delete(baslangic, bitis)

    def insert(self, indeks, metin):
        """Kutuya yeni değer yazar."""
        self.kutu.insert(indeks, metin)


class ModernSecici(tk.Frame):
    """Eski Windows 7 Combobox yerine özel pastel açılır menülü modern oda tipi seçici."""

    def __init__(self, ebeveyn, degerler, genislik=16):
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

        # Solda seçili metni gösteren temiz etiket
        self.metin_etiketi = tk.Label(
            self,
            text=self.degerler[0] if self.degerler else "",
            width=genislik,
            anchor="w",
            font=FONTLAR["normal"],
            bg=RENKLER["beyaz"],
            fg=RENKLER["yazi"],
            padx=10,
            pady=6,
            cursor="hand2",
        )
        self.metin_etiketi.pack(side="left", fill="both", expand=True)

        # Sağda modern aşağı ok simgesi (▾)
        self.ok_etiketi = tk.Label(
            self,
            text="▾",
            font=FONTLAR["kalin"],
            bg=RENKLER["gri_acik"],
            fg=RENKLER["deniz"],
            padx=9,
            pady=6,
            cursor="hand2",
        )
        self.ok_etiketi.pack(side="right", fill="y")

        # Seçicinin herhangi bir yerine tıklanınca özel açılır menü açılır/kapanır.
        for parca in (self, self.metin_etiketi, self.ok_etiketi):
            parca.bind("<Button-1>", self._menu_ac_kapa)
            parca.bind("<Enter>", self._uzerine_geldi)
            parca.bind("<Leave>", self._uzerinden_ayrildi)

    def _uzerine_geldi(self, _olay=None):
        self.configure(highlightbackground=RENKLER["deniz"])
        self.ok_etiketi.configure(bg=RENKLER["kum_koyu"])

    def _uzerinden_ayrildi(self, _olay=None):
        if self._acilir_pencere is None:
            self.configure(highlightbackground=RENKLER["gri_kenar"])
        self.ok_etiketi.configure(bg=RENKLER["gri_acik"])

    def _menuyu_kapat(self, _olay=None):
        """Açık duran açılır listeyi güvenle kapatır."""
        if self._acilir_pencere is not None:
            try:
                self._acilir_pencere.destroy()
            except tk.TclError:
                pass
            self._acilir_pencere = None
            self.configure(highlightbackground=RENKLER["gri_kenar"])

    def _menu_ac_kapa(self, _olay=None):
        """Modern çerçevesiz açılır listeyi hemen kutunun altında açar (zaten açıksa kapatır)."""
        if self._acilir_pencere is not None:
            self._menuyu_kapat()
            return

        self.update_idletasks()
        x = self.winfo_rootx()
        y = self.winfo_rooty() + self.winfo_height() + 2
        genislik = max(self.winfo_width(), 160)

        pencere = tk.Toplevel(self)
        pencere.overrideredirect(True)  # Windows başlık çubuğu olmadan modern web menüsü gibi açılır
        pencere.configure(
            bg=RENKLER["beyaz"],
            highlightbackground=RENKLER["deniz"],
            highlightthickness=1,
        )
        pencere.geometry(f"{genislik}x{len(self.degerler) * 34 + 6}+{x}+{y}")
        pencere.lift()
        self._acilir_pencere = pencere
        self.configure(highlightbackground=RENKLER["deniz"])

        # Her seçenek için rahat boşluklu ve hover efektli satır oluşturuyoruz.
        for indeks, metin in enumerate(self.degerler):
            secili_mi = indeks == self._secili_indeks
            arka = RENKLER["deniz_acik"] if secili_mi else RENKLER["beyaz"]
            yazi_rengi = RENKLER["deniz_koyu"] if secili_mi else RENKLER["yazi"]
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
            satir.bind(
                "<Leave>",
                lambda _e, s=satir, a=arka, yz=yazi_rengi: s.configure(bg=a, fg=yz),
            )
            satir.bind("<Button-1>", lambda _e, i=indeks: self._sec(i))

        # Kullanıcı menü dışına tıkladığında veya odağı kaybettiğinde menü otomatik kapansın.
        pencere.bind("<FocusOut>", self._menuyu_kapat)
        pencere.bind("<Escape>", self._menuyu_kapat)
        pencere.focus_force()

    def _sec(self, indeks):
        """Seçilen öğeyi kutuya yazar ve açılır menüyü kapatır."""
        self.current(indeks)
        self._menuyu_kapat()

    def current(self, indeks=None):
        """Combobox.current ile uyumlu: indeks verilirse o öğeyi seçer, verilmezse aktif indeksi döner."""
        if indeks is None:
            return self._secili_indeks
        if 0 <= indeks < len(self.degerler):
            self._secili_indeks = indeks
            self.metin_etiketi.configure(text=self.degerler[indeks])
        return self._secili_indeks

    def get(self):
        """Seçili olan metni döndürür (Combobox.get ile birebir uyumlu)."""
        return self.degerler[self._secili_indeks] if self.degerler else ""


def stil_uygula(pencere):
    """Uygulama açılırken ttk bileşenlerine (tablo, kaydırma çubuğu) modern beyaz & pastel-krem temasını uygular."""
    stil = ttk.Style(pencere)  # Tkinter'ın ttk stil yöneticisini bu pencere için başlatıyoruz
    stil.theme_use("clam")     # Windows varsayılan teması renk değişimini engellediği için 'clam' seçiyoruz

    # --- Oda Tablosu (Treeview) satır görünümü ---
    stil.configure(
        "Treeview",
        background=RENKLER["beyaz"],       # Tablo satırlarının temiz beyaz arka planı
        fieldbackground=RENKLER["beyaz"],  # Boş kalan tablo alanının arka planı
        foreground=RENKLER["yazi"],        # Satırlardaki koyu mürekkep yazı rengi
        font=FONTLAR["normal"],            # Modern Century Gothic yazı tipi
        rowheight=36,                      # Modern, ferah satır yüksekliği
        borderwidth=0,                     # Eski 3D çerçeveyi tamamen kaldırıyoruz
        relief="flat",
    )
    # Tablodan bir oda satırına tıklanınca seçili satır belirgin pastel vizon ve beyaz yazılı olsun.
    stil.map(
        "Treeview",
        background=[("selected", RENKLER["portakal"])],
        foreground=[("selected", RENKLER["beyaz"])],
    )

    # --- Tablo sütun başlıkları (Oda No, Oda Tipi, Kapasite, Gecelik Fiyat) ---
    stil.configure(
        "Treeview.Heading",
        background=RENKLER["deniz"],       # Başlık çubuğu sıcak taş-vizon
        foreground=RENKLER["beyaz"],       # Başlık yazıları net beyaz
        font=FONTLAR["kalin"],             # Kalın başlık yazı tipi
        relief="flat",                     # Düz ve modern görünüm
        borderwidth=0,
        padding=(12, 10),                  # Ferah başlık iç boşluğu
    )
    # Fare tablo başlığının üstüne gelince birkaç ton koyulaşsın.
    stil.map(
        "Treeview.Heading",
        background=[("active", RENKLER["deniz_koyu"])],
    )

    # --- Diğer ekranlarda (ör. AdminPaneli) kullanılan ttk bileşenleri için uyumlu modern stiller ---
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
        background=RENKLER["kum_koyu"],    # Kaydırma tutamacının pastel taş rengi
        troughcolor=RENKLER["gri_acik"],   # Kaydırma kanalının çok açık krem arka planı
        bordercolor=RENKLER["gri_acik"],
        arrowcolor=RENKLER["deniz"],       # Yukarı/aşağı ok renkleri
        relief="flat",
        borderwidth=0,
    )
