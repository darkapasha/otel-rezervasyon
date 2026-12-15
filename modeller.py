"""Oda, Musteri ve Rezervasyon sınıfları. JSON'a çevirme (to_dict) ve geri okuma (from_dict) burada."""
import math
from datetime import date, datetime

from hatalar import GecersizGirisHatasi, TarihHatasi

TARIH_BICIMI = "%d.%m.%Y"          # GG.AA.YYYY
ODA_TIPLERI = ("Tek Kişilik", "Çift Kişilik", "Aile Odası", "Suit")
YORUM_TURLERI = ("Yorum", "Öneri", "Soru", "Şikayet")
ISIM_EN_UZUN = 40           # ad ve soyad için üst sınır (aşırı uzun girişler dosyayı şişirmesin)
YORUM_EN_KISA = 10          # "iyi" gibi tek kelimelik mesajlar yerine en az bir cümle
YORUM_EN_UZUN = 500


def tarih_coz(metin):
    """'10.11.2026' metnini date nesnesine çevirir. Hatalıysa TarihHatasi fırlatır."""
    try:
        return datetime.strptime(str(metin).strip(), TARIH_BICIMI).date()
    except ValueError:
        raise TarihHatasi(f"'{metin}' geçerli bir tarih değil. Örnek: 10.11.2026")


def tarih_yaz(gun):
    """date nesnesini '10.11.2026' metnine çevirir."""
    return gun.strftime(TARIH_BICIMI)


class Oda:
    def __init__(self, oda_no, tip, kapasite, fiyat, bakimda=False):
        self.oda_no = oda_no        # setter'lar aşağıda kontrol eder
        self.tip = tip
        self.kapasite = kapasite
        self.fiyat = fiyat
        self.bakimda = bool(bakimda)    # bakımdaki oda aramada çıkmaz, rezervasyon alınmaz

    # --- Encapsulation: geçersiz değer nesneye hiç giremez ---
    @property
    def oda_no(self):
        return self._oda_no

    @oda_no.setter
    def oda_no(self, deger):
        self._oda_no = _pozitif_tamsayi(deger, "Oda numarası")

    @property
    def tip(self):
        return self._tip

    @tip.setter
    def tip(self, deger):
        if deger not in ODA_TIPLERI:
            raise GecersizGirisHatasi(f"Oda tipi şunlardan biri olmalı: {', '.join(ODA_TIPLERI)}")
        self._tip = deger

    @property
    def kapasite(self):
        return self._kapasite

    @kapasite.setter
    def kapasite(self, deger):
        self._kapasite = _pozitif_tamsayi(deger, "Kapasite")

    @property
    def fiyat(self):
        return self._fiyat

    @fiyat.setter
    def fiyat(self, deger):
        try:
            deger = float(deger)
        except (TypeError, ValueError):
            raise GecersizGirisHatasi("Gecelik fiyat sayı olmalı.")
        if not math.isfinite(deger) or deger <= 0:
            raise GecersizGirisHatasi("Gecelik fiyat sıfırdan büyük olmalı.")
        self._fiyat = deger

    def to_dict(self):
        return {"oda_no": self.oda_no, "tip": self.tip, "kapasite": self.kapasite, "fiyat": self.fiyat,
                "bakimda": self.bakimda}

    @classmethod
    def from_dict(cls, d):
        return cls(d["oda_no"], d["tip"], d["kapasite"], d["fiyat"], d.get("bakimda", False))

    def __str__(self):
        return f"Oda {self.oda_no} ({self.tip}, {self.kapasite} kişi, {self.fiyat:.0f} TL)"

    __repr__ = __str__          # listelerde ve hata ayıklarken okunur görünsün

    def __eq__(self, diger):
        return isinstance(diger, Oda) and diger.oda_no == self.oda_no


class Musteri:
    def __init__(self, ad, soyad, telefon):
        self.ad = _isim_dogrula(ad, "Ad")
        self.soyad = _isim_dogrula(soyad, "Soyad")
        telefon = str(telefon).strip().replace(" ", "")
        if not (telefon.isdigit() and len(telefon) == 11 and telefon.startswith("0")):
            raise GecersizGirisHatasi("Telefon 0 ile başlayan 11 haneli bir numara olmalı. Örnek: 05551234567")
        self.telefon = telefon

    @property
    def tam_ad(self):
        return f"{self.ad} {self.soyad}"

    def to_dict(self):
        return {"ad": self.ad, "soyad": self.soyad, "telefon": self.telefon}

    @classmethod
    def from_dict(cls, d):
        return cls(d["ad"], d["soyad"], d["telefon"])

    def __str__(self):
        return f"{self.tam_ad} ({self.telefon})"

    __repr__ = __str__          # listelerde ve hata ayıklarken okunur görünsün


class Rezervasyon:
    # Durumlar: rezervasyon yapılınca "aktif" (misafir bekleniyor), girişte "konakliyor",
    # çıkışta "tamamlandi". "iptal" dışındaki her durum odayı o tarihlerde dolu tutar.
    AKTIF = "aktif"
    KONAKLIYOR = "konakliyor"
    TAMAMLANDI = "tamamlandi"
    IPTAL = "iptal"
    DURUM_YAZILARI = {AKTIF: "Bekliyor", KONAKLIYOR: "Konaklıyor", TAMAMLANDI: "Tamamlandı", IPTAL: "İptal"}

    def __init__(self, rez_no, musteri, oda_no, giris, cikis, kisi, toplam, durum=AKTIF, ekstralar=()):
        self.rez_no = rez_no
        self.musteri = musteri          # Musteri nesnesi (composition)
        self.oda_no = int(oda_no)
        self.giris = giris              # date nesnesi
        self.cikis = cikis              # date nesnesi
        self.kisi = int(kisi)
        self.toplam = float(toplam)
        if durum not in Rezervasyon.DURUM_YAZILARI:
            raise GecersizGirisHatasi(f"Bilinmeyen rezervasyon durumu: {durum}")
        self.durum = durum
        self.ekstralar = list(ekstralar)    # seçilen ekstra hizmetlerin kodları: ["kahvalti", "spa"]

    @property
    def gece(self):
        """Gece sayısı her zaman tarihlerden hesaplanır, ayrıca saklanmaz."""
        return (self.cikis - self.giris).days

    @property
    def aktif_mi(self):
        """İptal edilmemiş her rezervasyon (bekliyor, konaklıyor, tamamlandı) geçerlidir:
        odayı o tarihlerde tutar ve gelire sayılır."""
        return self.durum != Rezervasyon.IPTAL

    @property
    def durum_yazisi(self):
        return Rezervasyon.DURUM_YAZILARI[self.durum]

    def cakisiyor_mu(self, giris, cikis):
        """Bu rezervasyon [giris, cikis) aralığıyla çakışıyor mu? Çıkış günü yeni giriş yapılabilir."""
        return self.aktif_mi and giris < self.cikis and cikis > self.giris

    def to_dict(self):
        d = {"rez_no": self.rez_no}
        d.update(self.musteri.to_dict())
        d.update({"oda_no": self.oda_no, "giris": tarih_yaz(self.giris), "cikis": tarih_yaz(self.cikis),
                  "kisi": self.kisi, "gece": self.gece, "toplam": self.toplam, "durum": self.durum,
                  "ekstralar": self.ekstralar})
        return d

    @classmethod
    def from_dict(cls, d):
        return cls(d["rez_no"], Musteri.from_dict(d), d["oda_no"], tarih_coz(d["giris"]),
                   tarih_coz(d["cikis"]), d["kisi"], d["toplam"], d.get("durum", cls.AKTIF),
                   d.get("ekstralar", []))

    def __str__(self):
        return f"{self.rez_no}: {self.musteri.tam_ad}, oda {self.oda_no}, {tarih_yaz(self.giris)} - {tarih_yaz(self.cikis)}"

    __repr__ = __str__          # listelerde ve hata ayıklarken okunur görünsün


class Yorum:
    """Müşterinin yorum/öneri kutusuna yazdığı mesaj. Yönetici panelinde okunur."""
    YENI = "yeni"
    OKUNDU = "okundu"

    def __init__(self, yorum_no, ad, tur, puan, metin, tarih, durum=YENI):
        self.yorum_no = _pozitif_tamsayi(yorum_no, "Yorum numarası")
        ad = metni_temizle(ad)
        self.ad = _isim_dogrula(ad, "Ad soyad") if ad else "Misafir"     # isim yazmak zorunlu değil
        if tur not in YORUM_TURLERI:
            raise GecersizGirisHatasi(f"Mesaj türü şunlardan biri olmalı: {', '.join(YORUM_TURLERI)}")
        self.tur = tur
        self.puan = _pozitif_tamsayi(puan, "Puan")
        if self.puan > 5:
            raise GecersizGirisHatasi("Puan 1 ile 5 arasında olmalı.")
        metin = metni_temizle(metin, satir_sonu=True)
        if len(metin) < YORUM_EN_KISA:
            raise GecersizGirisHatasi(f"Mesajınız en az {YORUM_EN_KISA} karakter olmalı.")
        if len(metin) > YORUM_EN_UZUN:
            raise GecersizGirisHatasi(f"Mesajınız en fazla {YORUM_EN_UZUN} karakter olabilir.")
        self.metin = metin
        self.tarih = tarih                  # date nesnesi
        if durum not in (Yorum.YENI, Yorum.OKUNDU):
            raise GecersizGirisHatasi("Yorum durumu 'yeni' ya da 'okundu' olmalı.")
        self.durum = durum

    @property
    def yeni_mi(self):
        return self.durum == Yorum.YENI

    def to_dict(self):
        return {"yorum_no": self.yorum_no, "ad": self.ad, "tur": self.tur, "puan": self.puan,
                "metin": self.metin, "tarih": tarih_yaz(self.tarih), "durum": self.durum}

    @classmethod
    def from_dict(cls, d):
        return cls(d["yorum_no"], d["ad"], d["tur"], d["puan"], d["metin"], tarih_coz(d["tarih"]),
                   d.get("durum", cls.YENI))

    def __str__(self):
        return f"#{self.yorum_no} {self.tur} ({self.puan}/5) - {self.ad}"

    __repr__ = __str__


def metni_temizle(deger, satir_sonu=False):
    """Kontrol karakterlerini (görünmeyen özel karakterler) atar, baştaki/sondaki boşlukları siler.
    satir_sonu=True ise mesajdaki normal alt satırlar korunur."""
    izinli = "\n" if satir_sonu else ""
    temiz = "".join(h for h in str(deger) if h.isprintable() or h in izinli)
    return temiz.strip()


def _pozitif_tamsayi(deger, alan):
    try:
        deger = int(deger)
    except (TypeError, ValueError):
        raise GecersizGirisHatasi(f"{alan} tam sayı olmalı.")
    if deger <= 0:
        raise GecersizGirisHatasi(f"{alan} sıfırdan büyük olmalı.")
    return deger


def _bos_olamaz(deger, alan):
    deger = str(deger).strip()
    if not deger:
        raise GecersizGirisHatasi(f"{alan} boş bırakılamaz.")
    return deger


def _isim_dogrula(deger, alan):
    """Ad ve soyad boş olamaz, sadece harf (Türkçe harfler dahil), boşluk, kesme ve tire içerebilir."""
    deger = " ".join(_bos_olamaz(deger, alan).split())     # fazla boşlukları teke indirir
    if len(deger) > ISIM_EN_UZUN:
        raise GecersizGirisHatasi(f"{alan} en fazla {ISIM_EN_UZUN} karakter olabilir.")
    if not all(harf.isalpha() or harf in " '-" for harf in deger):
        raise GecersizGirisHatasi(f"{alan} sadece harflerden oluşmalı.")
    return deger
