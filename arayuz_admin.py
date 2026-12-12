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
