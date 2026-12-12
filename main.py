"""Programı başlatan dosya: python main.py"""
from tkinter import messagebox

from arayuz_ana import AnaEkran, Uygulama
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


def main():
    try:
        sistem = OtelSistemi()
    except OtelHatasi as e:
        messagebox.showerror("Veri hatası", str(e))
        return
    app = Uygulama(sistem)
    app.sayfa_ekle("ana", AnaEkran)
    for ad, sinif in (("musteri", MusteriPaneli), ("admin_giris", AdminGiris), ("admin", AdminPaneli)):
        if sinif:
            app.sayfa_ekle(ad, sinif)
    app.goster("ana")
    app.mainloop()


if __name__ == "__main__":
    main()
