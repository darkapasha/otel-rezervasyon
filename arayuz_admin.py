# Yönetici giriş ekranı (AdminGiris) ve yönetici paneli (AdminPaneli) bu dosyada yer alır.
import tkinter as tk
from tkinter import ttk

from arayuz_ana import BasePanel, hata_goster
from stil import FONTLAR, OTEL_ADI, RENKLER, ModernGiris


class AdminGiris(BasePanel):
    """Referans tasarıma uygun, ortalı pastel-krem kartlı modern yönetici oturum açma ekranı."""

    def __init__(self, uygulama, sistem):
        super().__init__(uygulama, sistem)
        self._sifre_gorunur = False  # Şifreyi göster/gizle düğmesi için durum değişkeni

        # Üstte diğer ekranlarla uyumlu başlık şeridi ve sağda ANA SAYFA butonu
        self.ust_bar("YÖNETİCİ GİRİŞİ", RENKLER["lacivert"])

        # Kartı pencerenin dikey ve yatay tam ortasına yerleştiren beyaz kapsayıcı alan
        merkez = tk.Frame(self, bg=RENKLER["kum"])
        merkez.pack(fill="both", expand=True)

        # Ortalı, ince pastel çerçeveli modern giriş kartı
        kart = tk.Frame(
            merkez,
            bg=RENKLER["kart"],
            highlightbackground=RENKLER["gri_kenar"],
            highlightthickness=1,
            width=450,
        )
        kart.place(relx=0.5, rely=0.47, anchor="center")

        # Kartın üstünde referans görseldeki gibi zarif pastel-krem vurgu şeridi
        tk.Frame(kart, bg=RENKLER["kum_koyu"], height=8).pack(fill="x")

        # Kartın içindeki başlık, giriş kutuları ve buton alanı
        icerik = tk.Frame(kart, bg=RENKLER["kart"], padx=38, pady=30)
        icerik.pack(fill="both", expand=True)

        # Referans görseldeki modern geometrik "OTURUM AÇIN" başlığı
        tk.Label(
            icerik,
            text="OTURUM AÇIN",
            font=FONTLAR["buyuk_sayi"],
            bg=RENKLER["kart"],
            fg=RENKLER["yazi"],
        ).pack(pady=(0, 4))

        tk.Label(
            icerik,
            text=f"{OTEL_ADI} yönetim paneline erişmek için bilgilerinizi girin.",
            font=FONTLAR["kucuk"],
            bg=RENKLER["kart"],
            fg=RENKLER["soluk_yazi"],
        ).pack(pady=(0, 22))

        # --- Kullanıcı Adı Alanı ---
        tk.Label(
            icerik,
            text="KULLANICI ADI",
            font=FONTLAR["kucuk"],
            bg=RENKLER["kart"],
            fg=RENKLER["soluk_yazi"],
        ).pack(anchor="w", pady=(0, 5))

        self.kullanici = ModernGiris(icerik, width=32)
        self.kullanici.pack(fill="x", pady=(0, 16))
        self.kullanici.bind("<Return>", lambda _e: self.giris_yap())

        # --- Şifre Alanı (Sağda Göster/Gizle bağlantısı ile) ---
        sifre_ust = tk.Frame(icerik, bg=RENKLER["kart"])
        sifre_ust.pack(fill="x", pady=(0, 5))

        tk.Label(
            sifre_ust,
            text="ŞİFRE",
            font=FONTLAR["kucuk"],
            bg=RENKLER["kart"],
            fg=RENKLER["soluk_yazi"],
        ).pack(side="left")

        self.sifre_goster_etiket = tk.Label(
            sifre_ust,
            text="Göster",
            font=FONTLAR["kucuk"],
            bg=RENKLER["kart"],
            fg=RENKLER["deniz"],
            cursor="hand2",
        )
        self.sifre_goster_etiket.pack(side="right")
        self.sifre_goster_etiket.bind("<Button-1>", self._sifre_gorunurluk_degistir)

        self.sifre = ModernGiris(icerik, width=32, show="•")
        self.sifre.pack(fill="x", pady=(0, 24))
        self.sifre.bind("<Return>", lambda _e: self.giris_yap())

        # --- Tam Genişlikte Belirgin Giriş Yap Butonu ---
        giris_btn = self.buton(
            icerik,
            "GİRİŞ YAP",
            self.giris_yap,
            renk=RENKLER["portakal"],
            hover_renk=RENKLER["portakal_koyu"],
        )
        giris_btn.configure(font=FONTLAR["alt_baslik"], pady=11)
        giris_btn.pack(fill="x")

        # Kartın en altında bilgilendirici sade not
        tk.Label(
            icerik,
            text="Sadece yetkili otel personeli giriş yapabilir.",
            font=FONTLAR["kucuk"],
            bg=RENKLER["kart"],
            fg=RENKLER["soluk_yazi"],
        ).pack(pady=(16, 0))

    def _sifre_gorunurluk_degistir(self, _olay=None):
        """Şifre kutusundaki karakterleri gizli (•) veya açık metin olarak değiştirir."""
        self._sifre_gorunur = not self._sifre_gorunur
        self.sifre.kutu.configure(show="" if self._sifre_gorunur else "•")
        self.sifre_goster_etiket.configure(text="Gizle" if self._sifre_gorunur else "Göster")

    def yenile(self):
        """Giriş ekranı her açıldığında kutuları temizler ve imleci kullanıcı adına odaklar."""
        self.kullanici.delete(0, tk.END)
        self.sifre.delete(0, tk.END)
        self._sifre_gorunur = False
        self.sifre.kutu.configure(show="•")
        self.sifre_goster_etiket.configure(text="Göster")
        self.kullanici.kutu.focus_set()

    def giris_yap(self):
        """Kullanıcı adı ve şifreyi sistem üzerinden doğrular; doğruysa yönetici paneline geçer."""
        if self.sistem.admin_giris(self.kullanici.get(), self.sifre.get()):
            self.uygulama.goster("admin", yon="sol")
        else:
            hata_goster(ValueError("Kullanıcı adı ya da şifre hatalı."))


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
