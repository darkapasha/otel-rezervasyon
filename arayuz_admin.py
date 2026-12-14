# Kıvrımlı organik dalgalı modern yönetici giriş ekranı (AdminGiris) ve yönetici paneli (AdminPaneli).
from pathlib import Path
import tkinter as tk
from tkinter import ttk

from arayuz_ana import BasePanel
from stil import FONTLAR, OTEL_ADI, RENKLER, InlineHataKarti, ModernGiris, dalga_gorsel_yolu

GORSEL_KLASORU = Path(__file__).resolve().parent / "gorseller"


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
        if self.sistem.admin_giris(self.kullanici.get(), self.sifre.get()):
            self.uygulama.goster("admin", yon="sol")
        else:
            self.giris_hata.goster(
                "Kullanıcı adı ya da şifre hatalı. Lütfen bilgilerinizi kontrol edip tekrar deneyin.",
                baslik="Oturum Açılamadı",
            )


class AdminPaneli(BasePanel):
    def __init__(self, uygulama, sistem):
        super().__init__(uygulama, sistem)
        ust = tk.Frame(self, bg=RENKLER["lacivert"])
        ust.pack(fill="x")
        tk.Label(ust, text="Yönetim", font=FONTLAR["alt_baslik"], bg=RENKLER["lacivert"],
                 fg=RENKLER["beyaz"]).pack(side="left", padx=12, pady=8)
        self.buton(ust, "Çıkış", lambda: uygulama.goster("ana", yon="sag")).pack(side="right", padx=8, pady=6)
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
