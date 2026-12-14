"""Arayüzsüz hızlı test: python test_sistem.py

Tüm iş mantığını (rezervasyon, çakışma, kapasite, hatalı girişler, iptal, güncelleme, admin, doluluk,
istatistik, dosyaya kaydetme) saniyeler içinde dener. Geçici bir klasörde çalışır, gerçek data/
klasörüne dokunmaz. Çıktıdaki tablo rapordaki "Test senaryoları" bölümüne (Beklenen / Gerçekleşen)
doğrudan aktarılabilir.
"""
import tempfile
from datetime import date, timedelta

from hatalar import (CakismaHatasi, GecersizGirisHatasi, KapasiteHatasi, KayitBulunamadiHatasi,
                     OtelHatasi, TarihHatasi)
from sistem import OtelSistemi
from veri import JsonDeposu

KLASOR = tempfile.mkdtemp()                     # gerçek data/ klasörüne dokunmaz
sistem = OtelSistemi(JsonDeposu(KLASOR))
BASARILI = "BAŞARILI"
sonuclar = []                                   # (no, test, beklenen, gerçekleşen, geçti_mi)


def gun(n):
    """Bugünden n gün sonrası, GG.AA.YYYY metni olarak."""
    return (date.today() + timedelta(days=n)).strftime("%d.%m.%Y")


def dene(aciklama, beklenen, fonksiyon, *args):
    """fonksiyon(*args) çağrılır; sonuç beklenen ile (BASARILI ya da bir hata sınıfı) karşılaştırılır."""
    try:
        sonuc = fonksiyon(*args)
        gerceklesen, ayrinti = BASARILI, sonuc
    except OtelHatasi as e:
        gerceklesen, ayrinti = type(e).__name__, e
    beklenen_ad = beklenen if beklenen == BASARILI else beklenen.__name__
    gecti = gerceklesen == beklenen_ad or (beklenen != BASARILI and gerceklesen != BASARILI
                                          and isinstance(ayrinti, beklenen))
    sonuclar.append((len(sonuclar) + 1, aciklama, beklenen_ad, gerceklesen, gecti))
    print(f"{'✓' if gecti else '✗'} {len(sonuclar):2}. {aciklama:<42} -> {ayrinti}")
    return sonuc if gerceklesen == BASARILI else None


def kontrol(aciklama, kosul, ayrinti=""):
    """Bir değeri elle kontrol eden testler için (ör. ücret, doluluk yüzdesi)."""
    sonuclar.append((len(sonuclar) + 1, aciklama, "Doğru", "Doğru" if kosul else "Yanlış", kosul))
    print(f"{'✓' if kosul else '✗'} {len(sonuclar):2}. {aciklama:<42} -> {ayrinti}")


print("=== Rezervasyon ve tarih çakışması ===")
dene("Başarılı rezervasyon (oda 104, 10-15)", BASARILI,
     sistem.rezervasyon_olustur, "Ayşe", "Yılmaz", "05551234567", 104, gun(10), gun(15), 2)
dene("Çakışan tarih (12-17)", CakismaHatasi,
     sistem.rezervasyon_olustur, "Ali", "Kaya", "05551112233", 104, gun(12), gun(17), 2)
dene("İçinde kalan tarih (11-13)", CakismaHatasi,
     sistem.rezervasyon_olustur, "Ali", "Kaya", "05551112233", 104, gun(11), gun(13), 2)
dene("Kapsayan tarih (8-20)", CakismaHatasi,
     sistem.rezervasyon_olustur, "Ali", "Kaya", "05551112233", 104, gun(8), gun(20), 2)
dene("Çıkış günü giriş (15-18)", BASARILI,
     sistem.rezervasyon_olustur, "Ali", "Kaya", "05551112233", 104, gun(15), gun(18), 2)
dene("Giriş günü çıkış (5-10)", BASARILI,
     sistem.rezervasyon_olustur, "Zeynep", "Demir", "05321234567", 104, gun(5), gun(10), 1)
dene("Başka oda aynı tarih (105, 12-17)", BASARILI,
     sistem.rezervasyon_olustur, "Mehmet", "Öztürk", "05441234567", 105, gun(12), gun(17), 2)

print("\n=== Hatalı girişler ===")
dene("Kapasite aşımı (tek kişilik, 3 kişi)", KapasiteHatasi,
     sistem.rezervasyon_olustur, "Ali", "Kaya", "05551112233", 101, gun(1), gun(2), 3)
dene("Kişi yerine metin (\"iki\")", GecersizGirisHatasi,
     sistem.rezervasyon_olustur, "Ali", "Kaya", "05551112233", 101, gun(1), gun(2), "iki")
dene("Negatif kişi (-1)", GecersizGirisHatasi,
     sistem.rezervasyon_olustur, "Ali", "Kaya", "05551112233", 101, gun(1), gun(2), -1)
dene("Sıfır kişi", GecersizGirisHatasi,
     sistem.rezervasyon_olustur, "Ali", "Kaya", "05551112233", 101, gun(1), gun(2), 0)
dene("Olmayan tarih (31.02.2027)", TarihHatasi,
     sistem.rezervasyon_olustur, "Ali", "Kaya", "05551112233", 101, "31.02.2027", gun(2), 1)
dene("Tarih yerine metin (\"yarın\")", TarihHatasi,
     sistem.rezervasyon_olustur, "Ali", "Kaya", "05551112233", 101, "yarın", gun(2), 1)
dene("Çıkış girişten önce", TarihHatasi,
     sistem.rezervasyon_olustur, "Ali", "Kaya", "05551112233", 101, gun(3), gun(2), 1)
dene("Aynı gün giriş-çıkış", TarihHatasi,
     sistem.rezervasyon_olustur, "Ali", "Kaya", "05551112233", 101, gun(3), gun(3), 1)
dene("Geçmiş tarih", TarihHatasi,
     sistem.rezervasyon_olustur, "Ali", "Kaya", "05551112233", 101, gun(-3), gun(-1), 1)
dene("Boş ad", GecersizGirisHatasi,
     sistem.rezervasyon_olustur, "  ", "Kaya", "05551112233", 101, gun(1), gun(2), 1)
dene("Rakam içeren ad", GecersizGirisHatasi,
     sistem.rezervasyon_olustur, "Ali2", "Kaya", "05551112233", 101, gun(1), gun(2), 1)
dene("Telefon 10 hane", GecersizGirisHatasi,
     sistem.rezervasyon_olustur, "Ali", "Kaya", "0555111223", 101, gun(1), gun(2), 1)
dene("Harf içeren telefon", GecersizGirisHatasi,
     sistem.rezervasyon_olustur, "Ali", "Kaya", "0555ABC2233", 101, gun(1), gun(2), 1)
dene("Olmayan oda numarası (999)", KayitBulunamadiHatasi,
     sistem.rezervasyon_olustur, "Ali", "Kaya", "05551112233", 999, gun(1), gun(2), 1)
dene("Oda numarası yerine metin", GecersizGirisHatasi, sistem.oda_bul, "abc")
dene("Olmayan rezervasyon (ANT-9999)", KayitBulunamadiHatasi, sistem.rezervasyon_bul, "ANT-9999")
dene("Boş rezervasyon numarası", GecersizGirisHatasi, sistem.rezervasyon_bul, "")
dene("Küçük harfle sorgu (ant-1001)", BASARILI, sistem.rezervasyon_bul, " ant-1001 ")
dene("Sadece numara ile sorgu (1001)", BASARILI, sistem.rezervasyon_bul, "1001")

print("\n=== Uygun oda arama ===")
uygun = dene("Uygun odalar (12-17, 2 kişi)", BASARILI, sistem.uygun_odalari_bul, gun(12), gun(17), 2)
kontrol("104 ve 105 dolu, listede yok", uygun is not None and
        not {104, 105} & {o.oda_no for o in uygun}, [o.oda_no for o in uygun or []])
kontrol("Tek kişilik odalar 2 kişiye çıkmıyor", uygun is not None and
        all(o.kapasite >= 2 for o in uygun))
suitler = dene("Tip filtresi (Suit)", BASARILI, sistem.uygun_odalari_bul, gun(12), gun(17), 2, "Suit")
kontrol("Filtrede sadece suit var", suitler is not None and {o.tip for o in suitler} == {"Suit"},
        [o.oda_no for o in suitler or []])

print("\n=== Ücret ve 7+ gece indirimi ===")
ucret = dene("6 gece (indirim yok)", BASARILI, sistem.ucret_hesapla, 101, gun(1), gun(7))
kontrol("6 gece = 9000 TL, indirim 0", ucret == (6, 9000.0, 0, 9000.0), ucret)
ucret = dene("7 gece (%10 indirim)", BASARILI, sistem.ucret_hesapla, 101, gun(1), gun(8))
kontrol("7 gece = 10500 - 1050 = 9450 TL", ucret == (7, 10500.0, 1050.0, 9450.0), ucret)
rez = dene("7 gecelik rezervasyon", BASARILI,
           sistem.rezervasyon_olustur, "Elif", "Şahin", "05061234567", 1905, gun(20), gun(27), 3)
kontrol("Rezervasyon tutarına indirim yansıdı", rez is not None and rez.toplam == 7 * 6500 * 0.9,
        rez and rez.toplam)

print("\n=== İptal ===")
dene("İptal (ANT-1001)", BASARILI, sistem.rezervasyon_iptal, "ANT-1001")
dene("Aynı rezervasyonu tekrar iptal", GecersizGirisHatasi, sistem.rezervasyon_iptal, "ANT-1001")
dene("İptalden sonra aynı tarihler boş", BASARILI,
     sistem.rezervasyon_olustur, "Can", "Arslan", "05051234567", 104, gun(10), gun(15), 2)

print("\n=== Admin: rezervasyon güncelleme ===")
dene("Tarihi dolu aralığa çekme (ANT-1002)", CakismaHatasi,
     sistem.rezervasyon_guncelle, "ANT-1002", 104, gun(12), gun(16), 2)
dene("Kendi tarihinde kısaltma (haric_rez_no)", BASARILI,
     sistem.rezervasyon_guncelle, "ANT-1002", 104, gun(15), gun(17), 2)
dene("Başka boş odaya taşıma", BASARILI,
     sistem.rezervasyon_guncelle, "ANT-1002", 106, gun(15), gun(17), 2)
dene("Güncellemede kapasite aşımı", KapasiteHatasi,
     sistem.rezervasyon_guncelle, "ANT-1002", 102, gun(15), gun(17), 2)
dene("İptal edilmiş rezervasyonu güncelleme", GecersizGirisHatasi,
     sistem.rezervasyon_guncelle, "ANT-1001", 104, gun(30), gun(31), 2)

print("\n=== Admin: oda yönetimi ===")
dene("Yeni oda ekleme (302)", BASARILI, sistem.oda_ekle, 302, "Suit", 4, 7000)
dene("Aynı numaralı oda", GecersizGirisHatasi, sistem.oda_ekle, 104, "Suit", 2, 5000)
dene("Geçersiz oda tipi", GecersizGirisHatasi, sistem.oda_ekle, 303, "Kral Dairesi", 2, 5000)
dene("Negatif fiyat", GecersizGirisHatasi, sistem.oda_ekle, 303, "Suit", 2, -100)
dene("Fiyat yerine metin", GecersizGirisHatasi, sistem.oda_ekle, 303, "Suit", 2, "pahalı")
dene("Fiyat güncelleme (101 -> 1750)", BASARILI, sistem.oda_guncelle, 101, "Tek Kişilik", 1, 1750)
dene("Kapasiteyi rezervasyonun altına düşürme", KapasiteHatasi,
     sistem.oda_guncelle, 1905, "Suit", 2, 6500)
dene("Aktif rezervasyonlu odayı silme (104)", GecersizGirisHatasi, sistem.oda_sil, 104)
dene("Boş odayı silme (302)", BASARILI, sistem.oda_sil, 302)
dene("Olmayan odayı silme (302)", KayitBulunamadiHatasi, sistem.oda_sil, 302)

print("\n=== Admin: giriş, arama, doluluk, istatistik ===")
kontrol("Doğru admin bilgisi kabul", sistem.admin_giris("admin", "antalya07"))
kontrol("Yanlış şifre reddedildi", not sistem.admin_giris("admin", "1234"))
kontrol("Yanlış kullanıcı reddedildi", not sistem.admin_giris("root", "antalya07"))
bulunan = sistem.rezervasyon_ara("yılmaz")
kontrol("Ada göre arama", [r.rez_no for r in bulunan] == ["ANT-1001"], [r.rez_no for r in bulunan])
bulunan = sistem.rezervasyon_ara("0544")
kontrol("Telefona göre arama", [r.rez_no for r in bulunan] == ["ANT-1004"], [r.rez_no for r in bulunan])
doluluk = dene("Doluluk (12. gün)", BASARILI, sistem.doluluk, gun(12))
kontrol("12 odadan 2'si dolu = %16.7", doluluk is not None and doluluk["oran"] == 16.7 and
        len(doluluk["dolu"]) == 2, doluluk and doluluk["oran"])
dene("Doluluk, hatalı tarih", TarihHatasi, sistem.doluluk, "32.13.2026")
ornek = next(r for r in sistem.rezervasyonlar if r.aktif_mi)
hareket = dene("Günlük giriş/çıkış listesi", BASARILI, sistem.gunluk_hareketler, ornek.giris)
kontrol("Giriş günü rezervasyon 'girenler'de", hareket is not None and ornek in hareket["girisler"],
        hareket and [r.rez_no for r in hareket["girisler"]])
hareket = sistem.gunluk_hareketler(ornek.cikis)
kontrol("Çıkış günü rezervasyon 'çıkanlar'da", ornek in hareket["cikislar"],
        [r.rez_no for r in hareket["cikislar"]])
ist = dene("İstatistikler", BASARILI, sistem.istatistikler)
if ist:
    gelir = sum(r.toplam for r in sistem.rezervasyonlar if r.aktif_mi)
    kontrol("İptal gelire girmiyor", ist["gelir"] == gelir and ist["iptal"] == 1,
            f"gelir={ist['gelir']:.0f}, aktif={ist['aktif']}, iptal={ist['iptal']}")
    kontrol("Tip gelirleri toplamı = toplam gelir", sum(ist["tip_gelirleri"].values()) == gelir,
            ist["tip_gelirleri"])

print("\n=== Dosyaya kaydetme ===")
yeniden = OtelSistemi(JsonDeposu(KLASOR))      # program kapatılıp açılmış gibi
kontrol("Rezervasyonlar dosyadan geri okundu", len(yeniden.rezervasyonlar) == len(sistem.rezervasyonlar),
        len(yeniden.rezervasyonlar))
kontrol("Güncel fiyat dosyada (101 = 1750)", yeniden.oda_bul(101).fiyat == 1750)
kontrol("İptal durumu dosyada", not yeniden.rezervasyon_bul("ANT-1001").aktif_mi)
kontrol("Yeni numara kaldığı yerden devam", yeniden._yeni_rez_no() == "ANT-1007",
        yeniden._yeni_rez_no())

# ------------------------------------------------------------ rapor tablosu
print("\n| No | Test | Beklenen | Gerçekleşen | Sonuç |")
print("| --- | --- | --- | --- | --- |")
for no, test, beklenen, gerceklesen, gecti in sonuclar:
    print(f"| {no} | {test} | {beklenen} | {gerceklesen} | {'Geçti' if gecti else 'KALDI'} |")

kalan = [s for s in sonuclar if not s[4]]
print(f"\n{len(sonuclar) - len(kalan)}/{len(sonuclar)} test geçti.")
if kalan:
    raise SystemExit(1)
