# test_sistem.py
import tempfile
from datetime import date, timedelta

from hatalar import OtelHatasi
from sistem import OtelSistemi
from veri import JsonDeposu

sistem = OtelSistemi(JsonDeposu(tempfile.mkdtemp()))   # gerçek data/ klasörüne dokunmaz
gun = lambda n: (date.today() + timedelta(days=n)).strftime("%d.%m.%Y")


def dene(aciklama, fonksiyon, *args):
    try:
        sonuc = fonksiyon(*args)
        print("BAŞARILI   ", aciklama, "->", sonuc)
    except OtelHatasi as e:
        print("REDDEDİLDİ ", aciklama, "->", type(e).__name__, ":", e)


dene("İlk rezervasyon", sistem.rezervasyon_olustur, "Ayşe", "Yılmaz", "05551234567", 104, gun(10), gun(15), 2)
dene("Çakışan tarih", sistem.rezervasyon_olustur, "Ali", "Kaya", "05551112233", 104, gun(12), gun(17), 2)
dene("Çıkış günü giriş", sistem.rezervasyon_olustur, "Ali", "Kaya", "05551112233", 104, gun(15), gun(18), 2)
dene("Kapasite aşımı", sistem.rezervasyon_olustur, "Ali", "Kaya", "05551112233", 101, gun(1), gun(2), 3)
dene("Kişi yerine metin", sistem.rezervasyon_olustur, "Ali", "Kaya", "05551112233", 101, gun(1), gun(2), "iki")
dene("Negatif kişi", sistem.rezervasyon_olustur, "Ali", "Kaya", "05551112233", 101, gun(1), gun(2), -1)
dene("Olmayan tarih", sistem.rezervasyon_olustur, "Ali", "Kaya", "05551112233", 101, "31.02.2027", gun(2), 1)
dene("Çıkış girişten önce", sistem.rezervasyon_olustur, "Ali", "Kaya", "05551112233", 101, gun(3), gun(2), 1)
dene("Olmayan rezervasyon", sistem.rezervasyon_bul, "ANT-9999")
dene("Aynı numaralı oda", sistem.oda_ekle, 104, "Suit", 2, 5000)
dene("Aktif rezervasyonlu odayı silme", sistem.oda_sil, 104)
dene("7 gece indirimi", sistem.ucret_hesapla, 101, gun(1), gun(8))
dene("İptal", sistem.rezervasyon_iptal, "ANT-1001")
dene("İstatistik", sistem.istatistikler)
