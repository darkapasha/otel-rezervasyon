# Kıvrımlı organik dalgalı modern yönetici giriş ekranı (AdminGiris) ve yönetici paneli (AdminPaneli).
from datetime import date, timedelta
from pathlib import Path
import time
import tkinter as tk
from tkinter import messagebox, ttk

from arayuz_ana import BasePanel, hata_goster
from hatalar import GirisKilitliHatasi, OtelHatasi
from modeller import ODA_TIPLERI, YORUM_TURLERI, Rezervasyon, tarih_coz, tarih_yaz
from sistem import EKSTRA_HIZMETLER
from stil import (FONTLAR, OTEL_ADI, RENKLER, InlineHataKarti, ModernGiris, ModernSayac, ModernSecici,
                  dalga_gorsel_yolu)

# Ek özellik: Matplotlib kurulu değilse program yine çalışır, sadece Grafik bölümü uyarı gösterir.
try:
    import matplotlib
    matplotlib.use("TkAgg")
    from matplotlib.figure import Figure
    from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
    MATPLOTLIB_VAR = True
except ImportError:
    MATPLOTLIB_VAR = False

GORSEL_KLASORU = Path(__file__).resolve().parent / "gorseller"
OTURUM_ZAMAN_ASIMI = 10 * 60      # saniye: bu kadar süre işlem yapılmazsa yönetici oturumu kapanır


class AdminGiris(BasePanel):
    """Solda organik eğrili otel görseli paneli, sağda ferah OTURUM AÇIN formu olan modern giriş ekranı."""

    def __init__(self, uygulama, sistem):
        super().__init__(uygulama, sistem)
        self._sifre_gorunur = False
        self._kapak_gorsel = None
        self._yan_dalga_gorsel = None

        # Üstte pikselsiz anti-alias dalga PNG'li siyah-antrasit başlık çubuğu
        self.ust_bar("YÖNETİCİ GİRİŞİ", RENKLER["lacivert"], alt_yazi="Yetkili personel yönetim portalı")

        # İki sütunlu modern web giriş düzeni (tam ekranda boş kalmaz)
        govde = tk.Frame(self, bg=RENKLER["kum"])
        govde.pack(fill="both", expand=True)

        # --- SOL YARI: Sol kenara tam yaslanan, üstten ve alttan kesintisiz S-kıvrımlı panel ---
        self.sol_tuval = tk.Canvas(govde, bg=RENKLER["kum"], highlightthickness=0, bd=0, width=540)
        self.sol_tuval.pack(side="left", fill="y")
        self._kapak_gorselini_yukle()
        self.sol_tuval.bind("<Configure>", self._sol_paneli_ciz)

        # --- SAĞ YARI: Kutusuz, ferah beyaz zemin üstünde OTURUM AÇIN formu ---
        sag_alan = tk.Frame(govde, bg=RENKLER["kum"], width=520)
        sag_alan.pack(side="right", fill="both", expand=True)

        form_sutunu = tk.Frame(sag_alan, bg=RENKLER["kum"], width=380)
        form_sutunu.place(relx=0.5, rely=0.47, anchor="center", width=380)

        tk.Label(
            form_sutunu,
            text="OTURUM AÇIN",
            font=FONTLAR["buyuk_sayi"],
            bg=RENKLER["kum"],
            fg=RENKLER["yazi"],
            anchor="w",
        ).pack(fill="x", pady=(0, 4))

        tk.Label(
            form_sutunu,
            text=f"{OTEL_ADI} yönetim paneline erişmek için bilgilerinizi girin.",
            font=FONTLAR["kucuk"],
            bg=RENKLER["kum"],
            fg=RENKLER["soluk_yazi"],
            anchor="w",
        ).pack(fill="x", pady=(0, 22))

        # --- Kullanıcı Adı ---
        tk.Label(
            form_sutunu,
            text="KULLANICI ADI",
            font=FONTLAR["kucuk"],
            bg=RENKLER["kum"],
            fg=RENKLER["soluk_yazi"],
            anchor="w",
        ).pack(fill="x", pady=(0, 5))

        self.kullanici = ModernGiris(form_sutunu, width=32)
        self.kullanici.pack(fill="x", pady=(0, 16))
        self.kullanici.bind("<Return>", lambda _e: self.giris_yap())

        # --- Şifre ---
        sifre_ust = tk.Frame(form_sutunu, bg=RENKLER["kum"])
        sifre_ust.pack(fill="x", pady=(0, 5))

        tk.Label(
            sifre_ust,
            text="ŞİFRE",
            font=FONTLAR["kucuk"],
            bg=RENKLER["kum"],
            fg=RENKLER["soluk_yazi"],
        ).pack(side="left")

        self.sifre_goster_etiket = tk.Label(
            sifre_ust,
            text="Göster",
            font=FONTLAR["kucuk"],
            bg=RENKLER["kum"],
            fg=RENKLER["portakal"],
            cursor="hand2",
        )
        self.sifre_goster_etiket.pack(side="right")
        self.sifre_goster_etiket.bind("<Button-1>", self._sifre_gorunurluk_degistir)

        self.sifre = ModernGiris(form_sutunu, width=32, show="•")
        self.sifre.pack(fill="x", pady=(0, 14))
        self.sifre.bind("<Return>", lambda _e: self.giris_yap())

        # Hatalı şifre/kullanıcı adı durumunda popup yerine burada yumuşak kırmızı kart açılır.
        self.giris_hata = InlineHataKarti(form_sutunu)

        # --- Belirgin Giriş Yap Butonu ---
        giris_btn = self.buton(
            form_sutunu,
            "GİRİŞ YAP",
            self.giris_yap,
            renk=RENKLER["portakal"],
            hover_renk=RENKLER["portakal_koyu"],
        )
        giris_btn.configure(font=FONTLAR["alt_baslik"], pady=12)
        giris_btn.pack(fill="x", pady=(8, 0))

        tk.Label(
            form_sutunu,
            text="Sadece yetkili otel personeli giriş yapabilir.",
            font=FONTLAR["kucuk"],
            bg=RENKLER["kum"],
            fg=RENKLER["soluk_yazi"],
            anchor="w",
        ).pack(fill="x", pady=(16, 0))

    def _kapak_gorselini_yukle(self):
        """Pürüzsüz S-eğrisi arka planını ve gorseller/ içindeki otel fotoğrafını yükler."""
        dalga_yol = dalga_gorsel_yolu("dalga_yan_admin.png")
        if dalga_yol.exists():
            try:
                self._yan_dalga_gorsel = tk.PhotoImage(file=str(dalga_yol))
            except tk.TclError:
                self._yan_dalga_gorsel = None

        for aday in ("otel4.png", "otel.png", "otel2.png", "ana.png"):
            yol = GORSEL_KLASORU / aday
            if yol.exists():
                try:
                    img = tk.PhotoImage(file=str(yol))
                    if img.width() > 420:
                        carpan = max(1, round(img.width() / 340))
                        img = img.subsample(carpan, carpan)
                    self._kapak_gorsel = img
                    return
                except tk.TclError:
                    continue

    def _sol_paneli_ciz(self, olay):
        """Sol panelde pikselsiz, üstten ve alttan kesintisiz S-kıvrımlı mavi arka plan ve otel fotoğrafını gösterir."""
        w, h = olay.width, olay.height
        self.sol_tuval.delete("all")
        if w < 80 or h < 80:
            return

        top_y = 0
        if self._yan_dalga_gorsel is not None:
            img_h = self._yan_dalga_gorsel.height()
            top_y = max(0, (h - img_h) // 2)
            self.sol_tuval.create_image(0, top_y, anchor="nw", image=self._yan_dalga_gorsel)
            merkez_y = top_y + img_h // 2
        else:
            self.sol_tuval.create_rectangle(0, 0, int(w * 0.80), h, fill=RENKLER["deniz"], outline="")
            merkez_y = int(h * 0.46)

        merkez_x = int(w * 0.42)

        if self._kapak_gorsel is not None:
            gw = self._kapak_gorsel.width()
            gh = self._kapak_gorsel.height()
            foto_y = merkez_y - 34
            self.sol_tuval.create_rectangle(
                merkez_x - gw // 2 - 7,
                foto_y - gh // 2 - 7,
                merkez_x + gw // 2 + 7,
                foto_y + gh // 2 + 7,
                fill="#FFFFFF",
                outline="",
            )
            self.sol_tuval.create_image(merkez_x, foto_y, image=self._kapak_gorsel)
            yazi_y = foto_y + gh // 2 + 34
        else:
            yazi_y = merkez_y

        self.sol_tuval.create_text(
            merkez_x,
            yazi_y,
            text=OTEL_ADI.upper(),
            font=FONTLAR["alt_baslik"],
            fill=RENKLER["beyaz"],
        )
        self.sol_tuval.create_text(
            merkez_x,
            yazi_y + 24,
            text="Antalya · Oda, Rezervasyon ve Doluluk Yönetimi",
            font=FONTLAR["kucuk"],
            fill="#DCEAF5",
        )

    def _sifre_gorunurluk_degistir(self, _olay=None):
        self._sifre_gorunur = not self._sifre_gorunur
        self.sifre.kutu.configure(show="" if self._sifre_gorunur else "•")
        self.sifre_goster_etiket.configure(text="Gizle" if self._sifre_gorunur else "Göster")

    def yenile(self):
        self.giris_hata.gizle()
        self.kullanici.delete(0, tk.END)
        self.sifre.delete(0, tk.END)
        self._sifre_gorunur = False
        self.sifre.kutu.configure(show="•")
        self.sifre_goster_etiket.configure(text="Göster")
        self.kullanici.kutu.focus_set()

    def giris_yap(self):
        """Giriş bilgilerini doğrular; hatalıysa popup yerine saydam kırmızı kartta mesaj gösterir."""
        self.giris_hata.gizle()
        try:
            basarili = self.sistem.admin_giris(self.kullanici.get(), self.sifre.get())
        except GirisKilitliHatasi as e:
            self.sifre.delete(0, tk.END)
            self.giris_hata.goster(e, baslik="Giriş Geçici Olarak Kilitlendi")
            return
        self.sifre.delete(0, tk.END)          # şifre ekranda/bellekte kutuda bekletilmez
        if basarili:
            self.uygulama.yonetici_oturumu = True
            self.uygulama.goster("admin", yon="sol")
        else:
            # Hangisinin yanlış olduğu söylenmez: kullanıcı adını tahmin etmeyi zorlaştırır
            self.giris_hata.goster(
                "Kullanıcı adı ya da şifre hatalı. Lütfen bilgilerinizi kontrol edip tekrar deneyin.",
                baslik="Oturum Açılamadı",
            )


def _tip_sayilari(sistem):
    """Oda tiplerine göre aktif rezervasyon sayısı: {"Suit": 3, ...}"""
    sayilar = {}
    for rez in sistem.rezervasyon_ara(""):
        if not rez.aktif_mi:
            continue
        try:
            tip = sistem.oda_bul(rez.oda_no).tip
        except OtelHatasi:          # oda silinmişse o rezervasyonu atla
            continue
        sayilar[tip] = sayilar.get(tip, 0) + 1
    return sayilar


def doluluk_grafigi_ciz(cerceve, sistem, gun_sayisi=14):
    """Solda önümüzdeki günlerin doluluk çubuk grafiği, sağda oda tiplerine göre pasta grafik çizer."""
    bugun = date.today()
    gunler = [bugun + timedelta(days=i) for i in range(gun_sayisi)]
    oranlar = [sistem.doluluk(gun)["oran"] for gun in gunler]
    etiketler = [gun.strftime("%d.%m") for gun in gunler]
    renkler = [RENKLER["kirmizi"] if oran >= 80 else RENKLER["deniz"] for oran in oranlar]

    sekil = Figure(figsize=(8.6, 4.6), dpi=100)
    sekil.patch.set_facecolor(RENKLER["beyaz"])
    cubuk_ekseni = sekil.add_axes([0.07, 0.16, 0.56, 0.74])
    pasta_ekseni = sekil.add_axes([0.68, 0.12, 0.30, 0.78])

    cubuklar = cubuk_ekseni.bar(etiketler, oranlar, color=renkler)
    cubuk_ekseni.set_ylim(0, 110)
    cubuk_ekseni.set_ylabel("Doluluk (%)")
    cubuk_ekseni.set_title(f"Önümüzdeki {gun_sayisi} günün doluluk oranı", fontsize=11)
    cubuk_ekseni.spines[["top", "right"]].set_visible(False)
    cubuk_ekseni.tick_params(axis="x", labelrotation=60, labelsize=7 if gun_sayisi > 14 else 8)
    if gun_sayisi <= 14:            # 30 günde yazılar üst üste binmesin
        for cubuk, oran in zip(cubuklar, oranlar):
            cubuk_ekseni.text(cubuk.get_x() + cubuk.get_width() / 2, oran + 2, f"%{oran:g}",
                              ha="center", fontsize=7)

    tipler = _tip_sayilari(sistem)
    if tipler:
        pasta_ekseni.pie(list(tipler.values()), labels=list(tipler.keys()), autopct="%1.0f%%",
                         colors=[RENKLER["deniz"], RENKLER["portakal"], RENKLER["yesil"], RENKLER["kirmizi"]],
                         textprops={"fontsize": 8}, startangle=90)
    else:
        pasta_ekseni.text(0.5, 0.5, "Aktif rezervasyon yok", ha="center", va="center")
        pasta_ekseni.axis("off")
    pasta_ekseni.set_title("Oda tipine göre rezervasyon", fontsize=11)

    tuval = FigureCanvasTkAgg(sekil, master=cerceve)
    tuval.draw()
    tuval.get_tk_widget().pack(fill="both", expand=True)
    return tuval


class AdminPaneli(BasePanel):
    """Yönetici dashboard'u: solda koyu menü, sağda seçilen bölümün içeriği."""

    # (menüde görünen ad, sayfayı kuran metot adı)
    BOLUMLER = (
        ("Özet", "_ozet_sekmesi"),
        ("Odalar", "_odalar_sekmesi"),
        ("Rezervasyonlar", "_rezervasyonlar_sekmesi"),
        ("Giriş / Çıkış", "_giris_cikis_sekmesi"),
        ("Müşteriler", "_musteriler_sekmesi"),
        ("Yorum ve Öneriler", "_yorumlar_sekmesi"),
        ("Doluluk", "_doluluk_sekmesi"),
        ("Gelir ve İstatistik", "_gelir_sekmesi"),
        ("Grafik", "_grafik_sekmesi"),
        ("İşlem Kaydı", "_islem_kaydi_sekmesi"),
    )

    # filtre kutusu -> kayıttaki durum ("Bekliyor" -> "aktif" ...)
    DURUMLAR = {yazi: kod for kod, yazi in Rezervasyon.DURUM_YAZILARI.items()}

    def __init__(self, uygulama, sistem):
        super().__init__(uygulama, sistem)
        self._tablo_stilini_kur()
        self.menu_butonlari = []
        self.sayfalar = []
        self.aktif_bolum = 0
        self.grafik_tuvalleri = []
        self.musteri_siralama = ("giris", False)     # (kolon, ters mi)
        self._son_islem = time.monotonic()           # oturum zaman aşımı için son fare/klavye hareketi
        self._zaman_asimi_id = None
        for olay in ("<Any-KeyPress>", "<Any-ButtonPress>", "<Motion>"):   # her hareket süreyi sıfırlar
            self.bind_all(olay, self._islem_yapildi, add="+")

        self._ust_cubuk()
        govde = tk.Frame(self, bg=RENKLER["kum"])
        govde.pack(fill="both", expand=True)
        self._yan_menu(govde)
        self.icerik = tk.Frame(govde, bg=RENKLER["kum"])
        self.icerik.pack(side="left", fill="both", expand=True, padx=16, pady=12)

        # Her bölüm kendi metodunda kurulur; getattr ile listedeki metot adı çağrılır
        for _ad, metot_adi in self.BOLUMLER:
            sayfa = tk.Frame(self.icerik, bg=RENKLER["kum"])
            sayfa.place(relx=0, rely=0, relwidth=1, relheight=1)
            self.sayfalar.append(sayfa)
            getattr(self, metot_adi)(sayfa)
        self.bolum_sec(0)

    # ================================================================ genel yapı
    def _tablo_stilini_kur(self):
        """Admin tabloları müşteri tablosundan biraz daha sık satırlı olsun (daha çok kayıt sığsın)."""
        stil = ttk.Style(self)
        stil.configure("Yonetim.Treeview", rowheight=28, font=FONTLAR["normal"])
        stil.configure("Yonetim.Treeview.Heading", background=RENKLER["lacivert"],
                       foreground=RENKLER["beyaz"], font=FONTLAR["kalin"], padding=(6, 7))
        stil.map("Yonetim.Treeview.Heading", background=[("active", RENKLER["deniz_koyu"])])
        stil.configure("Yonetim.Horizontal.TProgressbar", troughcolor=RENKLER["gri_acik"],
                       background=RENKLER["deniz"], thickness=18)

    def _ust_cubuk(self):
        """En üstte koyu şerit: solda panel adı, sağda Çıkış butonu."""
        bar = tk.Frame(self, bg=RENKLER["lacivert"], padx=20, pady=11)
        bar.pack(fill="x")
        tk.Label(bar, text="YÖNETİM PANELİ", font=FONTLAR["baslik"], bg=RENKLER["lacivert"],
                 fg=RENKLER["beyaz"]).pack(side="left")
        tk.Label(bar, text=f"  ·  {OTEL_ADI}", font=FONTLAR["normal"], bg=RENKLER["lacivert"],
                 fg=RENKLER["gri_kenar"]).pack(side="left", pady=(6, 0))
        self.buton(bar, "ÇIKIŞ", self.cikis_yap, renk=RENKLER["kirmizi"],
                   hover_renk=RENKLER["kirmizi_koyu"]).pack(side="right")
        self.buton(bar, "ŞİFRE DEĞİŞTİR", self.sifre_degistir_penceresi,
                   renk=RENKLER["deniz"]).pack(side="right", padx=10)

    def _yan_menu(self, ebeveyn):
        """Solda koyu dikey menü: müşteri panelinden görsel olarak ayrılsın diye dashboard düzeni."""
        menu = tk.Frame(ebeveyn, bg=RENKLER["yazi"], width=200)
        menu.pack(side="left", fill="y")
        menu.pack_propagate(False)
        tk.Label(menu, text="MENÜ", font=FONTLAR["kucuk"], bg=RENKLER["yazi"],
                 fg=RENKLER["soluk_yazi"], anchor="w").pack(fill="x", padx=20, pady=(18, 6))
        for indeks, (ad, _metot) in enumerate(self.BOLUMLER):
            btn = tk.Label(menu, text=ad, font=FONTLAR["kalin"], bg=RENKLER["yazi"],
                           fg=RENKLER["gri_kenar"], anchor="w", padx=20, pady=10, cursor="hand2")
            btn.pack(fill="x")
            btn.bind("<Button-1>", lambda _e, i=indeks: self.bolum_sec(i))
            btn.bind("<Enter>", lambda _e, i=indeks: self._menu_hover(i, True))
            btn.bind("<Leave>", lambda _e, i=indeks: self._menu_hover(i, False))
            self.menu_butonlari.append(btn)
        tk.Label(menu, text="admin olarak giriş yapıldı", font=FONTLAR["kucuk"], bg=RENKLER["yazi"],
                 fg=RENKLER["soluk_yazi"]).pack(side="bottom", pady=14)

    def _menu_hover(self, indeks, uzerinde):
        if indeks != self.aktif_bolum:
            self.menu_butonlari[indeks].configure(bg=RENKLER["lacivert"] if uzerinde else RENKLER["yazi"])

    def bolum_sec(self, indeks):
        """Menüden seçilen bölümü öne getirir ve menüde vurgular."""
        self.aktif_bolum = indeks
        for i, btn in enumerate(self.menu_butonlari):
            secili = i == indeks
            btn.configure(bg=RENKLER["portakal"] if secili else RENKLER["yazi"],
                          fg=RENKLER["beyaz"] if secili else RENKLER["gri_kenar"])
        self.sayfalar[indeks].tkraise()
        if self.BOLUMLER[indeks][0] == "Grafik":
            self._grafik_yenile()

    def cikis_yap(self):
        if messagebox.askyesno("Çıkış", "Yönetici panelinden çıkılsın mı?"):
            self.oturumu_kapat()

    def oturumu_kapat(self, neden="Yönetici çıkış yaptı"):
        """Oturumu kapatır: zamanlayıcı durur, panel bir daha girişsiz açılamaz."""
        self.uygulama.yonetici_oturumu = False
        self.sistem.admin_cikis(neden)
        if self._zaman_asimi_id is not None:
            self.after_cancel(self._zaman_asimi_id)
            self._zaman_asimi_id = None
        self.bolum_sec(0)
        self.uygulama.goster("ana", yon="sag")

    # ================================================================ oturum güvenliği
    def _islem_yapildi(self, _olay=None):
        self._son_islem = time.monotonic()

    def _zaman_asimini_kontrol_et(self):
        """30 saniyede bir bakar: yönetici uzun süredir bir şey yapmadıysa oturumu kendiliğinden kapatır."""
        self._zaman_asimi_id = None
        if not self.uygulama.yonetici_oturumu:
            return
        if time.monotonic() - self._son_islem >= OTURUM_ZAMAN_ASIMI:
            for pencere in self.winfo_children():     # açık küçük pencereleri (detay, şifre) kapat
                if isinstance(pencere, tk.Toplevel):
                    pencere.destroy()
            self.oturumu_kapat("Oturum zaman aşımıyla kapandı")
            messagebox.showinfo("Oturum kapandı",
                                f"{OTURUM_ZAMAN_ASIMI // 60} dakika işlem yapılmadığı için güvenlik amacıyla "
                                "yönetici oturumu kapatıldı.")
            return
        self._zaman_asimi_id = self.after(30_000, self._zaman_asimini_kontrol_et)

    def yenile(self):
        """Panel her açıldığında ya da veri değişince tüm bölümler güncellenir."""
        if not self.uygulama.yonetici_oturumu:
            # Giriş yapılmadan panel açılamaz (ör. kodda yanlışlıkla goster("admin") çağrılırsa)
            self.after_idle(lambda: self.uygulama.goster("admin_giris", yon="sag"))
            return
        if self._zaman_asimi_id is None:
            self._son_islem = time.monotonic()
            self._zaman_asimi_id = self.after(30_000, self._zaman_asimini_kontrol_et)
        self._ozet_yenile()
        self._odalar_yenile()
        self._rezervasyonlar_yenile()
        self._giris_cikis_yenile()
        self._musteriler_yenile()
        self._yorumlar_yenile()
        self._doluluk_yenile()
        self._gelir_yenile()
        self._islem_kaydi_yenile()
        if self.BOLUMLER[self.aktif_bolum][0] == "Grafik":
            self._grafik_yenile()

    # ================================================================ ortak yardımcılar
    def baslik(self, ebeveyn, yazi, aciklama=""):
        tk.Label(ebeveyn, text=yazi, font=FONTLAR["alt_baslik"], bg=RENKLER["kum"],
                 fg=RENKLER["yazi"], anchor="w").pack(fill="x")
        if aciklama:
            tk.Label(ebeveyn, text=aciklama, font=FONTLAR["kucuk"], bg=RENKLER["kum"],
                     fg=RENKLER["soluk_yazi"], anchor="w").pack(fill="x", pady=(0, 8))

    def kart(self, ebeveyn, **ayar):
        return tk.Frame(ebeveyn, bg=RENKLER["kart"], highlightbackground=RENKLER["gri_kenar"],
                        highlightthickness=1, **ayar)

    def tablo_olustur(self, ebeveyn, kolonlar, basliklar, genislikler, yukseklik=10):
        """Kaydırma çubuklu Treeview kurar ve döndürür. Bütün admin tabloları bunu kullanır."""
        cerceve = tk.Frame(ebeveyn, bg=RENKLER["beyaz"], highlightbackground=RENKLER["gri_kenar"],
                           highlightthickness=1)
        tablo = ttk.Treeview(cerceve, columns=kolonlar, show="headings", height=yukseklik,
                             style="Yonetim.Treeview", selectmode="browse")
        for kolon, baslik, genislik in zip(kolonlar, basliklar, genislikler):
            tablo.heading(kolon, text=baslik)
            tablo.column(kolon, width=genislik, minwidth=40, anchor="center")
        tablo.tag_configure("cift", background=RENKLER["gri_acik"])
        tablo.tag_configure("iptal", foreground="#9AA5B1")
        kaydirma = ttk.Scrollbar(cerceve, orient="vertical", command=tablo.yview)
        tablo.configure(yscrollcommand=kaydirma.set)
        tablo.pack(side="left", fill="both", expand=True)
        kaydirma.pack(side="right", fill="y")
        cerceve.tablo = tablo
        return cerceve

    @staticmethod
    def tabloyu_temizle(tablo):
        tablo.delete(*tablo.get_children())

    @staticmethod
    def satir_etiketi(sira, ek=()):
        """Zebra görünüm için çift satırlara 'cift' etiketi verir."""
        return tuple(ek) + (("cift",) if sira % 2 else ())

    @staticmethod
    def durum_yazisi(durum):
        """'iptal' -> 'İptal', 'konakliyor' -> 'Konaklıyor' (capitalize Türkçe harfleri bilmez)."""
        return Rezervasyon.DURUM_YAZILARI.get(durum, durum)

    @staticmethod
    def para(tutar):
        """45000.0 -> '45.000 TL'"""
        return f"{tutar:,.0f} TL".replace(",", ".")

    def bilgi_yaz(self, etiket, metin, hata=False):
        """Formların altındaki kısa yeşil (ya da kırmızı) bilgi yazısı."""
        etiket.configure(text=metin, fg=RENKLER["kirmizi"] if hata else RENKLER["yesil"])

    def secili_deger(self, tablo, uyari):
        """Tabloda seçili satırın ilk kolonunu döndürür; seçim yoksa uyarı gösterip None döner."""
        secim = tablo.selection()
        if not secim:
            messagebox.showinfo("Seçim yok", uyari)
            return None
        return tablo.item(secim[0], "values")[0]

    def islem_yap(self, fonksiyon, *args):
        """OtelSistemi çağrısını hataya karşı korur. Başarılıysa sonucu, hata varsa None döner."""
        try:
            return fonksiyon(*args)
        except OtelHatasi as hata:
            hata_goster(hata)
            return None

    # ================================================================ 1) ÖZET
    def _ozet_sekmesi(self, sayfa):
        self.baslik(sayfa, "Genel Durum", "Bütün değerler oda ve rezervasyon kayıtlarından anlık hesaplanır.")
        izgara = tk.Frame(sayfa, bg=RENKLER["kum"])
        izgara.pack(fill="x")
        self.ozet_kartlari = {}
        kartlar = (("toplam_oda", "TOPLAM ODA", RENKLER["deniz"]),
                   ("aktif", "AKTİF REZERVASYON", RENKLER["yesil"]),
                   ("iptal", "İPTAL EDİLEN", RENKLER["kirmizi"]),
                   ("musteri_sayisi", "MÜŞTERİ SAYISI", RENKLER["deniz"]),
                   ("gelir", "TOPLAM GELİR", RENKLER["portakal_koyu"]),
                   ("en_cok_tercih_edilen_tip", "EN ÇOK TERCİH EDİLEN TİP", RENKLER["lacivert"]))
        for sira, (anahtar, yazi, renk) in enumerate(kartlar):
            kutu = self.kart(izgara, padx=16, pady=10)
            kutu.grid(row=sira // 3, column=sira % 3, sticky="nsew", padx=6, pady=6)
            tk.Label(kutu, text=yazi, font=FONTLAR["kucuk"], bg=RENKLER["kart"],
                     fg=RENKLER["soluk_yazi"], anchor="w").pack(fill="x")
            deger = tk.Label(kutu, text="-", font=(FONTLAR["baslik"][0], 22, "bold"),
                             bg=RENKLER["kart"], fg=renk, anchor="w")
            deger.pack(fill="x")
            self.ozet_kartlari[anahtar] = deger
        for sutun in range(3):
            izgara.columnconfigure(sutun, weight=1)

        # Bugünün doluluğu ve günlük hareketler
        serit = self.kart(sayfa, padx=16, pady=10)
        serit.pack(fill="x", padx=6, pady=(6, 10))
        self.ozet_doluluk = tk.Label(serit, text="", font=FONTLAR["kalin"], bg=RENKLER["kart"],
                                     fg=RENKLER["yazi"], anchor="w")
        self.ozet_doluluk.pack(fill="x")
        self.ozet_cubuk = ttk.Progressbar(serit, maximum=100, style="Yonetim.Horizontal.TProgressbar")
        self.ozet_cubuk.pack(fill="x", pady=6)
        self.ozet_hareket = tk.Label(serit, text="", font=FONTLAR["normal"], bg=RENKLER["kart"],
                                     fg=RENKLER["soluk_yazi"], anchor="w")
        self.ozet_hareket.pack(fill="x")

        tk.Label(sayfa, text="Son 5 rezervasyon", font=FONTLAR["kalin"], bg=RENKLER["kum"],
                 fg=RENKLER["yazi"], anchor="w").pack(fill="x", padx=6)
        kutu = self.tablo_olustur(sayfa, ("no", "musteri", "oda", "giris", "cikis", "durum"),
                                  ("Rez No", "Müşteri", "Oda", "Giriş", "Çıkış", "Durum"),
                                  (100, 200, 70, 110, 110, 90), yukseklik=5)
        kutu.pack(fill="both", expand=True, padx=6, pady=(4, 0))
        self.son_tablo = kutu.tablo

    def _ozet_yenile(self):
        ist = self.sistem.istatistikler()
        for anahtar, etiket in self.ozet_kartlari.items():
            deger = ist[anahtar]
            etiket.configure(text=self.para(deger) if anahtar == "gelir" else str(deger))
        bugun = date.today()
        dol = self.sistem.doluluk(bugun)
        bakim = f", {len(dol['bakimda'])} bakımda" if dol["bakimda"] else ""
        self.ozet_doluluk.configure(
            text=f"Bugün ({tarih_yaz(bugun)}): {ist['toplam_oda']} odadan {len(dol['dolu'])} dolu, "
                 f"{len(dol['bos'])} boş{bakim}  ·  doluluk %{dol['oran']:g}")
        self.ozet_cubuk["value"] = dol["oran"]
        hareket = self.sistem.gunluk_hareketler(bugun)
        yorum = self.sistem.yorum_ozeti()
        self.ozet_hareket.configure(
            text=f"Bugün giriş yapacak: {len(hareket['girisler'])}   ·   "
                 f"Bugün çıkış yapacak: {len(hareket['cikislar'])}   ·   "
                 f"Okunmamış görüş/öneri: {yorum['yeni']}")
        self.tabloyu_temizle(self.son_tablo)
        sonlar = self.sistem.rezervasyon_ara("")[-5:][::-1]
        for sira, rez in enumerate(sonlar):
            self.son_tablo.insert("", "end", tags=self.satir_etiketi(sira, () if rez.aktif_mi else ("iptal",)),
                                  values=(rez.rez_no, rez.musteri.tam_ad, rez.oda_no, tarih_yaz(rez.giris),
                                          tarih_yaz(rez.cikis), self.durum_yazisi(rez.durum)))

    # ================================================================ 2) ODALAR
    def _odalar_sekmesi(self, sayfa):
        self.baslik(sayfa, "Oda Yönetimi", "Tablodan oda seçince bilgileri forma gelir. "
                                          "Oda numarası güncellemede değiştirilemez.")
        kutu = self.tablo_olustur(sayfa, ("no", "tip", "kap", "fiyat", "durum"),
                                  ("Oda No", "Tip", "Kapasite", "Gecelik Fiyat", "Bugün"),
                                  (90, 180, 90, 140, 100), yukseklik=9)
        kutu.pack(fill="both", expand=True)
        self.oda_tablosu = kutu.tablo
        self.oda_tablosu.tag_configure("dolu", foreground=RENKLER["kirmizi"])
        self.oda_tablosu.tag_configure("bakim", foreground=RENKLER["portakal_koyu"])
        self.oda_tablosu.bind("<<TreeviewSelect>>", self.oda_secildi)

        form = self.kart(sayfa, padx=14, pady=10)
        form.pack(fill="x", pady=(10, 0))
        alanlar = tk.Frame(form, bg=RENKLER["kart"])
        alanlar.pack(fill="x")
        for sutun, yazi in enumerate(("Oda No", "Oda Tipi", "Kapasite", "Gecelik Fiyat (TL)")):
            tk.Label(alanlar, text=yazi, font=FONTLAR["kalin"], bg=RENKLER["kart"],
                     fg=RENKLER["yazi"]).grid(row=0, column=sutun, sticky="w", padx=6)
        self.oda_no_kutu = ModernGiris(alanlar, width=10)
        self.oda_no_kutu.grid(row=1, column=0, padx=6, pady=4, sticky="w")
        self.oda_tip_secici = ModernSecici(alanlar, ODA_TIPLERI, genislik=14)
        self.oda_tip_secici.grid(row=1, column=1, padx=6, pady=4, sticky="w")
        self.oda_kapasite = ModernSayac(alanlar, min_deger=1, max_deger=10, baslangic=2)
        self.oda_kapasite.grid(row=1, column=2, padx=6, pady=4, sticky="w")
        self.oda_fiyat_kutu = ModernGiris(alanlar, width=12)
        self.oda_fiyat_kutu.grid(row=1, column=3, padx=6, pady=4, sticky="w")

        butonlar = tk.Frame(form, bg=RENKLER["kart"])
        butonlar.pack(fill="x", pady=(8, 0))
        self.buton(butonlar, "EKLE", self.oda_ekle).pack(side="left", padx=(6, 6))
        self.buton(butonlar, "GÜNCELLE", self.oda_guncelle, renk=RENKLER["deniz"]).pack(side="left", padx=6)
        self.buton(butonlar, "SİL", self.oda_sil, renk=RENKLER["kirmizi"]).pack(side="left", padx=6)
        self.buton(butonlar, "BAKIM AÇ / KAPAT", self.oda_bakim_degistir, renk=RENKLER["lacivert"]
                   ).pack(side="left", padx=6)
        self.buton(butonlar, "TEMİZLE", self.oda_formu_temizle, renk=RENKLER["soluk_yazi"],
                   hover_renk=RENKLER["yazi"]).pack(side="left", padx=6)
        self.oda_bilgi = tk.Label(butonlar, text="", font=FONTLAR["kalin"], bg=RENKLER["kart"])
        self.oda_bilgi.pack(side="left", padx=12)

    def _odalar_yenile(self):
        self.tabloyu_temizle(self.oda_tablosu)
        dolu_odalar = {oda.oda_no for oda, _rez in self.sistem.doluluk(date.today())["dolu"]}
        for sira, oda in enumerate(self.sistem.odalari_getir()):
            dolu = oda.oda_no in dolu_odalar
            durum, etiket = ("Bakımda", ("bakim",)) if oda.bakimda else ("Dolu", ("dolu",)) if dolu else ("Boş", ())
            self.oda_tablosu.insert("", "end", tags=self.satir_etiketi(sira, etiket),
                                    values=(oda.oda_no, oda.tip, oda.kapasite, self.para(oda.fiyat), durum))

    def oda_secildi(self, _olay=None):
        secim = self.oda_tablosu.selection()
        if not secim:
            return
        oda = self.islem_yap(self.sistem.oda_bul, self.oda_tablosu.item(secim[0], "values")[0])
        if oda is None:
            return
        self.oda_formu_temizle(secimi_kaldir=False)
        self.oda_no_kutu.insert(0, str(oda.oda_no))
        self.oda_no_kutu.kutu.configure(state="disabled")      # güncellemede numara değişmesin
        self.oda_tip_secici.current(ODA_TIPLERI.index(oda.tip))
        self.oda_kapasite.delete(0, tk.END)
        self.oda_kapasite.insert(0, str(oda.kapasite))
        self.oda_fiyat_kutu.insert(0, f"{oda.fiyat:g}")

    def oda_formu_temizle(self, secimi_kaldir=True):
        self.oda_no_kutu.kutu.configure(state="normal")
        self.oda_no_kutu.delete(0, tk.END)
        self.oda_fiyat_kutu.delete(0, tk.END)
        self.oda_kapasite.delete(0, tk.END)
        self.oda_kapasite.insert(0, "2")
        self.oda_tip_secici.current(0)
        if secimi_kaldir:
            self.oda_tablosu.selection_remove(*self.oda_tablosu.selection())
            self.oda_bilgi.configure(text="")

    def _oda_form_degerleri(self):
        return (self.oda_no_kutu.get(), self.oda_tip_secici.get(), self.oda_kapasite.get(),
                self.oda_fiyat_kutu.get().replace(",", "."))

    def oda_ekle(self):
        oda = self.islem_yap(self.sistem.oda_ekle, *self._oda_form_degerleri())
        if oda:
            self.oda_formu_temizle()
            self.yenile()
            self.bilgi_yaz(self.oda_bilgi, f"{oda.oda_no} numaralı oda eklendi.")

    def oda_guncelle(self):
        if not self.oda_tablosu.selection():
            messagebox.showinfo("Seçim yok", "Güncellemek için tablodan bir oda seçin.")
            return
        oda = self.islem_yap(self.sistem.oda_guncelle, *self._oda_form_degerleri())
        if oda:
            self.oda_formu_temizle()
            self.yenile()
            self.bilgi_yaz(self.oda_bilgi, f"{oda.oda_no} numaralı oda güncellendi.")

    def oda_sil(self):
        oda_no = self.secili_deger(self.oda_tablosu, "Silmek için tablodan bir oda seçin.")
        if oda_no is None or not messagebox.askyesno("Oda silinsin mi?", f"{oda_no} numaralı oda silinsin mi?"):
            return
        try:
            self.sistem.oda_sil(oda_no)
        except OtelHatasi as hata:
            hata_goster(hata)
            return
        self.oda_formu_temizle()
        self.yenile()
        self.bilgi_yaz(self.oda_bilgi, f"{oda_no} numaralı oda silindi.")

    def oda_bakim_degistir(self):
        """Seçili odayı bakıma alır ya da bakımdan çıkarır."""
        oda_no = self.secili_deger(self.oda_tablosu, "Önce tablodan bir oda seçin.")
        if oda_no is None:
            return
        oda = self.islem_yap(self.sistem.oda_bul, oda_no)
        if oda is None:
            return
        soru = (f"Oda {oda.oda_no} bakımdan çıkarılsın mı? Tekrar rezervasyon alınabilir."
                if oda.bakimda else f"Oda {oda.oda_no} bakıma alınsın mı? Bakımdayken aramada çıkmaz.")
        if not messagebox.askyesno("Bakım", soru):
            return
        sonuc = self.islem_yap(self.sistem.oda_bakim_ayarla, oda.oda_no, not oda.bakimda)
        if sonuc is None:
            return
        oda, bekleyenler = sonuc
        self.yenile()
        self.bilgi_yaz(self.oda_bilgi, f"Oda {oda.oda_no} {'bakıma alındı' if oda.bakimda else 'kullanıma açıldı'}.")
        if oda.bakimda and bekleyenler:
            messagebox.showwarning("Bekleyen rezervasyonlar",
                                   f"Oda {oda.oda_no} için ileri tarihli {len(bekleyenler)} rezervasyon var:\n"
                                   + ", ".join(r.rez_no for r in bekleyenler)
                                   + "\n\nRezervasyonlar bölümünden başka odaya taşıyabilirsiniz.")

    # ================================================================ 3) REZERVASYONLAR
    def _rezervasyonlar_sekmesi(self, sayfa):
        self.baslik(sayfa, "Rezervasyon Yönetimi", "Rez no, ad, telefon ya da oda no yazarak arayın.")
        ust = tk.Frame(sayfa, bg=RENKLER["kum"])
        ust.pack(fill="x", pady=(0, 8))
        self.rez_arama = ModernGiris(ust, width=34)
        self.rez_arama.pack(side="left")
        self.rez_arama.bind("<KeyRelease>", lambda _e: self._rezervasyonlar_yenile())
        tk.Label(ust, text="Durum", font=FONTLAR["kalin"], bg=RENKLER["kum"],
                 fg=RENKLER["yazi"]).pack(side="left", padx=(16, 6))
        self.rez_durum = ttk.Combobox(ust, values=("Tümü",) + tuple(self.DURUMLAR), state="readonly", width=11)
        self.rez_durum.current(0)
        self.rez_durum.pack(side="left")
        self.rez_durum.bind("<<ComboboxSelected>>", lambda _e: self._rezervasyonlar_yenile())

        kolonlar = ("no", "musteri", "tel", "oda", "giris", "cikis", "gece", "kisi", "toplam", "durum")
        kutu = self.tablo_olustur(sayfa, kolonlar,
                                  ("Rez No", "Müşteri", "Telefon", "Oda", "Giriş", "Çıkış", "Gece", "Kişi",
                                   "Toplam", "Durum"),
                                  (85, 130, 105, 50, 90, 90, 45, 40, 95, 85), yukseklik=11)
        kutu.pack(fill="both", expand=True)
        self.rez_tablosu = kutu.tablo
        self.rez_tablosu.bind("<Double-1>", lambda _e: self.rezervasyon_detay())

        alt = tk.Frame(sayfa, bg=RENKLER["kum"])
        alt.pack(fill="x", pady=(8, 0))
        self.rez_ozet = tk.Label(alt, text="", font=FONTLAR["normal"], bg=RENKLER["kum"],
                                 fg=RENKLER["soluk_yazi"])
        self.rez_ozet.pack(side="left")
        self.buton(alt, "İPTAL ET", self.rezervasyon_iptal, renk=RENKLER["kirmizi"]).pack(side="right", padx=4)
        self.buton(alt, "GÜNCELLE", self.rezervasyon_guncelle_penceresi,
                   renk=RENKLER["deniz"]).pack(side="right", padx=4)
        self.buton(alt, "DETAY", self.rezervasyon_detay).pack(side="right", padx=4)

    def _rezervasyonlar_yenile(self):
        durum = self.rez_durum.get()
        hepsi = self.sistem.rezervasyon_ara("")
        bulunan = [r for r in self.sistem.rezervasyon_ara(self.rez_arama.get())
                   if durum == "Tümü" or r.durum == self.DURUMLAR[durum]]
        self.tabloyu_temizle(self.rez_tablosu)
        for sira, rez in enumerate(bulunan):
            self.rez_tablosu.insert(
                "", "end", tags=self.satir_etiketi(sira, () if rez.aktif_mi else ("iptal",)),
                values=(rez.rez_no, rez.musteri.tam_ad, rez.musteri.telefon, rez.oda_no, tarih_yaz(rez.giris),
                        tarih_yaz(rez.cikis), rez.gece, rez.kisi, self.para(rez.toplam), self.durum_yazisi(rez.durum)))
        sayilar = "  ·  ".join(f"{sum(r.durum == kod for r in hepsi)} {yazi.lower()}"
                               for kod, yazi in Rezervasyon.DURUM_YAZILARI.items())
        self.rez_ozet.configure(text=f"Listelenen {len(bulunan)}  ·  Toplam {len(hepsi)}  ·  {sayilar}")

    def _secili_rezervasyon(self):
        rez_no = self.secili_deger(self.rez_tablosu, "Önce tablodan bir rezervasyon seçin.")
        return None if rez_no is None else self.islem_yap(self.sistem.rezervasyon_bul, rez_no)

    def rezervasyon_detay(self):
        rez = self._secili_rezervasyon()
        if rez is None:
            return
        try:
            oda = self.sistem.oda_bul(rez.oda_no)
            oda_bilgi, fiyat = f"{oda.oda_no} ({oda.tip}, {oda.kapasite} kişilik)", self.para(oda.fiyat)
            d = self.sistem.ucret_detayi(rez.oda_no, rez.giris, rez.cikis, rez.kisi, rez.ekstralar)
            sezon, indirim = d["sezon_farki"], d["indirim"]
            ekstra = ", ".join(f"{ad} ({self.para(tutar)})" for ad, _adet, tutar in d["ekstra_kalemleri"])
        except OtelHatasi:
            oda_bilgi, fiyat, sezon, indirim, ekstra = f"{rez.oda_no} (silinmiş oda)", "-", 0, 0, ""
        satirlar = (("Rezervasyon No", rez.rez_no), ("Durum", self.durum_yazisi(rez.durum)),
                    ("Müşteri", rez.musteri.tam_ad), ("Telefon", rez.musteri.telefon),
                    ("Oda", oda_bilgi), ("Gecelik Fiyat", fiyat),
                    ("Giriş", tarih_yaz(rez.giris)), ("Çıkış", tarih_yaz(rez.cikis)),
                    ("Gece", rez.gece), ("Kişi", rez.kisi),
                    ("Sezon Farkı", self.para(sezon) if sezon else "Yok"),
                    ("İndirim", self.para(indirim) if indirim else "Yok"),
                    ("Ekstra Hizmetler", ekstra or "Yok"), ("Toplam Ücret", self.para(rez.toplam)))
        pencere = self._kucuk_pencere(f"Rezervasyon {rez.rez_no}")
        govde = tk.Frame(pencere, bg=RENKLER["beyaz"], padx=24, pady=18)
        govde.pack(fill="both", expand=True)
        for sira, (baslik, deger) in enumerate(satirlar):
            tk.Label(govde, text=baslik, font=FONTLAR["normal"], bg=RENKLER["beyaz"],
                     fg=RENKLER["soluk_yazi"], anchor="w").grid(row=sira, column=0, sticky="w", pady=2)
            tk.Label(govde, text=deger, font=FONTLAR["kalin"], bg=RENKLER["beyaz"],
                     fg=RENKLER["yazi"], anchor="w").grid(row=sira, column=1, sticky="w", padx=(18, 0), pady=2)
        self.buton(govde, "KAPAT", pencere.destroy).grid(row=len(satirlar), column=0, columnspan=2, pady=(14, 0))

    def _kucuk_pencere(self, baslik):
        """Detay/güncelleme için ana pencerenin üstünde açılan küçük pencere (Toplevel)."""
        pencere = tk.Toplevel(self)
        pencere.title(baslik)
        pencere.configure(bg=RENKLER["beyaz"])
        pencere.resizable(False, False)
        pencere.transient(self.winfo_toplevel())
        ana = self.winfo_toplevel()             # küçük pencere ana pencerenin ortasında açılsın
        pencere.geometry(f"+{ana.winfo_rootx() + 330}+{ana.winfo_rooty() + 120}")
        pencere.grab_set()                     # pencere kapanmadan arkadaki ekrana tıklanmasın
        return pencere

    def rezervasyon_guncelle_penceresi(self):
        rez = self._secili_rezervasyon()
        if rez is None:
            return
        if rez.durum in (Rezervasyon.IPTAL, Rezervasyon.TAMAMLANDI):
            messagebox.showinfo("Güncellenemez", f"{self.durum_yazisi(rez.durum)} durumundaki rezervasyon "
                                                 "güncellenemez.")
            return
        pencere = self._kucuk_pencere(f"{rez.rez_no} güncelle")
        govde = tk.Frame(pencere, bg=RENKLER["beyaz"], padx=24, pady=18)
        govde.pack(fill="both", expand=True)
        tk.Label(govde, text=f"{rez.rez_no}  ·  {rez.musteri.tam_ad}", font=FONTLAR["alt_baslik"],
                 bg=RENKLER["beyaz"], fg=RENKLER["yazi"]).grid(row=0, column=0, columnspan=2, sticky="w",
                                                               pady=(0, 10))
        oda_listesi = [str(o.oda_no) for o in self.sistem.odalari_getir()]
        oda_secici = ttk.Combobox(govde, values=oda_listesi, state="readonly", width=12)
        oda_secici.set(str(rez.oda_no))
        giris, cikis = ModernGiris(govde, width=14), ModernGiris(govde, width=14)
        giris.insert(0, tarih_yaz(rez.giris))
        cikis.insert(0, tarih_yaz(rez.cikis))
        kisi = ModernSayac(govde, min_deger=1, max_deger=10, baslangic=rez.kisi)
        for sira, (yazi, kutu) in enumerate((("Oda No", oda_secici), ("Giriş (GG.AA.YYYY)", giris),
                                             ("Çıkış (GG.AA.YYYY)", cikis), ("Kişi Sayısı", kisi)), start=1):
            tk.Label(govde, text=yazi, font=FONTLAR["kalin"], bg=RENKLER["beyaz"],
                     fg=RENKLER["yazi"]).grid(row=sira, column=0, sticky="w", pady=5)
            kutu.grid(row=sira, column=1, sticky="w", padx=(14, 0), pady=5)

        def kaydet():
            yeni = self.islem_yap(self.sistem.rezervasyon_guncelle, rez.rez_no, oda_secici.get(),
                                  giris.get(), cikis.get(), kisi.get())
            if yeni:
                pencere.destroy()
                self.yenile()
                messagebox.showinfo("Güncellendi", f"{yeni.rez_no} güncellendi.\nOda {yeni.oda_no}, "
                                                   f"{yeni.gece} gece, yeni toplam {self.para(yeni.toplam)}.")

        alt = tk.Frame(govde, bg=RENKLER["beyaz"])
        alt.grid(row=5, column=0, columnspan=2, pady=(14, 0))
        self.buton(alt, "KAYDET", kaydet).pack(side="left", padx=4)
        self.buton(alt, "VAZGEÇ", pencere.destroy, renk=RENKLER["soluk_yazi"],
                   hover_renk=RENKLER["yazi"]).pack(side="left", padx=4)

    def rezervasyon_iptal(self):
        rez = self._secili_rezervasyon()
        if rez is None:
            return
        if rez.durum != Rezervasyon.AKTIF:
            messagebox.showinfo("İptal edilemez", f"Bu rezervasyonun durumu: {self.durum_yazisi(rez.durum)}. "
                                                  "Sadece misafiri beklenen rezervasyonlar iptal edilebilir.")
            return
        if messagebox.askyesno("İptal", f"{rez.rez_no} ({rez.musteri.tam_ad}) iptal edilsin mi?"):
            if self.islem_yap(self.sistem.rezervasyon_iptal, rez.rez_no):
                self.yenile()
                messagebox.showinfo("İptal edildi", f"{rez.rez_no} iptal edildi. Oda bu tarihlerde yeniden boş.")

    # ================================================================ 4) GİRİŞ / ÇIKIŞ (check-in / check-out)
    def _giris_cikis_sekmesi(self, sayfa):
        self.baslik(sayfa, "Giriş / Çıkış (Resepsiyon)",
                    "Misafir otele gelince GİRİŞ YAP, ayrılınca ÇIKIŞ YAP. Erken çıkışta oda kalan günler için boşalır.")
        self.gc_bilgi = tk.Label(sayfa, text="", font=FONTLAR["kalin"], bg=RENKLER["kum"], fg=RENKLER["yazi"],
                                 anchor="w")
        self.gc_bilgi.pack(fill="x", pady=(0, 6))
        kolonlar = ("no", "musteri", "oda", "giris", "cikis", "kisi", "not")
        basliklar = ("Rez No", "Müşteri", "Oda", "Giriş", "Çıkış", "Kişi", "Not")
        genislikler = (85, 150, 55, 90, 90, 45, 150)

        tk.Label(sayfa, text="Gelecek misafirler (giriş yapabilecekler)", font=FONTLAR["kalin"],
                 bg=RENKLER["kum"], fg=RENKLER["deniz"], anchor="w").pack(fill="x")
        kutu = self.tablo_olustur(sayfa, kolonlar, basliklar, genislikler, yukseklik=5)
        kutu.pack(fill="both", expand=True, pady=(2, 4))
        self.gelecek_tablosu = kutu.tablo
        satir = tk.Frame(sayfa, bg=RENKLER["kum"])
        satir.pack(fill="x", pady=(0, 10))
        self.buton(satir, "GİRİŞ YAP (CHECK-IN)", self.misafir_giris_yap, renk=RENKLER["yesil"],
                   hover_renk=RENKLER["deniz"]).pack(side="left")

        tk.Label(sayfa, text="Oteldeki misafirler", font=FONTLAR["kalin"], bg=RENKLER["kum"],
                 fg=RENKLER["deniz"], anchor="w").pack(fill="x")
        kutu = self.tablo_olustur(sayfa, kolonlar, basliklar, genislikler, yukseklik=5)
        kutu.pack(fill="both", expand=True, pady=(2, 4))
        self.konaklayan_tablosu = kutu.tablo
        self.konaklayan_tablosu.tag_configure("ayrilacak", foreground=RENKLER["kirmizi"])
        satir = tk.Frame(sayfa, bg=RENKLER["kum"])
        satir.pack(fill="x")
        self.buton(satir, "ÇIKIŞ YAP (CHECK-OUT)", self.misafir_cikis_yap, renk=RENKLER["kirmizi"]).pack(side="left")
        tk.Label(satir, text="Kırmızı satırların çıkış günü geldi.", font=FONTLAR["kucuk"], bg=RENKLER["kum"],
                 fg=RENKLER["soluk_yazi"]).pack(side="left", padx=12)

    def _giris_cikis_yenile(self):
        bugun = date.today()
        listeler = self.sistem.giris_cikis_listeleri(bugun)
        for tablo in (self.gelecek_tablosu, self.konaklayan_tablosu):
            self.tabloyu_temizle(tablo)
        for sira, r in enumerate(listeler["gelecek"]):
            notu = "Bugün geliyor" if r.giris == bugun else f"{(bugun - r.giris).days} gün gecikti"
            self.gelecek_tablosu.insert("", "end", tags=self.satir_etiketi(sira), values=(
                r.rez_no, r.musteri.tam_ad, r.oda_no, tarih_yaz(r.giris), tarih_yaz(r.cikis), r.kisi, notu))
        for sira, r in enumerate(listeler["konaklayan"]):
            ayrilacak = r.cikis <= bugun
            notu = "Çıkış günü geldi" if ayrilacak else f"{(r.cikis - bugun).days} gece kaldı"
            self.konaklayan_tablosu.insert(
                "", "end", tags=self.satir_etiketi(sira, ("ayrilacak",) if ayrilacak else ()),
                values=(r.rez_no, r.musteri.tam_ad, r.oda_no, tarih_yaz(r.giris), tarih_yaz(r.cikis), r.kisi, notu))
        self.gc_bilgi.configure(text=f"Bugün {tarih_yaz(bugun)}  ·  gelecek {len(listeler['gelecek'])}  ·  "
                                     f"otelde {len(listeler['konaklayan'])}  ·  "
                                     f"çıkışı gelen {len(listeler['ayrilacak'])}")

    def misafir_giris_yap(self):
        rez_no = self.secili_deger(self.gelecek_tablosu, "Önce 'Gelecek misafirler' tablosundan bir satır seçin.")
        if rez_no and self.islem_yap(self.sistem.misafir_giris_yap, rez_no):
            self.yenile()
            messagebox.showinfo("Giriş yapıldı", f"{rez_no} için giriş (check-in) yapıldı. İyi tatiller!")

    def misafir_cikis_yap(self):
        rez_no = self.secili_deger(self.konaklayan_tablosu, "Önce 'Oteldeki misafirler' tablosundan bir satır seçin.")
        if rez_no is None:
            return
        rez = self.islem_yap(self.sistem.rezervasyon_bul, rez_no)
        if rez is None:
            return
        soru = f"{rez.rez_no} ({rez.musteri.tam_ad}) için çıkış yapılsın mı?"
        if date.today() < rez.cikis:
            soru += (f"\n\nÇıkış tarihi {tarih_yaz(rez.cikis)}. Erken çıkışta oda kalan günler için boşalır, "
                     "ücret iadesi yapılmaz.")
        if messagebox.askyesno("Çıkış", soru) and self.islem_yap(self.sistem.misafir_cikis_yap, rez_no):
            self.yenile()

    # ================================================================ 5) MÜŞTERİLER
    def _musteriler_sekmesi(self, sayfa):
        self.baslik(sayfa, "Müşteriler", "Rezervasyon yapmış müşteriler. Kolon başlığına tıklayarak sıralayın.")
        ust = tk.Frame(sayfa, bg=RENKLER["kum"])
        ust.pack(fill="x", pady=(0, 8))
        self.musteri_arama = ModernGiris(ust, width=34)
        self.musteri_arama.pack(side="left")
        self.musteri_arama.bind("<KeyRelease>", lambda _e: self._musteriler_yenile())
        self.sadece_oteldekiler = tk.BooleanVar(value=False)
        tk.Checkbutton(ust, text="Sadece şu an oteldekiler", variable=self.sadece_oteldekiler,
                       command=self._musteriler_yenile, font=FONTLAR["normal"], bg=RENKLER["kum"],
                       activebackground=RENKLER["kum"], fg=RENKLER["yazi"]).pack(side="left", padx=16)

        self.musteri_kolonlari = ("ad", "soyad", "telefon", "rez_no", "oda_no", "giris", "cikis", "durum")
        basliklar = ("Ad", "Soyad", "Telefon", "Rez No", "Oda", "Giriş", "Çıkış", "Durum")
        kutu = self.tablo_olustur(sayfa, self.musteri_kolonlari, basliklar,
                                  (110, 110, 115, 90, 60, 95, 95, 70), yukseklik=12)
        kutu.pack(fill="both", expand=True)
        self.musteri_tablosu = kutu.tablo
        for kolon, baslik in zip(self.musteri_kolonlari, basliklar):
            self.musteri_tablosu.heading(kolon, text=baslik, command=lambda k=kolon: self.musteri_sirala(k))
        self.musteri_ozet = tk.Label(sayfa, text="", font=FONTLAR["normal"], bg=RENKLER["kum"],
                                     fg=RENKLER["soluk_yazi"], anchor="w")
        self.musteri_ozet.pack(fill="x", pady=(8, 0))

    def musteri_sirala(self, kolon):
        """Aynı kolona ikinci tıklamada sıralama ters döner."""
        eski_kolon, ters = self.musteri_siralama
        self.musteri_siralama = (kolon, not ters if kolon == eski_kolon else False)
        self._musteriler_yenile()

    def _musteriler_yenile(self):
        aranan = self.musteri_arama.get().strip().casefold()
        bugun = date.today()
        satirlar = []
        for m in self.sistem.musterileri_getir():
            metin = f"{m['ad']} {m['soyad']} {m['telefon']} {m['rez_no']} {m['oda_no']}".casefold()
            if aranan and aranan not in metin:
                continue
            if self.sadece_oteldekiler.get() and m["durum"] != Rezervasyon.KONAKLIYOR:
                continue
            satirlar.append(m)
        kolon, ters = self.musteri_siralama
        satirlar.sort(key=lambda m: m[kolon] if not isinstance(m[kolon], str) else m[kolon].casefold(),
                      reverse=ters)
        self.tabloyu_temizle(self.musteri_tablosu)
        for sira, m in enumerate(satirlar):
            self.musteri_tablosu.insert(
                "", "end", tags=self.satir_etiketi(sira, ("iptal",) if m["durum"] == Rezervasyon.IPTAL else ()),
                values=(m["ad"], m["soyad"], m["telefon"], m["rez_no"], m["oda_no"], tarih_yaz(m["giris"]),
                        tarih_yaz(m["cikis"]), self.durum_yazisi(m["durum"])))
        farkli = len({m["telefon"] for m in satirlar})
        self.musteri_ozet.configure(text=f"Toplam {len(satirlar)} kayıt, {farkli} farklı müşteri (telefona göre)")

    # ================================================================ 6) YORUM VE ÖNERİLER
    def _yorumlar_sekmesi(self, sayfa):
        self.baslik(sayfa, "Yorum ve Öneriler",
                    "Müşterilerin Görüş ve Öneri sekmesinden gönderdiği mesajlar. En yeni en üstte.")
        izgara = tk.Frame(sayfa, bg=RENKLER["kum"])
        izgara.pack(fill="x")
        self.yorum_kartlari = {}
        kartlar = (("toplam", "TOPLAM MESAJ", RENKLER["deniz"]), ("yeni", "OKUNMAMIŞ", RENKLER["kirmizi"]),
                   ("ortalama_puan", "ORTALAMA PUAN", RENKLER["portakal_koyu"]),
                   ("dagilim", "YORUM · ÖNERİ · SORU · ŞİKAYET", RENKLER["lacivert"]))
        for sutun, (anahtar, yazi, renk) in enumerate(kartlar):
            kutu = self.kart(izgara, padx=14, pady=6)
            kutu.grid(row=0, column=sutun, sticky="nsew", padx=6, pady=(0, 6))
            tk.Label(kutu, text=yazi, font=FONTLAR["kucuk"], bg=RENKLER["kart"],
                     fg=RENKLER["soluk_yazi"], anchor="w").pack(fill="x")
            deger = tk.Label(kutu, text="-", font=(FONTLAR["baslik"][0], 16, "bold"), bg=RENKLER["kart"],
                             fg=renk, anchor="w")
            deger.pack(fill="x")
            self.yorum_kartlari[anahtar] = deger
            izgara.columnconfigure(sutun, weight=1)

        ust = tk.Frame(sayfa, bg=RENKLER["kum"])
        ust.pack(fill="x", pady=(2, 8))
        tk.Label(ust, text="Tür:", font=FONTLAR["kalin"], bg=RENKLER["kum"]).pack(side="left", padx=(6, 6))
        self.yorum_tur_filtresi = ModernSecici(ust, ("Tümü",) + YORUM_TURLERI, genislik=10,
                                               degisince=lambda _t: self._yorumlar_yenile())
        self.yorum_tur_filtresi.pack(side="left")
        self.yorum_arama = ModernGiris(ust, width=24)
        self.yorum_arama.pack(side="left", padx=(14, 0))
        self.yorum_arama.bind("<KeyRelease>", lambda _e: self._yorumlar_yenile())
        self.sadece_okunmamis = tk.BooleanVar(value=False)
        tk.Checkbutton(ust, text="Sadece okunmamışlar", variable=self.sadece_okunmamis,
                       command=self._yorumlar_yenile, font=FONTLAR["normal"], bg=RENKLER["kum"],
                       activebackground=RENKLER["kum"], fg=RENKLER["yazi"]).pack(side="left", padx=14)

        kutu = self.tablo_olustur(sayfa, ("no", "tarih", "ad", "tur", "puan", "durum", "mesaj"),
                                  ("No", "Tarih", "Ad", "Tür", "Puan", "Durum", "Mesaj"),
                                  (45, 90, 120, 75, 85, 80, 330), yukseklik=7)
        kutu.pack(fill="both", expand=True)
        self.yorum_tablosu = kutu.tablo
        self.yorum_tablosu.column("mesaj", anchor="w")
        self.yorum_tablosu.tag_configure("yeni", font=FONTLAR["kalin"])
        self.yorum_tablosu.bind("<<TreeviewSelect>>", lambda _e: self._yorum_detayini_goster())

        detay = self.kart(sayfa, padx=12, pady=8)
        detay.pack(fill="x", pady=(8, 0))
        self.yorum_detay_baslik = tk.Label(detay, text="Mesajın tamamını görmek için tablodan bir satır seçin.",
                                           font=FONTLAR["kalin"], bg=RENKLER["kart"], fg=RENKLER["yazi"],
                                           anchor="w")
        self.yorum_detay_baslik.pack(fill="x")
        self.yorum_detay_metin = tk.Text(detay, height=4, wrap="word", font=FONTLAR["normal"],
                                         bg=RENKLER["kart"], fg=RENKLER["yazi"], relief="flat", bd=0,
                                         highlightthickness=0)
        self.yorum_detay_metin.pack(fill="x", pady=(4, 6))
        self.yorum_detay_metin.configure(state="disabled")     # yönetici sadece okur, metni değiştiremez
        butonlar = tk.Frame(detay, bg=RENKLER["kart"])
        butonlar.pack(fill="x")
        self.okundu_btn = self.buton(butonlar, "OKUNDU İŞARETLE", self.yorum_okundu_degistir)
        self.okundu_btn.pack(side="left")
        self.buton(butonlar, "SİL", self.yorum_sil, renk=RENKLER["kirmizi"]).pack(side="left", padx=10)

    @staticmethod
    def yildiz_yaz(puan):
        return "★" * puan + "☆" * (5 - puan)

    def _yorumlar_yenile(self):
        secili = self.yorum_tablosu.selection()
        secili_no = self.yorum_tablosu.item(secili[0], "values")[0] if secili else None
        ozet = self.sistem.yorum_ozeti()
        self.yorum_kartlari["toplam"].configure(text=str(ozet["toplam"]))
        self.yorum_kartlari["yeni"].configure(text=str(ozet["yeni"]))
        self.yorum_kartlari["ortalama_puan"].configure(
            text=f"{ozet['ortalama_puan']:g} / 5" if ozet["toplam"] else "-")
        self.yorum_kartlari["dagilim"].configure(text="  ·  ".join(str(n) for n in ozet["tur_sayilari"].values()))
        # Menüde okunmamış sayısı görünsün: "Yorum ve Öneriler (3)"
        indeks = [ad for ad, _m in self.BOLUMLER].index("Yorum ve Öneriler")
        self.menu_butonlari[indeks].configure(
            text=f"Yorum ve Öneriler ({ozet['yeni']})" if ozet["yeni"] else "Yorum ve Öneriler")

        self.tabloyu_temizle(self.yorum_tablosu)
        yorumlar = self.sistem.yorumlari_getir(self.yorum_tur_filtresi.get(), self.sadece_okunmamis.get(),
                                               self.yorum_arama.get())
        for sira, y in enumerate(yorumlar):
            kisa = " ".join(y.metin.split())                       # alt satırlar tabloda tek satır olsun
            kisa = kisa if len(kisa) <= 60 else kisa[:57] + "..."
            satir = self.yorum_tablosu.insert(
                "", "end", tags=self.satir_etiketi(sira, ("yeni",) if y.yeni_mi else ()),
                values=(y.yorum_no, tarih_yaz(y.tarih), y.ad, y.tur, self.yildiz_yaz(y.puan),
                        "Yeni" if y.yeni_mi else "Okundu", kisa))
            if str(y.yorum_no) == str(secili_no):
                self.yorum_tablosu.selection_set(satir)
        if not self.yorum_tablosu.selection():
            self._yorum_detayini_goster()

    def _yorum_detayini_goster(self):
        secim = self.yorum_tablosu.selection()
        self.yorum_detay_metin.configure(state="normal")
        self.yorum_detay_metin.delete("1.0", tk.END)
        if not secim:
            self.yorum_detay_baslik.configure(text="Mesajın tamamını görmek için tablodan bir satır seçin.")
            self.okundu_btn.configure(text="OKUNDU İŞARETLE")
        else:
            yorum = self.islem_yap(self.sistem.yorum_bul, self.yorum_tablosu.item(secim[0], "values")[0])
            if yorum:
                self.yorum_detay_baslik.configure(
                    text=f"#{yorum.yorum_no}  ·  {yorum.tur}  ·  {yorum.ad}  ·  {tarih_yaz(yorum.tarih)}  ·  "
                         f"{self.yildiz_yaz(yorum.puan)}")
                self.yorum_detay_metin.insert("1.0", yorum.metin)
                self.okundu_btn.configure(text="OKUNDU İŞARETLE" if yorum.yeni_mi else "OKUNMADI YAP")
        self.yorum_detay_metin.configure(state="disabled")

    def yorum_okundu_degistir(self):
        no = self.secili_deger(self.yorum_tablosu, "Önce tablodan bir mesaj seçin.")
        if no is None:
            return
        yorum = self.islem_yap(self.sistem.yorum_bul, no)
        if yorum and self.islem_yap(self.sistem.yorum_okundu_yap, no, yorum.yeni_mi):
            self._yorumlar_yenile()
            self._ozet_yenile()
            self._yorum_detayini_goster()

    def yorum_sil(self):
        no = self.secili_deger(self.yorum_tablosu, "Önce tablodan bir mesaj seçin.")
        if no is None or not messagebox.askyesno("Mesajı sil", f"#{no} numaralı mesaj kalıcı olarak silinsin mi?"):
            return
        self.islem_yap(self.sistem.yorum_sil, no)
        self._yorumlar_yenile()
        self._ozet_yenile()

    # ================================================================ ŞİFRE DEĞİŞTİRME
    def sifre_degistir_penceresi(self):
        pencere = self._kucuk_pencere("Şifre Değiştir")
        icerik = tk.Frame(pencere, bg=RENKLER["beyaz"], padx=22, pady=18)
        icerik.pack()
        tk.Label(icerik, text="Yönetici şifresini değiştir", font=FONTLAR["alt_baslik"], bg=RENKLER["beyaz"],
                 fg=RENKLER["yazi"]).grid(row=0, column=0, columnspan=2, sticky="w", pady=(0, 10))
        kutular = []
        for satir, yazi in enumerate(("Mevcut şifre", "Yeni şifre", "Yeni şifre (tekrar)"), start=1):
            tk.Label(icerik, text=yazi, font=FONTLAR["kalin"], bg=RENKLER["beyaz"],
                     fg=RENKLER["yazi"]).grid(row=satir, column=0, sticky="w", pady=5, padx=(0, 12))
            kutu = ModernGiris(icerik, width=22, show="•")
            kutu.grid(row=satir, column=1, pady=5)
            kutular.append(kutu)
        tk.Label(icerik, text="En az 8 karakter, en az bir harf ve bir rakam, boşluksuz.", font=FONTLAR["kucuk"],
                 bg=RENKLER["beyaz"], fg=RENKLER["soluk_yazi"]).grid(row=4, column=0, columnspan=2, sticky="w")
        bilgi = tk.Label(icerik, text="", font=FONTLAR["normal"], bg=RENKLER["beyaz"], wraplength=330,
                         justify="left")
        bilgi.grid(row=5, column=0, columnspan=2, sticky="w", pady=(8, 0))

        def kaydet():
            try:
                self.sistem.sifre_degistir(*(k.get() for k in kutular))
            except OtelHatasi as hata:
                bilgi.configure(text=str(hata), fg=RENKLER["kirmizi"])
                return
            finally:
                for kutu in kutular:              # yazılan şifreler kutularda bekletilmez
                    kutu.delete(0, tk.END)
            messagebox.showinfo("Şifre değişti", "Yönetici şifresi güncellendi.", parent=pencere)
            pencere.destroy()

        self.buton(icerik, "KAYDET", kaydet).grid(row=6, column=1, sticky="e", pady=(12, 0))
        kutular[0].kutu.focus_set()

    # ================================================================ 7) DOLULUK
    def _doluluk_sekmesi(self, sayfa):
        self.baslik(sayfa, "Doluluk Durumu", "Bir tarih seçin: o gece hangi odalar dolu, kimler otelde?")
        ust = tk.Frame(sayfa, bg=RENKLER["kum"])
        ust.pack(fill="x", pady=(0, 8))
        self.buton(ust, "◀ ÖNCEKİ GÜN", lambda: self.gun_kaydir(-1), renk=RENKLER["deniz"]).pack(side="left")
        self.doluluk_tarih = ModernGiris(ust, width=12)
        self.doluluk_tarih.pack(side="left", padx=8)
        self.doluluk_tarih.insert(0, tarih_yaz(date.today()))
        self.doluluk_tarih.bind("<Return>", lambda _e: self._doluluk_yenile())
        self.buton(ust, "SONRAKİ GÜN ▶", lambda: self.gun_kaydir(1), renk=RENKLER["deniz"]).pack(side="left")
        self.buton(ust, "GÖSTER", self._doluluk_yenile).pack(side="left", padx=(14, 6))
        self.buton(ust, "BUGÜN", self.bugune_don, renk=RENKLER["soluk_yazi"],
                   hover_renk=RENKLER["yazi"]).pack(side="left")

        tablolar = tk.Frame(sayfa, bg=RENKLER["kum"])
        tablolar.pack(fill="both", expand=True)
        sol, sag = tk.Frame(tablolar, bg=RENKLER["kum"]), tk.Frame(tablolar, bg=RENKLER["kum"])
        sol.pack(side="left", fill="both", expand=True, padx=(0, 6))
        sag.pack(side="left", fill="both", expand=True, padx=(6, 0))
        self.dolu_baslik = tk.Label(sol, text="Dolu Odalar", font=FONTLAR["kalin"], bg=RENKLER["kum"],
                                    fg=RENKLER["kirmizi"], anchor="w")
        self.dolu_baslik.pack(fill="x")
        kutu = self.tablo_olustur(sol, ("oda", "tip", "musteri", "tel", "cikis"),
                                  ("Oda", "Tip", "Müşteri", "Telefon", "Çıkış"), (50, 95, 120, 100, 85))
        kutu.pack(fill="both", expand=True)
        self.dolu_tablo = kutu.tablo
        self.bos_baslik = tk.Label(sag, text="Boş Odalar", font=FONTLAR["kalin"], bg=RENKLER["kum"],
                                   fg=RENKLER["yesil"], anchor="w")
        self.bos_baslik.pack(fill="x")
        kutu = self.tablo_olustur(sag, ("oda", "tip", "kap", "fiyat"),
                                  ("Oda", "Tip", "Kapasite", "Fiyat"), (55, 110, 70, 90))
        kutu.pack(fill="both", expand=True)
        self.bos_tablo = kutu.tablo
        self.bakim_yazi = tk.Label(sag, text="", font=FONTLAR["kalin"], bg=RENKLER["kum"],
                                   fg=RENKLER["portakal_koyu"], anchor="w", justify="left", wraplength=400)
        self.bakim_yazi.pack(fill="x", pady=(6, 0))

        alt = self.kart(sayfa, padx=16, pady=10)
        alt.pack(fill="x", pady=(10, 0))
        self.doluluk_yazi = tk.Label(alt, text="", font=FONTLAR["alt_baslik"], bg=RENKLER["kart"], anchor="w")
        self.doluluk_yazi.pack(fill="x")
        self.doluluk_cubuk = ttk.Progressbar(alt, maximum=100, style="Yonetim.Horizontal.TProgressbar")
        self.doluluk_cubuk.pack(fill="x", pady=(6, 0))

    def gun_kaydir(self, fark):
        try:
            gun = tarih_coz(self.doluluk_tarih.get()) + timedelta(days=fark)
        except OtelHatasi as hata:
            hata_goster(hata)
            return
        self.doluluk_tarih.delete(0, tk.END)
        self.doluluk_tarih.insert(0, tarih_yaz(gun))
        self._doluluk_yenile()

    def bugune_don(self):
        self.doluluk_tarih.delete(0, tk.END)
        self.doluluk_tarih.insert(0, tarih_yaz(date.today()))
        self._doluluk_yenile()

    def _doluluk_yenile(self):
        sonuc = self.islem_yap(self.sistem.doluluk, self.doluluk_tarih.get())
        if sonuc is None:
            return
        self.tabloyu_temizle(self.dolu_tablo)
        self.tabloyu_temizle(self.bos_tablo)
        for sira, (oda, rez) in enumerate(sonuc["dolu"]):
            self.dolu_tablo.insert("", "end", tags=self.satir_etiketi(sira),
                                   values=(oda.oda_no, oda.tip, rez.musteri.tam_ad, rez.musteri.telefon,
                                           tarih_yaz(rez.cikis)))
        for sira, oda in enumerate(sonuc["bos"]):
            self.bos_tablo.insert("", "end", tags=self.satir_etiketi(sira),
                                  values=(oda.oda_no, oda.tip, oda.kapasite, self.para(oda.fiyat)))
        kullanilabilir = len(sonuc["dolu"]) + len(sonuc["bos"])
        self.dolu_baslik.configure(text=f"Dolu Odalar ({len(sonuc['dolu'])})")
        self.bos_baslik.configure(text=f"Boş Odalar ({len(sonuc['bos'])})")
        bakimdakiler = sonuc["bakimda"]
        self.bakim_yazi.configure(
            text=f"Bakımdaki odalar ({len(bakimdakiler)}): " + ", ".join(f"{o.oda_no} ({o.tip})" for o in bakimdakiler)
            if bakimdakiler else "")
        bakim = f" ({len(bakimdakiler)} oda bakımda)" if bakimdakiler else ""
        self.doluluk_yazi.configure(
            text=f"Kullanılabilir {kullanilabilir} odadan {len(sonuc['dolu'])} tanesi dolu{bakim}, "
                 f"doluluk oranı %{sonuc['oran']:g}",
            fg=RENKLER["kirmizi"] if sonuc["oran"] >= 80 else RENKLER["yazi"])
        self.doluluk_cubuk["value"] = sonuc["oran"]

    # ================================================================ 8) GELİR VE İSTATİSTİK
    def _gelir_sekmesi(self, sayfa):
        self.baslik(sayfa, "Gelir ve İstatistik", "İptal edilen rezervasyonlar gelire dahil edilmez.")
        izgara = tk.Frame(sayfa, bg=RENKLER["kum"])
        izgara.pack(fill="x")
        self.gelir_kartlari = {}
        kartlar = (("toplam_rezervasyon", "TOPLAM REZERVASYON"), ("aktif", "AKTİF"), ("iptal", "İPTAL"),
                   ("gelir", "TOPLAM GELİR"), ("en_cok_tercih_edilen_tip", "EN ÇOK TERCİH EDİLEN TİP"),
                   ("en_cok_rezervasyon_yapilan_oda", "EN ÇOK REZERVE EDİLEN ODA"))
        for sira, (anahtar, yazi) in enumerate(kartlar):
            kutu = self.kart(izgara, padx=14, pady=8)
            kutu.grid(row=sira // 3, column=sira % 3, sticky="nsew", padx=6, pady=6)
            tk.Label(kutu, text=yazi, font=FONTLAR["kucuk"], bg=RENKLER["kart"],
                     fg=RENKLER["soluk_yazi"], anchor="w").pack(fill="x")
            deger = tk.Label(kutu, text="-", font=(FONTLAR["baslik"][0], 18, "bold"), bg=RENKLER["kart"],
                             fg=RENKLER["deniz"], anchor="w")
            deger.pack(fill="x")
            self.gelir_kartlari[anahtar] = deger
        for sutun in range(3):
            izgara.columnconfigure(sutun, weight=1)

        tablolar = tk.Frame(sayfa, bg=RENKLER["kum"])
        tablolar.pack(fill="both", expand=True, pady=(8, 0))
        sol, sag = tk.Frame(tablolar, bg=RENKLER["kum"]), tk.Frame(tablolar, bg=RENKLER["kum"])
        sol.pack(side="left", fill="both", expand=True, padx=(6, 6))
        sag.pack(side="left", fill="both", expand=True, padx=(6, 6))
        tk.Label(sol, text="Oda tipine göre gelir", font=FONTLAR["kalin"], bg=RENKLER["kum"],
                 anchor="w").pack(fill="x")
        kutu = self.tablo_olustur(sol, ("tip", "gelir"), ("Oda Tipi", "Gelir"), (160, 140), yukseklik=6)
        kutu.pack(fill="both", expand=True)
        self.tip_gelir_tablosu = kutu.tablo
        tk.Label(sag, text="Aylık gelir (giriş ayına göre)", font=FONTLAR["kalin"], bg=RENKLER["kum"],
                 anchor="w").pack(fill="x")
        kutu = self.tablo_olustur(sag, ("ay", "gelir"), ("Ay", "Gelir"), (140, 160), yukseklik=6)
        kutu.pack(fill="both", expand=True)
        self.aylik_gelir_tablosu = kutu.tablo

    def _gelir_yenile(self):
        ist = self.sistem.istatistikler()
        for anahtar, etiket in self.gelir_kartlari.items():
            deger = ist[anahtar]
            etiket.configure(text=self.para(deger) if anahtar == "gelir" else str(deger))
        for tablo, sozluk in ((self.tip_gelir_tablosu, ist["tip_gelirleri"]),
                              (self.aylik_gelir_tablosu, ist["aylik_gelir"])):
            self.tabloyu_temizle(tablo)
            for sira, (ad, tutar) in enumerate(sozluk.items()):
                tablo.insert("", "end", tags=self.satir_etiketi(sira), values=(ad, self.para(tutar)))

    # ================================================================ 9) GRAFİK (ek özellik)
    def _grafik_sekmesi(self, sayfa):
        self.baslik(sayfa, "Doluluk Grafiği", "Ek özellik: Matplotlib ile önümüzdeki günlerin doluluk oranı.")
        if not MATPLOTLIB_VAR:
            tk.Label(sayfa, text="Grafik için Matplotlib gerekli:\n\npip install matplotlib",
                     font=FONTLAR["alt_baslik"], bg=RENKLER["kum"], fg=RENKLER["soluk_yazi"]).pack(expand=True)
            self.grafik_alani = None
            return
        ust = tk.Frame(sayfa, bg=RENKLER["kum"])
        ust.pack(fill="x", pady=(0, 6))
        self.grafik_gun = tk.IntVar(value=14)
        for gun in (7, 14, 30):
            tk.Radiobutton(ust, text=f"{gun} gün", variable=self.grafik_gun, value=gun,
                           command=self._grafik_yenile, font=FONTLAR["normal"], bg=RENKLER["kum"],
                           activebackground=RENKLER["kum"]).pack(side="left", padx=(0, 10))
        self.buton(ust, "YENİLE", self._grafik_yenile).pack(side="left", padx=10)
        self.grafik_alani = tk.Frame(sayfa, bg=RENKLER["beyaz"], highlightbackground=RENKLER["gri_kenar"],
                                     highlightthickness=1)
        self.grafik_alani.pack(fill="both", expand=True)

    def _grafik_yenile(self):
        """Eski grafikleri silip güncel verilerle yeniden çizer."""
        if not MATPLOTLIB_VAR or self.grafik_alani is None:
            return
        for tuval in self.grafik_tuvalleri:
            tuval.get_tk_widget().destroy()
        self.grafik_tuvalleri = [doluluk_grafigi_ciz(self.grafik_alani, self.sistem, self.grafik_gun.get())]

    # ================================================================ 10) İŞLEM KAYDI
    def _islem_kaydi_sekmesi(self, sayfa):
        self.baslik(sayfa, "İşlem Kaydı", "Kim, ne zaman, ne yaptı? Her değişiklik data/islem_kaydi.json dosyasına "
                                          "yazılır. Kayıtlar buradan silinemez.")
        ust = tk.Frame(sayfa, bg=RENKLER["kum"])
        ust.pack(fill="x", pady=(0, 8))
        self.islem_arama = ModernGiris(ust, width=34)
        self.islem_arama.pack(side="left")
        self.islem_arama.bind("<KeyRelease>", lambda _e: self._islem_kaydi_yenile())
        self.buton(ust, "YENİLE", self._islem_kaydi_yenile, renk=RENKLER["deniz"]).pack(side="left", padx=12)
        kutu = self.tablo_olustur(sayfa, ("zaman", "kullanici", "islem", "ayrinti"),
                                  ("Zaman", "Kullanıcı", "İşlem", "Ayrıntı"), (140, 90, 230, 360), yukseklik=16)
        kutu.pack(fill="both", expand=True)
        self.islem_tablosu = kutu.tablo
        self.islem_tablosu.column("islem", anchor="w")
        self.islem_tablosu.column("ayrinti", anchor="w")
        self.islem_tablosu.tag_configure("guvenlik", foreground=RENKLER["kirmizi"])
        self.islem_ozet = tk.Label(sayfa, text="", font=FONTLAR["normal"], bg=RENKLER["kum"],
                                   fg=RENKLER["soluk_yazi"], anchor="w")
        self.islem_ozet.pack(fill="x", pady=(8, 0))

    def _islem_kaydi_yenile(self):
        kayitlar = self.sistem.islem_kayitlari(self.islem_arama.get())
        self.tabloyu_temizle(self.islem_tablosu)
        for sira, k in enumerate(kayitlar[:500]):          # ekranda en yeni 500 kayıt
            guvenlik = "giriş" in k["islem"].lower() and ("hatalı" in k["islem"].lower()
                                                           or "kilit" in k["islem"].lower())
            self.islem_tablosu.insert("", "end", tags=self.satir_etiketi(sira, ("guvenlik",) if guvenlik else ()),
                                      values=(k["zaman"], k["kullanici"], k["islem"], k["ayrinti"]))
        self.islem_ozet.configure(text=f"{len(kayitlar)} kayıt  ·  kırmızı satırlar hatalı/kilitli giriş denemeleri")
