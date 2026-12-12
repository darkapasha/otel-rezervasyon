"""Ana pencere, sayfa geçişi, ortak panel sınıfı ve ana giriş ekranı (sahibi: Yiğit)."""
import tkinter as tk
from tkinter import messagebox

from hatalar import OtelHatasi
from stil import FONTLAR, OTEL_ADI, RENKLER


def hata_goster(hata):
    """Tüm ekranlar hatayı bununla gösterir. Bizim hatalarımız uyarı, beklenmeyenler hata penceresi."""
    if isinstance(hata, OtelHatasi):
        messagebox.showwarning("Uyarı", str(hata))
    else:
        messagebox.showerror("Beklenmeyen hata", f"Bir şeyler ters gitti:\n{hata}")


class BasePanel(tk.Frame):
    """Tüm sayfaların atası. Her alt sınıf yenile() metodunu override eder."""

    def __init__(self, uygulama, sistem):
        super().__init__(uygulama, bg=RENKLER["kum"])
        self.uygulama = uygulama
        self.sistem = sistem

    def yenile(self):
        """Sayfa her gösterildiğinde çağrılır; tabloları güncel veriyle doldurur."""
        raise NotImplementedError

    def buton(self, ebeveyn, yazi, komut):
        return tk.Button(ebeveyn, text=yazi, command=komut, bg=RENKLER["portakal"], fg=RENKLER["beyaz"],
                         font=FONTLAR["normal"], relief="flat", padx=14, pady=6, cursor="hand2")


class AnaEkran(BasePanel):
    def __init__(self, uygulama, sistem):
        super().__init__(uygulama, sistem)
        tk.Label(self, text=OTEL_ADI, font=FONTLAR["baslik"], bg=RENKLER["kum"],
                 fg=RENKLER["deniz"]).pack(pady=(60, 4))
        tk.Label(self, text="Antalya", font=FONTLAR["alt_baslik"], bg=RENKLER["kum"],
                 fg=RENKLER["portakal"]).pack(pady=(0, 30))
        self.buton(self, "Müşteri Paneli", lambda: uygulama.goster("musteri")).pack(pady=6)
        self.buton(self, "Yönetici Girişi", lambda: uygulama.goster("admin_giris")).pack(pady=6)

    def yenile(self):
        pass


class Uygulama(tk.Tk):
    """Tek pencere; sayfalar Frame olarak üst üste durur, goster() istenen sayfayı öne alır."""

    def __init__(self, sistem):
        super().__init__()
        self.title(OTEL_ADI)
        self.geometry("1000x650")
        self.configure(bg=RENKLER["kum"])
        self.sistem = sistem
        self.sayfalar = {}

    def sayfa_ekle(self, ad, sinif):
        sayfa = sinif(self, self.sistem)
        sayfa.place(relx=0, rely=0, relwidth=1, relheight=1)
        self.sayfalar[ad] = sayfa

    def goster(self, ad):
        sayfa = self.sayfalar[ad]
        try:
            sayfa.yenile()
        except Exception as e:      # sayfa yenilenemese bile program kapanmaz
            hata_goster(e)
        sayfa.tkraise()
