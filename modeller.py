"""Oda, Musteri ve Rezervasyon sınıfları. JSON'a çevirme (to_dict) ve geri okuma (from_dict) burada."""
import math
from datetime import date, datetime

from hatalar import GecersizGirisHatasi, TarihHatasi

TARIH_BICIMI = "%d.%m.%Y"          # GG.AA.YYYY
ODA_TIPLERI = ("Tek Kişilik", "Çift Kişilik", "Aile Odası", "Suit")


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
    def __init__(self, oda_no, tip, kapasite, fiyat):
        self.oda_no = oda_no        # setter'lar aşağıda kontrol eder
        self.tip = tip
        self.kapasite = kapasite
        self.fiyat = fiyat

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
        return {"oda_no": self.oda_no, "tip": self.tip, "kapasite": self.kapasite, "fiyat": self.fiyat}

    @classmethod
    def from_dict(cls, d):
        return cls(d["oda_no"], d["tip"], d["kapasite"], d["fiyat"])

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
    AKTIF = "aktif"
    IPTAL = "iptal"

    def __init__(self, rez_no, musteri, oda_no, giris, cikis, kisi, toplam, durum=AKTIF):
        self.rez_no = rez_no
        self.musteri = musteri          # Musteri nesnesi (composition)
        self.oda_no = int(oda_no)
        self.giris = giris              # date nesnesi
        self.cikis = cikis              # date nesnesi
        self.kisi = int(kisi)
        self.toplam = float(toplam)
        self.durum = durum

    @property
    def gece(self):
        """Gece sayısı her zaman tarihlerden hesaplanır, ayrıca saklanmaz."""
        return (self.cikis - self.giris).days

    @property
    def aktif_mi(self):
        return self.durum == Rezervasyon.AKTIF

    def cakisiyor_mu(self, giris, cikis):
        """Bu rezervasyon [giris, cikis) aralığıyla çakışıyor mu? Çıkış günü yeni giriş yapılabilir."""
        return self.aktif_mi and giris < self.cikis and cikis > self.giris

    def to_dict(self):
        d = {"rez_no": self.rez_no}
        d.update(self.musteri.to_dict())
        d.update({"oda_no": self.oda_no, "giris": tarih_yaz(self.giris), "cikis": tarih_yaz(self.cikis),
                  "kisi": self.kisi, "gece": self.gece, "toplam": self.toplam, "durum": self.durum})
        return d

    @classmethod
    def from_dict(cls, d):
        return cls(d["rez_no"], Musteri.from_dict(d), d["oda_no"], tarih_coz(d["giris"]),
                   tarih_coz(d["cikis"]), d["kisi"], d["toplam"], d.get("durum", cls.AKTIF))

    def __str__(self):
        return f"{self.rez_no}: {self.musteri.tam_ad}, oda {self.oda_no}, {tarih_yaz(self.giris)} - {tarih_yaz(self.cikis)}"

    __repr__ = __str__          # listelerde ve hata ayıklarken okunur görünsün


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
    if not all(harf.isalpha() or harf in " '-" for harf in deger):
        raise GecersizGirisHatasi(f"{alan} sadece harflerden oluşmalı.")
    return deger
