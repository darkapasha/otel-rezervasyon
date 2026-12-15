"""Arayüzsüz hızlı test: python test_sistem.py

Tüm iş mantığını (rezervasyon, çakışma, kapasite, hatalı girişler, iptal, güncelleme, admin, doluluk,
istatistik, sezon fiyatı, ekstra hizmetler, check-in/out, bakım, takvim, fiş, işlem kaydı, yorum/öneri
kutusu, güvenlik, dosyaya kaydetme) saniyeler içinde dener. Geçici bir klasörde çalışır, gerçek data/
klasörüne dokunmaz. Çıktıdaki tablo rapordaki "Test senaryoları" bölümüne (Beklenen / Gerçekleşen)
doğrudan aktarılabilir.
"""
import tempfile
from datetime import date, timedelta

import json
import os

from hatalar import (CakismaHatasi, GecersizGirisHatasi, GirisKilitliHatasi, KapasiteHatasi,
                     KayitBulunamadiHatasi, OtelHatasi, TarihHatasi, VeriHatasi)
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

print("\n=== Konaklama süresi ve ileri tarih sınırı ===")
dene("3 milyon gecelik rezervasyon", TarihHatasi, sistem.ucret_hesapla, 101, gun(1), "01.01.9999")
dene("Uzun konaklama (45 gece) kabul", BASARILI, sistem.ucret_hesapla, 103, gun(100), gun(145))
dene("Çıkış 2 yıldan ileri", TarihHatasi, sistem.ucret_hesapla, 103, gun(300), gun(731))
dene("1 yıldan ileri giriş tarihi", TarihHatasi,
     sistem.rezervasyon_olustur, "Ali", "Kaya", "05551112233", 103, gun(366), gun(368), 1)
dene("Uygun oda aramada da sınır var", TarihHatasi, sistem.uygun_odalari_bul, gun(400), gun(402), 1)
dene("Admin güncellemede de tarih sınırı", TarihHatasi,
     sistem.rezervasyon_guncelle, "ANT-1001", 104, gun(10), "01.01.9999", 2)

print("\n=== Ücret ve 7+ gece indirimi ===")
ucret = dene("6 gece (indirim yok)", BASARILI, sistem.ucret_hesapla, 101, gun(1), gun(7))
kontrol("6 gece = 18000 TL, indirim 0", ucret == (6, 18000.0, 0, 18000.0), ucret)
ucret = dene("7 gece (%10 indirim)", BASARILI, sistem.ucret_hesapla, 101, gun(1), gun(8))
kontrol("7 gece = 21000 - 2100 = 18900 TL", ucret == (7, 21000.0, 2100.0, 18900.0), ucret)
rez = dene("7 gecelik rezervasyon", BASARILI,
           sistem.rezervasyon_olustur, "Elif", "Şahin", "05061234567", 1905, gun(20), gun(27), 3)
kontrol("Rezervasyon tutarına indirim yansıdı", rez is not None and rez.toplam == 7 * 12000 * 0.9,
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
dene("Yeni oda ekleme (302)", BASARILI, sistem.oda_ekle, 302, "Suit", 4, 13000)
dene("Aynı numaralı oda", GecersizGirisHatasi, sistem.oda_ekle, 104, "Suit", 2, 5000)
dene("Geçersiz oda tipi", GecersizGirisHatasi, sistem.oda_ekle, 303, "Kral Dairesi", 2, 5000)
dene("Negatif fiyat", GecersizGirisHatasi, sistem.oda_ekle, 303, "Suit", 2, -100)
dene("Fiyat yerine metin", GecersizGirisHatasi, sistem.oda_ekle, 303, "Suit", 2, "pahalı")
dene("Fiyat güncelleme (101 -> 3250)", BASARILI, sistem.oda_guncelle, 101, "Tek Kişilik", 1, 3250)
dene("Kapasiteyi rezervasyonun altına düşürme", KapasiteHatasi,
     sistem.oda_guncelle, 1905, "Suit", 2, 12000)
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

print("\n=== Sezon fiyatı ve ekstra hizmetler ===")
bugun = date.today()
yaz_yili = bugun.year if bugun < date(bugun.year, 6, 1) else bugun.year + 1
yaz = lambda ay, g: f"{g:02d}.{ay:02d}.{yaz_yili}"           # gelecek yazdan bir tarih
ucret = dene("Sezonda 3 gece (101, Temmuz)", BASARILI, sistem.ucret_hesapla, 101, yaz(7, 10), yaz(7, 13))
kontrol("3 x 3250 x 1.5 = 14625 TL", ucret == (3, 14625.0, 0, 14625.0), ucret)
detay = dene("Sezona taşan konaklama (30.05-03.06)", BASARILI, sistem.ucret_detayi, 101, yaz(5, 30), yaz(6, 3))
kontrol("Sadece 2 gece sezonda (zam 3250 TL)", detay is not None and detay["sezon_gece"] == 2
        and detay["sezon_farki"] == 3250, detay and (detay["sezon_gece"], detay["sezon_farki"]))
detay = dene("Ekstralı ücret (2 kişi, 3 gece)", BASARILI, sistem.ucret_detayi,
             104, gun(30), gun(33), 2, ["kahvalti", "transfer", "spa"])
kontrol("Kahvaltı 2700 + transfer 1500 + spa 6000", detay is not None and detay["ekstra_toplam"] == 10200
        and detay["toplam"] == 3 * 4500 + 10200, detay and detay["ekstra_kalemleri"])
detay = sistem.ucret_detayi(104, gun(30), gun(38), 1, ["transfer"])
kontrol("İndirim ekstraya uygulanmıyor (8 gece)", detay["indirim"] == 3600 and detay["toplam"] == 32400 + 1500,
        (detay["indirim"], detay["toplam"]))
dene("Bilinmeyen ekstra hizmet", GecersizGirisHatasi, sistem.ucret_detayi, 104, gun(30), gun(33), 2, ["jakuzi"])
ekstrali = dene("Ekstralı rezervasyon", BASARILI, sistem.rezervasyon_olustur,
                "Elif", "Su", "05301112233", 105, gun(30), gun(33), 2, ["spa", "kahvalti", "spa"])
kontrol("Ekstralar kayıtta, tekrar yok, tutar doğru", ekstrali is not None
        and ekstrali.ekstralar == ["kahvalti", "spa"] and ekstrali.toplam == 13500 + 2700 + 6000,
        ekstrali and (ekstrali.ekstralar, ekstrali.toplam))

print("\n=== Giriş / çıkış (check-in / check-out) ===")
konuk = sistem.rezervasyon_olustur("Kemal", "Ak", "05321110000", 106, gun(0), gun(3), 2)
erken = sistem.rezervasyon_olustur("Nur", "Er", "05321110001", 106, gun(5), gun(7), 1)
kontrol("Yeni rezervasyon 'Bekliyor'", konuk.durum_yazisi == "Bekliyor", konuk.durum_yazisi)
kontrol("Bugün gelecekler listesinde", konuk in sistem.giris_cikis_listeleri()["gelecek"])
dene("Giriş tarihinden önce check-in", TarihHatasi, sistem.misafir_giris_yap, erken.rez_no)
dene("Check-out için önce check-in gerekir", GecersizGirisHatasi, sistem.misafir_cikis_yap, konuk.rez_no)
dene("Check-in (bugün giriş)", BASARILI, sistem.misafir_giris_yap, konuk.rez_no)
kontrol("Durum 'Konaklıyor', oteldekiler listesinde", konuk.durum_yazisi == "Konaklıyor"
        and konuk in sistem.giris_cikis_listeleri()["konaklayan"], konuk.durum_yazisi)
dene("İki kez check-in", GecersizGirisHatasi, sistem.misafir_giris_yap, konuk.rez_no)
dene("Konaklayan rezervasyon iptal edilemez", GecersizGirisHatasi, sistem.rezervasyon_iptal, konuk.rez_no)
dene("Konaklarken çakışma korunuyor", CakismaHatasi,
     sistem.rezervasyon_olustur, "Ali", "Kaya", "05551112233", 106, gun(1), gun(2), 1)
dene("Erken check-out", BASARILI, sistem.misafir_cikis_yap, konuk.rez_no)
kontrol("Tamamlandı, çıkış ertesi güne çekildi", konuk.durum_yazisi == "Tamamlandı"
        and konuk.cikis == date.today() + timedelta(days=1), (konuk.durum_yazisi, konuk.cikis))
kontrol("Erken çıkışta toplam değişmedi (iade yok)", konuk.toplam == 3 * 4500, konuk.toplam)
dene("Erken çıkış sonrası oda yeniden boş", BASARILI,
     sistem.rezervasyon_olustur, "Ali", "Kaya", "05551112233", 106, gun(1), gun(2), 1)
dene("Tamamlanan rezervasyon iptal edilemez", GecersizGirisHatasi, sistem.rezervasyon_iptal, konuk.rez_no)
kontrol("Tamamlanan rezervasyon gelire sayılıyor", sistem.istatistikler()["gelir"]
        == sum(r.toplam for r in sistem.rezervasyonlar if r.durum != "iptal"))

print("\n=== Oda bakımda ===")
sonuc = dene("Oda 202 bakıma alındı", BASARILI, sistem.oda_bakim_ayarla, 202, True)
kontrol("Bakımdaki oda aramada çıkmıyor", 202 not in [o.oda_no for o in sistem.uygun_odalari_bul(gun(40), gun(42), 2)])
dene("Bakımdaki odaya rezervasyon", GecersizGirisHatasi,
     sistem.rezervasyon_olustur, "Ali", "Kaya", "05551112233", 202, gun(40), gun(42), 2)
dene("Zaten bakımda olan oda", GecersizGirisHatasi, sistem.oda_bakim_ayarla, 202, True)
dol = sistem.doluluk(gun(40))
kontrol("Doluluk: bakımdaki oda ayrı listede", [o.oda_no for o in dol["bakimda"]] == [202]
        and all(o.oda_no != 202 for o in dol["bos"]), [o.oda_no for o in dol["bakimda"]])
kontrol("Doluluk oranı kullanılabilir odalara göre", dol["oran"] == round(100 * len(dol["dolu"])
        / (len(sistem.odalar) - 1), 1), dol["oran"])
dene("Oda 202 bakımdan çıktı", BASARILI, sistem.oda_bakim_ayarla, 202, False)
kontrol("Bakımdan çıkan oda yine aramada", 202 in [o.oda_no for o in sistem.uygun_odalari_bul(gun(40), gun(42), 2)])
konuk2 = sistem.rezervasyon_olustur("Sena", "Gül", "05321110002", 203, gun(0), gun(2), 2)
sistem.misafir_giris_yap(konuk2.rez_no)
dene("İçinde misafir olan oda bakıma alınamaz", GecersizGirisHatasi, sistem.oda_bakim_ayarla, 203, True)

print("\n=== Doluluk takvimi ve fiş ===")
hedef = date.today() + timedelta(days=30)
takvim = dene("Oda 105 takvimi", BASARILI, sistem.oda_takvimi, 105, hedef.year, hedef.month)
kontrol("Rezervasyon gecesi 'dolu'", takvim is not None and takvim[hedef.day] == "dolu", takvim and takvim[hedef.day])
dun = date.today() - timedelta(days=1)
kontrol("Geçmiş gün 'gecmis'", sistem.oda_takvimi(105, dun.year, dun.month)[dun.day] == "gecmis")
dene("Geçersiz ay (13)", GecersizGirisHatasi, sistem.oda_takvimi, 105, 2027, 13)
fis = dene("Rezervasyon fişi", BASARILI, sistem.rezervasyon_fisi, ekstrali.rez_no if ekstrali else "1", "Mavi Koy Otel")
kontrol("Fişte numara, ekstra ve toplam var", fis is not None and ekstrali.rez_no in fis
        and "Spa ve hamam paketi" in fis and "22.200 TL" in fis, "")

print("\n=== İşlem kaydı ===")
islemler = [k["islem"] for k in sistem.islem_kayitlari()]
kontrol("Rezervasyon, check-in/out, bakım kayıtlı", {"Rezervasyon oluşturuldu", "Misafir giriş yaptı (check-in)",
        "Misafir çıkış yaptı (check-out)", "Oda bakıma alındı"} <= set(islemler), len(islemler))
kontrol("En yeni kayıt en üstte", sistem.islem_kayitlari()[0]["islem"] == "Misafir giriş yaptı (check-in)",
        sistem.islem_kayitlari()[0]["islem"])
kontrol("İşlem kaydında arama", all("bakım" in k["islem"] for k in sistem.islem_kayitlari("bakım")),
        len(sistem.islem_kayitlari("bakım")))

print("\n=== Yorum ve öneri kutusu ===")
dene("Yorum gönderme (isimli, 5 puan)", BASARILI,
     sistem.yorum_ekle, "Ayşe Yılmaz", "Yorum", 5, "Odalar çok temiz, personel çok ilgiliydi.")
dene("Öneri gönderme (isimsiz)", BASARILI,
     sistem.yorum_ekle, "", "Öneri", 4, "Havuz başına biraz daha şemsiye konabilir.")
dene("Soru gönderme", BASARILI,
     sistem.yorum_ekle, "Ali", "Soru", 3, "Havalimanı transferi için ne kadar önceden haber vermeliyim?")
kontrol("İsim boşsa 'Misafir' yazılır", sistem.yorum_bul(2).ad == "Misafir", sistem.yorum_bul(2).ad)
dene("Aynı mesajı tekrar gönderme", GecersizGirisHatasi,
     sistem.yorum_ekle, "Ali", "Soru", 3, "Havalimanı transferi için ne kadar önceden haber vermeliyim?")
dene("Çok kısa mesaj", GecersizGirisHatasi, sistem.yorum_ekle, "Ali", "Yorum", 5, "iyi")
dene("Çok uzun mesaj (501 karakter)", GecersizGirisHatasi, sistem.yorum_ekle, "Ali", "Yorum", 5, "a" * 501)
dene("Geçersiz puan (6)", GecersizGirisHatasi, sistem.yorum_ekle, "Ali", "Yorum", 6, "Puanı sınır dışında.")
dene("Geçersiz puan (0)", GecersizGirisHatasi, sistem.yorum_ekle, "Ali", "Yorum", 0, "Puanı sınır dışında.")
dene("Geçersiz tür", GecersizGirisHatasi, sistem.yorum_ekle, "Ali", "Reklam", 3, "Geçersiz tür denemesi.")
dene("İsimde rakam", GecersizGirisHatasi, sistem.yorum_ekle, "Ali123", "Yorum", 3, "İsim kontrolü denemesi.")
gizli = sistem.yorum_ekle("Can", "Şikayet", 2, "  Gece\x00 klima\x07 çok ses yaptı.\nDüzeltilmeli.  ")
kontrol("Görünmeyen karakterler temizlendi", gizli.metin == "Gece klima çok ses yaptı.\nDüzeltilmeli.",
        repr(gizli.metin))
kontrol("En yeni yorum listenin başında", sistem.yorumlari_getir()[0] is gizli,
        [y.yorum_no for y in sistem.yorumlari_getir()])
kontrol("Türe göre süzme (Öneri)", [y.yorum_no for y in sistem.yorumlari_getir("Öneri")] == [2],
        [y.yorum_no for y in sistem.yorumlari_getir("Öneri")])
kontrol("Metin araması (klima)", [y.yorum_no for y in sistem.yorumlari_getir(metin="klima")] == [4],
        [y.yorum_no for y in sistem.yorumlari_getir(metin="klima")])
dene("Okundu işaretleme (#1)", BASARILI, sistem.yorum_okundu_yap, 1)
kontrol("Sadece okunmamışlar 3 tane", len(sistem.yorumlari_getir(sadece_yeni=True)) == 3,
        [y.yorum_no for y in sistem.yorumlari_getir(sadece_yeni=True)])
ozet = sistem.yorum_ozeti()
kontrol("Yorum özeti (4 yorum, 3 yeni, ort. 3.5)",
        ozet["toplam"] == 4 and ozet["yeni"] == 3 and ozet["ortalama_puan"] == 3.5, ozet)
dene("Olmayan yorumu silme (#99)", KayitBulunamadiHatasi, sistem.yorum_sil, 99)
dene("Yorum silme (#3)", BASARILI, sistem.yorum_sil, 3)
kontrol("Otel imkanları listesi dolu", len(sistem.imkanlari_getir()) >= 6,
        [i["ad"] for i in sistem.imkanlari_getir()])

print("\n=== Güvenlik ===")
admin_dosyasi = json.load(open(os.path.join(KLASOR, "admin.json"), encoding="utf-8"))
islem_dosyasi = open(os.path.join(KLASOR, "islem_kaydi.json"), encoding="utf-8").read()
kontrol("Denenen şifreler işlem kaydına yazılmıyor", "yanlis" not in islem_dosyasi and "1234" not in islem_dosyasi)
kontrol("Hatalı giriş işlem kaydında", any(k["islem"] == "Hatalı yönetici girişi" for k in sistem.islem_kaydi))
kontrol("Şifre dosyada açık yazılmıyor", "sifre" not in admin_dosyasi
        and "antalya07" not in json.dumps(admin_dosyasi), list(admin_dosyasi))
kontrol("3. hatalı denemeden önce kilit yok", sistem.kilit_kalan_sure() == 0)
dene("3. hatalı giriş kilitler", GirisKilitliHatasi, sistem.admin_giris, "admin", "yanlis")
dene("Kilitliyken doğru şifre de reddedilir", GirisKilitliHatasi, sistem.admin_giris, "admin", "antalya07")
sistem._kilit_bitis = 0                         # 30 saniye beklemek yerine kilit süresini bitiriyoruz
kontrol("Kilit bitince doğru şifre kabul", sistem.admin_giris("admin", "antalya07"))
dene("Şifre değiştirme: eski şifre yanlış", GecersizGirisHatasi,
     sistem.sifre_degistir, "yanlis", "MaviKoy2027", "MaviKoy2027")
dene("Şifre değiştirme: tekrar tutmuyor", GecersizGirisHatasi,
     sistem.sifre_degistir, "antalya07", "MaviKoy2027", "MaviKoy2028")
dene("Şifre değiştirme: çok kısa", GecersizGirisHatasi, sistem.sifre_degistir, "antalya07", "ab12", "ab12")
dene("Şifre değiştirme: rakam yok", GecersizGirisHatasi,
     sistem.sifre_degistir, "antalya07", "sadeceharf", "sadeceharf")
dene("Şifre değiştirme: başarılı", BASARILI, sistem.sifre_degistir, "antalya07", "MaviKoy2027", "MaviKoy2027")
kontrol("Yeni şifre ile giriş", sistem.admin_giris("admin", "MaviKoy2027"))
kontrol("Eski şifre artık geçmiyor", not sistem.admin_giris("admin", "antalya07"))
dene("40 karakterden uzun ad", GecersizGirisHatasi,
     sistem.rezervasyon_olustur, "A" * 41, "Kaya", "05551112233", 101, gun(60), gun(61), 1)

eski_klasor = tempfile.mkdtemp()               # eski sürümden kalma düz şifreli admin.json
with open(os.path.join(eski_klasor, "admin.json"), "w", encoding="utf-8") as f:
    json.dump({"kullanici": "admin", "sifre": "antalya07"}, f)
eski = OtelSistemi(JsonDeposu(eski_klasor))
kontrol("Düz şifreli eski dosya özete çevrildi",
        "sifre" not in eski._admin and eski.admin_giris("admin", "antalya07"), list(eski._admin))
with open(os.path.join(eski_klasor, "rezervasyonlar.json"), "w", encoding="utf-8") as f:
    json.dump([{"rez_no": "ANT-1001", "ad": "Eksik"}], f)
dene("Elle bozulmuş kayıt anlaşılır hata verir", VeriHatasi, OtelSistemi, JsonDeposu(eski_klasor))

print("\n=== Dosyaya kaydetme ===")
yeniden = OtelSistemi(JsonDeposu(KLASOR))      # program kapatılıp açılmış gibi
kontrol("Rezervasyonlar dosyadan geri okundu", len(yeniden.rezervasyonlar) == len(sistem.rezervasyonlar),
        len(yeniden.rezervasyonlar))
kontrol("Güncel fiyat dosyada (101 = 3250)", yeniden.oda_bul(101).fiyat == 3250)
kontrol("İptal durumu dosyada", not yeniden.rezervasyon_bul("ANT-1001").aktif_mi)
kontrol("Yeni numara kaldığı yerden devam", yeniden._yeni_rez_no() == "ANT-1012",
        yeniden._yeni_rez_no())
kontrol("Yorumlar ve okundu bilgisi dosyada", len(yeniden.yorumlar) == 3 and not yeniden.yorum_bul(1).yeni_mi,
        yeniden.yorumlar)
kontrol("Değişen şifre dosyada", yeniden.admin_giris("admin", "MaviKoy2027"))

# ------------------------------------------------------------ rapor tablosu
print("\n| No | Test | Beklenen | Gerçekleşen | Sonuç |")
print("| --- | --- | --- | --- | --- |")
for no, test, beklenen, gerceklesen, gecti in sonuclar:
    print(f"| {no} | {test} | {beklenen} | {gerceklesen} | {'Geçti' if gecti else 'KALDI'} |")

kalan = [s for s in sonuclar if not s[4]]
print(f"\n{len(sonuclar) - len(kalan)}/{len(sonuclar)} test geçti.")
if kalan:
    raise SystemExit(1)
