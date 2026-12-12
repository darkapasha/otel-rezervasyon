"""Programı başlatan dosya: python main.py"""
import tkinter as tk
import traceback
from tkinter import messagebox

from arayuz_ana import AnaEkran, Uygulama, hata_goster
from hatalar import OtelHatasi
from sistem import OtelSistemi

# Paneller henüz yazılmadıysa ana ekran yine açılır (ilk günler için)
try:
    from arayuz_musteri import MusteriPaneli
except ImportError:
    MusteriPaneli = None
try:
    from arayuz_admin import AdminGiris, AdminPaneli
except ImportError:
    AdminGiris = AdminPaneli = None


def beklenmeyen_hata(tur, hata, iz):
    """Bir butonda yakalanmamış hata kalırsa program kapanmaz: konsola ayrıntı, ekrana mesaj."""
    traceback.print_exception(tur, hata, iz)
    hata_goster(hata)


def main():
    try:
        sistem = OtelSistemi()
    except OtelHatasi as e:
        gizli = tk.Tk()             # boş ana pencere görünmesin, sadece hata kutusu çıksın
        gizli.withdraw()
        messagebox.showerror("Veri hatası", str(e))
        gizli.destroy()
        return
    app = Uygulama(sistem)
    app.report_callback_exception = beklenmeyen_hata
    app.sayfa_ekle("ana", AnaEkran)
    for ad, sinif in (("musteri", MusteriPaneli), ("admin_giris", AdminGiris), ("admin", AdminPaneli)):
        if sinif:
            app.sayfa_ekle(ad, sinif)
    app.goster("ana")
    app.mainloop()


if __name__ == "__main__":
    main()
