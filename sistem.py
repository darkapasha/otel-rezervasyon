"""OtelSistemi: projenin beyni. Arayüzler sadece bu sınıfın metotlarını çağırır."""
import hashlib
import hmac
import secrets
import calendar
import time
from datetime import date, datetime, timedelta

from hatalar import (CakismaHatasi, GecersizGirisHatasi, GirisKilitliHatasi, KapasiteHatasi,
                     KayitBulunamadiHatasi, OtelHatasi, TarihHatasi, VeriHatasi)
from modeller import YORUM_TURLERI, Musteri, Oda, Rezervasyon, Yorum, metni_temizle, tarih_coz, tarih_yaz
from veri import JsonDeposu

ODALAR_DOSYASI = "odalar.json"
REZERVASYON_DOSYASI = "rezervasyonlar.json"
ADMIN_DOSYASI = "admin.json"
YORUM_DOSYASI = "yorumlar.json"
ISLEM_DOSYASI = "islem_kaydi.json"
ISLEM_KAYDI_SINIRI = 2000       # dosya sonsuza kadar büyümesin: en eski kayıtlar silinir

# Gecelik fiyatlar (sezon dışı, sadece oda): Aralık 2026'da Antalya/Lara'daki butik ve 4-5 yıldızlı otellerin
# rezervasyon sitelerindeki gecelik fiyatlarına (yaklaşık 3.500 - 25.000 TL) göre belirlendi.
VARSAYILAN_ODALAR = (
    [{"oda_no": n, "tip": "Tek Kişilik", "kapasite": 1, "fiyat": 3000} for n in (101, 102, 103)]
    + [{"oda_no": n, "tip": "Çift Kişilik", "kapasite": 2, "fiyat": 4500} for n in (104, 105, 106)]
    + [{"oda_no": n, "tip": "Aile Odası", "kapasite": 4, "fiyat": 7000} for n in (201, 202, 203, 204)]
    + [{"oda_no": n, "tip": "Suit", "kapasite": 4, "fiyat": 12000} for n in (301, 1905)]
)
VARSAYILAN_ADMIN = {"kullanici": "admin", "sifre": "antalya07"}

INDIRIM_GECE = 7        # Ek özellik: 7 gece ve üstüne
INDIRIM_ORANI = 0.10    # %10 indirim
SEZON_AYLARI = (6, 7, 8, 9)     # Haziran - Eylül yaz sezonu
SEZON_ZAMMI = 0.50              # sezondaki her gece için %50 fazla (Antalya'da yaz fiyatları kışın 1,5-3 katı)
EN_ILERI_GUN = 365              # giriş tarihi bugünden en fazla 1 yıl sonra olabilir
EN_ILERI_CIKIS_GUN = 730        # çıkış tarihi bugünden en fazla 2 yıl sonra olabilir (yanlışlıkla 9999 yılı gibi)

# Rezervasyona eklenebilen ücretli hizmetler. birim: "kisi_gece" (kişi x gece), "kisi" (kişi başı bir kez),
# "rezervasyon" (rezervasyon başına bir kez)
EKSTRA_HIZMETLER = {
    "kahvalti": {"ad": "Açık büfe kahvaltı", "fiyat": 450, "birim": "kisi_gece"},
    "transfer": {"ad": "Havalimanı transferi", "fiyat": 1500, "birim": "rezervasyon"},
    "spa": {"ad": "Spa ve hamam paketi", "fiyat": 3000, "birim": "kisi"},
}
BIRIM_YAZILARI = {"kisi_gece": "kişi / gece", "kisi": "kişi", "rezervasyon": "rezervasyon"}

# Güvenlik ayarları
SIFRE_TEKRAR = 120_000          # PBKDF2 tekrar sayısı: tahmin denemelerini yavaşlatır
EN_FAZLA_HATALI_GIRIS = 3       # bu kadar hatalı denemeden sonra giriş kilitlenir
KILIT_SURESI = 30               # saniye
SIFRE_EN_KISA = 8

# Otelin imkanları: ana sayfada ve müşteri panelinde gösterilir.
# (ad, kısa açıklama, saatler, ücretsiz mi, simge için kısaltma)
OTEL_IMKANLARI = (
    {"ad": "Açık Yüzme Havuzu", "aciklama": "Deniz manzaralı havuz, çocuk havuzu ve şezlonglar.",
     "saat": "08:00 - 20:00", "ucretsiz": True, "kisaltma": "HV"},
    {"ad": "Özel Plaj", "aciklama": "Otele 50 metre, şemsiye ve şezlong misafirlere ücretsiz.",
     "saat": "08:00 - 19:00", "ucretsiz": True, "kisaltma": "PL"},
    {"ad": "Açık Büfe Restoran", "aciklama": "Kahvaltı rezervasyonda ekstra olarak eklenebilir.",
     "saat": "07:00 - 10:30 / 19:00 - 21:30", "ucretsiz": False, "kisaltma": "RS"},
    {"ad": "Spa ve Türk Hamamı", "aciklama": "Masaj, sauna, buhar odası ve geleneksel hamam.",
     "saat": "10:00 - 22:00", "ucretsiz": False, "kisaltma": "SP"},
    {"ad": "Fitness Salonu", "aciklama": "Kardiyo ve ağırlık aletleriyle donatılmış spor salonu.",
     "saat": "07:00 - 22:00", "ucretsiz": True, "kisaltma": "FT"},
    {"ad": "Ücretsiz Wi-Fi", "aciklama": "Odalarda ve tüm ortak alanlarda yüksek hızlı internet.",
     "saat": "7/24", "ucretsiz": True, "kisaltma": "WF"},
    {"ad": "Kapalı Otopark", "aciklama": "Konaklayan misafirler için güvenlikli kapalı otopark.",
     "saat": "7/24", "ucretsiz": True, "kisaltma": "OP"},
    {"ad": "Havalimanı Transferi", "aciklama": "Antalya Havalimanı'ndan otele yaklaşık 25 dakika.",
     "saat": "Rezervasyonla", "ucretsiz": False, "kisaltma": "TR"},
)


def sifre_ozeti(sifre, tuz):
    """Şifreyi PBKDF2-SHA256 ile özetler. Dosyada şifrenin kendisi değil sadece bu özet saklanır."""
    return hashlib.pbkdf2_hmac("sha256", sifre.encode("utf-8"), bytes.fromhex(tuz), SIFRE_TEKRAR).hex()


def admin_kaydi_olustur(kullanici, sifre):
    """Rastgele tuz üretip {'kullanici', 'tuz', 'sifre_ozeti'} sözlüğünü döner."""
    tuz = secrets.token_hex(16)
    return {"kullanici": kullanici, "tuz": tuz, "sifre_ozeti": sifre_ozeti(sifre, tuz)}


class OtelSistemi:
    def __init__(self, depo=None):
        self.depo = depo or JsonDeposu()
        self.odalar = self._kayitlari_oku(ODALAR_DOSYASI, VARSAYILAN_ODALAR, Oda)
        self.rezervasyonlar = self._kayitlari_oku(REZERVASYON_DOSYASI, [], Rezervasyon)
        self.yorumlar = self._kayitlari_oku(YORUM_DOSYASI, [], Yorum)
        self.islem_kaydi = self.depo.oku(ISLEM_DOSYASI, [])
        if not isinstance(self.islem_kaydi, list):
            raise VeriHatasi(f"{ISLEM_DOSYASI} bir liste olmalı. Dosyayı düzeltin ya da silin.")
        self._admin = self._admin_oku()
        self._hatali_giris = 0          # arka arkaya hatalı yönetici girişi sayısı
        self._kilit_bitis = 0.0         # time.monotonic() cinsinden kilidin açılacağı an
        self.oturum = None              # yönetici girişi yapılınca "admin"; işlem kaydında kim yaptı bilgisi

    def _kayitlari_oku(self, dosya_adi, varsayilan, sinif):
        """Dosyadaki her kaydı nesneye çevirir. Elle bozulmuş bir kayıt varsa program çökmez, anlaşılır
        bir VeriHatasi verir (hangi dosya, kaçıncı kayıt)."""
        kayitlar = self.depo.oku(dosya_adi, varsayilan)
        if not isinstance(kayitlar, list):
            raise VeriHatasi(f"{dosya_adi} bir liste olmalı. Dosyayı düzeltin ya da silin.")
        nesneler = []
        for sira, kayit in enumerate(kayitlar, start=1):
            try:
                nesneler.append(sinif.from_dict(kayit))
            except KeyError as e:
                raise VeriHatasi(f"{dosya_adi} dosyasındaki {sira}. kayıtta {e} alanı eksik. "
                                 "Dosyayı düzeltin ya da silin.")
            except (OtelHatasi, TypeError, ValueError, AttributeError) as e:
                raise VeriHatasi(f"{dosya_adi} dosyasındaki {sira}. kayıt hatalı ({e}). "
                                 "Dosyayı düzeltin ya da silin.")
        return nesneler

    def _admin_oku(self):
        """Yönetici bilgisini okur. Eski düz şifreli dosya bulunursa otomatik olarak özete çevrilir."""
        admin = self.depo.oku(ADMIN_DOSYASI, None)
        if admin is None:                   # dosya yoktu: varsayılan şifreyle özetli kayıt oluştur
            admin = admin_kaydi_olustur(VARSAYILAN_ADMIN["kullanici"], VARSAYILAN_ADMIN["sifre"])
            self.depo.yaz(ADMIN_DOSYASI, admin)
        elif isinstance(admin, dict) and "sifre" in admin:      # eski biçim: {"kullanici", "sifre"}
            admin = admin_kaydi_olustur(str(admin.get("kullanici", "admin")), str(admin["sifre"]))
            self.depo.yaz(ADMIN_DOSYASI, admin)
        if not (isinstance(admin, dict) and {"kullanici", "tuz", "sifre_ozeti"} <= admin.keys()):
            raise VeriHatasi(f"{ADMIN_DOSYASI} bozuk. Dosyayı silerseniz varsayılan yönetici oluşturulur.")
        return admin

    # ------------------------------------------------------------ kaydetme
    def _kaydet(self):
        self.depo.yaz(ODALAR_DOSYASI, [o.to_dict() for o in self.odalar])
        self.depo.yaz(REZERVASYON_DOSYASI, [r.to_dict() for r in self.rezervasyonlar])

    # ------------------------------------------------------------ işlem kaydı (log)
    def islem_kaydet(self, islem, ayrinti=""):
        """Kim, ne zaman, ne yaptı: her değişiklik islem_kaydi.json dosyasına bir satır olarak eklenir.
        Şifre gibi gizli bilgiler asla yazılmaz."""
        self.islem_kaydi.append({"zaman": datetime.now().strftime("%d.%m.%Y %H:%M:%S"),
                                 "kullanici": self.oturum or "müşteri",
                                 "islem": islem, "ayrinti": metni_temizle(ayrinti)})
        del self.islem_kaydi[:-ISLEM_KAYDI_SINIRI]
        self.depo.yaz(ISLEM_DOSYASI, self.islem_kaydi)

    def islem_kayitlari(self, metin=""):
        """En yeni kayıt en üstte; metin verilirse kullanıcı, işlem ya da ayrıntı içinde arar."""
        metin = metni_temizle(metin).casefold()
        return [k for k in reversed(self.islem_kaydi)
                if metin in f"{k['zaman']} {k['kullanici']} {k['islem']} {k['ayrinti']}".casefold()]

    # ------------------------------------------------------------ odalar
    def odalari_getir(self, tip=None):
        """Tüm odalar; tip verilirse sadece o tipteki odalar (Yiğit'in filtresi için)."""
        return [o for o in self.odalar if tip in (None, "", "Tümü") or o.tip == tip]

    def oda_bul(self, oda_no):
        try:
            oda_no = int(str(oda_no).strip())
        except ValueError:
            raise GecersizGirisHatasi("Oda numarası tam sayı olmalı.")
        for oda in self.odalar:
            if oda.oda_no == oda_no:
                return oda
        raise KayitBulunamadiHatasi(f"{oda_no} numaralı oda bulunamadı.")

    def oda_ekle(self, oda_no, tip, kapasite, fiyat):
        yeni = Oda(oda_no, tip, kapasite, fiyat)
        if yeni in self.odalar:
            raise GecersizGirisHatasi(f"{yeni.oda_no} numaralı oda zaten var.")
        self.odalar.append(yeni)
        self._kaydet()
        self.islem_kaydet("Oda eklendi", str(yeni))
        return yeni

    def oda_guncelle(self, oda_no, tip, kapasite, fiyat):
        oda = self.oda_bul(oda_no)
        yeni = Oda(oda.oda_no, tip, kapasite, fiyat)   # önce doğrula, hata varsa hiçbir şey değişmez
        bugun = date.today()
        for r in self.rezervasyonlar:
            if r.aktif_mi and r.oda_no == oda.oda_no and r.cikis > bugun and r.kisi > yeni.kapasite:
                raise KapasiteHatasi(f"{r.rez_no} numaralı rezervasyon {r.kisi} kişilik, "
                                     f"kapasite {yeni.kapasite} kişiye düşürülemez.")
        eski = str(oda)
        oda.tip, oda.kapasite, oda.fiyat = yeni.tip, yeni.kapasite, yeni.fiyat
        self._kaydet()
        self.islem_kaydet("Oda güncellendi", f"{eski} -> {oda}")
        return oda

    def oda_sil(self, oda_no):
        oda = self.oda_bul(oda_no)
        bugun = date.today()
        if any(r.aktif_mi and r.oda_no == oda.oda_no and r.cikis > bugun for r in self.rezervasyonlar):
            raise GecersizGirisHatasi(f"{oda.oda_no} numaralı odanın aktif rezervasyonu var, silinemez.")
        self.odalar.remove(oda)
        self._kaydet()
        self.islem_kaydet("Oda silindi", str(oda))

    def oda_bakim_ayarla(self, oda_no, bakimda):
        """Odayı bakıma alır ya da bakımdan çıkarır. İçinde misafir konaklarken bakıma alınamaz.
        (oda, bekleyen_rezervasyonlar) döner: bakımdaki odanın ileri tarihli rezervasyonları
        yönetici tarafından başka odaya taşınabilsin diye listelenir."""
        oda = self.oda_bul(oda_no)
        bakimda = bool(bakimda)
        if oda.bakimda == bakimda:
            raise GecersizGirisHatasi(f"Oda {oda.oda_no} zaten {'bakımda' if bakimda else 'kullanımda'}.")
        if bakimda and any(r.durum == Rezervasyon.KONAKLIYOR and r.oda_no == oda.oda_no
                           for r in self.rezervasyonlar):
            raise GecersizGirisHatasi(f"Oda {oda.oda_no} şu an dolu (misafir konaklıyor), bakıma alınamaz.")
        oda.bakimda = bakimda
        self._kaydet()
        self.islem_kaydet("Oda bakıma alındı" if bakimda else "Oda bakımdan çıktı", f"Oda {oda.oda_no}")
        bekleyenler = [r for r in self.rezervasyonlar
                       if r.durum == Rezervasyon.AKTIF and r.oda_no == oda.oda_no and r.cikis > date.today()]
        return oda, bekleyenler

    # ------------------------------------------------------------ uygunluk algoritması
    @staticmethod
    def tarihleri_dogrula(giris, cikis, gecmise_izin=False):
        """Metin ya da date alır, (giris, cikis) date olarak döner."""
        giris = giris if isinstance(giris, date) else tarih_coz(giris)
        cikis = cikis if isinstance(cikis, date) else tarih_coz(cikis)
        if cikis <= giris:
            raise TarihHatasi("Çıkış tarihi giriş tarihinden sonra olmalı.")
        if not gecmise_izin and giris < date.today():
            raise TarihHatasi("Geçmiş bir tarihe rezervasyon yapılamaz.")
        if giris > date.today() + timedelta(days=EN_ILERI_GUN):
            raise TarihHatasi(f"Rezervasyon en fazla {EN_ILERI_GUN} gün sonrası için yapılabilir "
                              f"(son giriş tarihi {tarih_yaz(date.today() + timedelta(days=EN_ILERI_GUN))}).")
        if cikis > date.today() + timedelta(days=EN_ILERI_CIKIS_GUN):
            raise TarihHatasi(f"Çıkış tarihi en geç {tarih_yaz(date.today() + timedelta(days=EN_ILERI_CIKIS_GUN))} "
                              "olabilir. Tarihi kontrol edin.")
        return giris, cikis

    @staticmethod
    def kisi_dogrula(kisi):
        try:
            kisi = int(kisi)
        except (TypeError, ValueError):
            raise GecersizGirisHatasi("Kişi sayısı tam sayı olmalı.")
        if kisi <= 0:
            raise GecersizGirisHatasi("Kişi sayısı en az 1 olmalı.")
        return kisi

    def oda_musait_mi(self, oda_no, giris, cikis, haric_rez_no=None):
        """Odada [giris, cikis) ile çakışan aktif rezervasyon yoksa True."""
        for r in self.rezervasyonlar:
            if r.oda_no == int(oda_no) and r.rez_no != haric_rez_no and r.cakisiyor_mu(giris, cikis):
                return False
        return True

    def uygun_odalari_bul(self, giris, cikis, kisi, tip=None):
        giris, cikis = self.tarihleri_dogrula(giris, cikis)
        kisi = self.kisi_dogrula(kisi)
        return [o for o in self.odalari_getir(tip)
                if not o.bakimda and o.kapasite >= kisi and self.oda_musait_mi(o.oda_no, giris, cikis)]

    def oda_takvimi(self, oda_no, yil, ay):
        """Bir odanın bir aydaki her gecesi için durum: {gün: "dolu" / "bos" / "gecmis"}.
        Gece g, [g, g+1) aralığıdır; çakışma kontrolüyle aynı kural kullanılır."""
        oda = self.oda_bul(oda_no)
        try:
            gun_sayisi = calendar.monthrange(int(yil), int(ay))[1]
        except (ValueError, TypeError, calendar.IllegalMonthError):
            raise GecersizGirisHatasi("Geçersiz ay ya da yıl.")
        bugun = date.today()
        takvim = {}
        for g in range(1, gun_sayisi + 1):
            gun = date(int(yil), int(ay), g)
            if gun < bugun:
                takvim[g] = "gecmis"
            elif not self.oda_musait_mi(oda.oda_no, gun, gun + timedelta(days=1)):
                takvim[g] = "dolu"
            else:
                takvim[g] = "bos"
        return takvim

    # ------------------------------------------------------------ ücret
    @staticmethod
    def sezonda_mi(gun):
        return gun.month in SEZON_AYLARI

    @staticmethod
    def ekstralari_dogrula(ekstralar):
        """Ekstra hizmet kodlarını kontrol eder, tekrarları atar, sabit sırada döner."""
        ekstralar = list(ekstralar or ())
        for kod in ekstralar:
            if kod not in EKSTRA_HIZMETLER:
                raise GecersizGirisHatasi(f"Bilinmeyen ekstra hizmet: {kod}")
        return [kod for kod in EKSTRA_HIZMETLER if kod in ekstralar]

    def ucret_detayi(self, oda_no, giris, cikis, kisi=1, ekstralar=()):
        """Ücretin bütün kalemleri. Her gece ayrı fiyatlanır: sezon gecesi SEZON_ZAMMI kadar fazla.
        Uzun konaklama indirimi sadece konaklamaya uygulanır, ekstra hizmetlere uygulanmaz."""
        giris, cikis = self.tarihleri_dogrula(giris, cikis, gecmise_izin=True)
        kisi = self.kisi_dogrula(kisi)
        ekstralar = self.ekstralari_dogrula(ekstralar)
        oda = self.oda_bul(oda_no)
        gece = (cikis - giris).days
        sezon_gece = sum(1 for i in range(gece) if self.sezonda_mi(giris + timedelta(days=i)))
        normal_tutar = gece * oda.fiyat
        sezon_farki = sezon_gece * oda.fiyat * SEZON_ZAMMI
        ara_toplam = normal_tutar + sezon_farki
        indirim = ara_toplam * INDIRIM_ORANI if gece >= INDIRIM_GECE else 0
        konaklama = ara_toplam - indirim
        ekstra_kalemleri = []
        for kod in ekstralar:
            hizmet = EKSTRA_HIZMETLER[kod]
            adet = {"kisi_gece": kisi * gece, "kisi": kisi, "rezervasyon": 1}[hizmet["birim"]]
            ekstra_kalemleri.append((hizmet["ad"], adet, hizmet["fiyat"] * adet))
        ekstra_toplam = sum(tutar for _ad, _adet, tutar in ekstra_kalemleri)
        return {"gece": gece, "gecelik": oda.fiyat, "sezon_gece": sezon_gece, "normal_tutar": normal_tutar,
                "sezon_farki": sezon_farki, "ara_toplam": ara_toplam, "indirim": indirim,
                "konaklama": konaklama, "ekstra_kalemleri": ekstra_kalemleri, "ekstra_toplam": ekstra_toplam,
                "toplam": konaklama + ekstra_toplam}

    def ucret_hesapla(self, oda_no, giris, cikis):
        """Sadece konaklama: (gece, ara_toplam, indirim, toplam). Ara toplama sezon farkı dahildir."""
        d = self.ucret_detayi(oda_no, giris, cikis)
        return d["gece"], d["ara_toplam"], d["indirim"], d["konaklama"]

    # ------------------------------------------------------------ rezervasyon
    def _yeni_rez_no(self):
        numaralar = [int(r.rez_no.split("-")[1]) for r in self.rezervasyonlar]
        return f"ANT-{max(numaralar, default=1000) + 1}"

    def _kontrol_et(self, oda_no, giris, cikis, kisi, haric_rez_no=None, gecmise_izin=False, mevcut_oda=None):
        giris, cikis = self.tarihleri_dogrula(giris, cikis, gecmise_izin)
        kisi = self.kisi_dogrula(kisi)
        oda = self.oda_bul(oda_no)
        if oda.bakimda and oda.oda_no != mevcut_oda:
            raise GecersizGirisHatasi(f"Oda {oda.oda_no} bakımda, şu an rezervasyon alınamıyor.")
        if kisi > oda.kapasite:
            raise KapasiteHatasi(f"Oda {oda.oda_no} en fazla {oda.kapasite} kişilik.")
        if not self.oda_musait_mi(oda.oda_no, giris, cikis, haric_rez_no):
            raise CakismaHatasi(f"Oda {oda.oda_no} bu tarihlerde dolu. Başka tarih ya da oda seçin.")
        return oda, giris, cikis, kisi

    def rezervasyon_olustur(self, ad, soyad, telefon, oda_no, giris, cikis, kisi, ekstralar=()):
        musteri = Musteri(ad, soyad, telefon)
        oda, giris, cikis, kisi = self._kontrol_et(oda_no, giris, cikis, kisi)
        ekstralar = self.ekstralari_dogrula(ekstralar)
        toplam = self.ucret_detayi(oda.oda_no, giris, cikis, kisi, ekstralar)["toplam"]
        rez = Rezervasyon(self._yeni_rez_no(), musteri, oda.oda_no, giris, cikis, kisi, toplam,
                          ekstralar=ekstralar)
        self.rezervasyonlar.append(rez)
        self._kaydet()
        self.islem_kaydet("Rezervasyon oluşturuldu", f"{rez.rez_no}, oda {rez.oda_no}, "
                                                    f"{tarih_yaz(giris)} - {tarih_yaz(cikis)}")
        return rez

    def rezervasyon_bul(self, rez_no):
        rez_no = str(rez_no).strip().upper()
        if not rez_no:
            raise GecersizGirisHatasi("Rezervasyon numarası boş bırakılamaz.")
        if rez_no.isdigit():                    # "1001" yazılırsa "ANT-1001" olarak aranır
            rez_no = f"ANT-{rez_no}"
        for r in self.rezervasyonlar:
            if r.rez_no == rez_no:
                return r
        raise KayitBulunamadiHatasi(f"{rez_no} numaralı rezervasyon bulunamadı.")

    def rezervasyon_iptal(self, rez_no):
        """Sadece misafiri beklenen (henüz giriş yapmamış) rezervasyon iptal edilebilir."""
        rez = self.rezervasyon_bul(rez_no)
        if rez.durum == Rezervasyon.IPTAL:
            raise GecersizGirisHatasi("Bu rezervasyon zaten iptal edilmiş.")
        if rez.durum == Rezervasyon.KONAKLIYOR:
            raise GecersizGirisHatasi("Misafir şu an otelde. İptal yerine çıkış (check-out) yapılmalı.")
        if rez.durum == Rezervasyon.TAMAMLANDI:
            raise GecersizGirisHatasi("Tamamlanmış konaklama iptal edilemez.")
        rez.durum = Rezervasyon.IPTAL
        self._kaydet()
        self.islem_kaydet("Rezervasyon iptal edildi", rez.rez_no)
        return rez

    def rezervasyon_guncelle(self, rez_no, oda_no, giris, cikis, kisi):
        """Admin için: oda ya da tarih değişirse uygunluk yeniden kontrol edilir."""
        rez = self.rezervasyon_bul(rez_no)
        if rez.durum == Rezervasyon.IPTAL:
            raise GecersizGirisHatasi("İptal edilmiş rezervasyon güncellenemez.")
        if rez.durum == Rezervasyon.TAMAMLANDI:
            raise GecersizGirisHatasi("Tamamlanmış konaklama güncellenemez.")
        oda, giris, cikis, kisi = self._kontrol_et(oda_no, giris, cikis, kisi, haric_rez_no=rez.rez_no,
                                                   gecmise_izin=True, mevcut_oda=rez.oda_no)
        eski = f"oda {rez.oda_no}, {tarih_yaz(rez.giris)} - {tarih_yaz(rez.cikis)}, {rez.kisi} kişi"
        rez.oda_no, rez.giris, rez.cikis, rez.kisi = oda.oda_no, giris, cikis, kisi
        rez.toplam = self.ucret_detayi(oda.oda_no, giris, cikis, kisi, rez.ekstralar)["toplam"]
        self._kaydet()
        self.islem_kaydet("Rezervasyon güncellendi", f"{rez.rez_no}: {eski} -> oda {rez.oda_no}, "
                                                    f"{tarih_yaz(giris)} - {tarih_yaz(cikis)}, {kisi} kişi")
        return rez

    # ------------------------------------------------------------ giriş / çıkış (check-in / check-out)
    def misafir_giris_yap(self, rez_no):
        """Check-in: bekleyen rezervasyonun misafiri otele geldi. Giriş tarihinden önce yapılamaz."""
        rez = self.rezervasyon_bul(rez_no)
        if rez.durum != Rezervasyon.AKTIF:
            raise GecersizGirisHatasi(f"{rez.rez_no} için giriş yapılamaz, durumu: {rez.durum_yazisi}.")
        bugun = date.today()
        if bugun < rez.giris:
            raise TarihHatasi(f"Giriş tarihi {tarih_yaz(rez.giris)}. Erken giriş yapılamaz.")
        if bugun >= rez.cikis:
            raise TarihHatasi(f"Konaklama {tarih_yaz(rez.cikis)} tarihinde bitmiş, giriş yapılamaz.")
        rez.durum = Rezervasyon.KONAKLIYOR
        self._kaydet()
        self.islem_kaydet("Misafir giriş yaptı (check-in)", f"{rez.rez_no}, oda {rez.oda_no}")
        return rez

    def misafir_cikis_yap(self, rez_no):
        """Check-out: misafir ayrıldı. Erken ayrılırsa çıkış tarihi bugüne çekilir ve oda kalan günler için
        yeniden boşa çıkar (ücret iadesi yapılmaz, toplam değişmez)."""
        rez = self.rezervasyon_bul(rez_no)
        if rez.durum != Rezervasyon.KONAKLIYOR:
            raise GecersizGirisHatasi(f"{rez.rez_no} için çıkış yapılamaz, durumu: {rez.durum_yazisi}.")
        bugun = date.today()
        if bugun < rez.cikis:
            rez.cikis = max(bugun, rez.giris + timedelta(days=1))
        rez.durum = Rezervasyon.TAMAMLANDI
        self._kaydet()
        self.islem_kaydet("Misafir çıkış yaptı (check-out)", f"{rez.rez_no}, oda {rez.oda_no}")
        return rez

    def giris_cikis_listeleri(self, tarih=None):
        """Resepsiyon ekranı için: bugün giriş yapabilecekler, oteldekiler ve çıkışı gelmiş olanlar."""
        tarih = tarih or date.today()
        bekleyen = [r for r in self.rezervasyonlar
                    if r.durum == Rezervasyon.AKTIF and r.giris <= tarih < r.cikis]
        konaklayan = [r for r in self.rezervasyonlar if r.durum == Rezervasyon.KONAKLIYOR]
        return {"gelecek": sorted(bekleyen, key=lambda r: r.giris),
                "konaklayan": sorted(konaklayan, key=lambda r: r.cikis),
                "ayrilacak": [r for r in konaklayan if r.cikis <= tarih]}

    # ------------------------------------------------------------ rezervasyon fişi
    def rezervasyon_fisi(self, rez_no, otel_adi="Otel"):
        """Müşteriye gösterilen ve .txt olarak kaydedilebilen düz metin fiş (otel adını arayüz verir)."""
        rez = self.rezervasyon_bul(rez_no)
        try:
            oda = self.oda_bul(rez.oda_no)
            oda_metni = f"{oda.oda_no} - {oda.tip}"
            d = self.ucret_detayi(rez.oda_no, rez.giris, rez.cikis, rez.kisi, rez.ekstralar)
        except OtelHatasi:                  # oda sonradan silinmişse sadece toplam yazılır
            oda_metni, d = str(rez.oda_no), None

        def para(tutar):
            return f"{tutar:,.0f} TL".replace(",", ".")

        cizgi = "-" * 44
        satirlar = [otel_adi.upper().center(44), "Antalya".center(44), cizgi,
                    "REZERVASYON FİŞİ".center(44), cizgi,
                    f"{'Rezervasyon No':<18}: {rez.rez_no}", f"{'Durum':<18}: {rez.durum_yazisi}",
                    f"{'Misafir':<18}: {rez.musteri.tam_ad}", f"{'Telefon':<18}: {rez.musteri.telefon}",
                    f"{'Oda':<18}: {oda_metni}", f"{'Giriş':<18}: {tarih_yaz(rez.giris)}",
                    f"{'Çıkış':<18}: {tarih_yaz(rez.cikis)}", f"{'Gece / Kişi':<18}: {rez.gece} gece, {rez.kisi} kişi",
                    cizgi]
        if d:
            satirlar.append(f"{'Konaklama':<30}{para(d['normal_tutar']):>14}")
            if d["sezon_farki"]:
                satirlar.append(f"{f'Yaz sezonu farkı (%{SEZON_ZAMMI * 100:.0f})':<30}{para(d['sezon_farki']):>14}")
            if d["indirim"]:
                satirlar.append(f"{'7+ gece indirimi (%10)':<30}{'-' + para(d['indirim']):>14}")
            for ad, adet, tutar in d["ekstra_kalemleri"]:
                satirlar.append(f"{f'{ad} x{adet}':<30}{para(tutar):>14}")
            satirlar.append(cizgi)
        satirlar += [f"{'TOPLAM':<30}{para(rez.toplam):>14}", cizgi,
                     f"Düzenlenme: {datetime.now().strftime('%d.%m.%Y %H:%M')}",
                     "Sorgu ve iptal için numaranızı saklayın.", "İyi tatiller dileriz!"]
        return "\n".join(satirlar)

    def rezervasyon_ara(self, metin=""):
        """Rez no, ad soyad, telefon ya da oda no içinde arar. Boş metin = hepsi."""
        metin = str(metin).strip().lower()
        return [r for r in self.rezervasyonlar
                if metin in f"{r.rez_no} {r.musteri.tam_ad} {r.musteri.telefon} {r.oda_no}".lower()]

    # ------------------------------------------------------------ admin
    def _sifre_dogru_mu(self, sifre):
        ozet = sifre_ozeti(str(sifre), self._admin["tuz"])
        return hmac.compare_digest(ozet, self._admin["sifre_ozeti"])   # sabit sürede karşılaştırır

    def kilit_kalan_sure(self):
        """Giriş kilitliyse kalan saniye, değilse 0."""
        return max(0, int(self._kilit_bitis - time.monotonic() + 0.999))

    def admin_cikis(self, neden="Yönetici çıkış yaptı"):
        if self.oturum:
            self.islem_kaydet(neden)
        self.oturum = None

    def admin_giris(self, kullanici, sifre):
        """Doğruysa True, yanlışsa False döner. Arka arkaya EN_FAZLA_HATALI_GIRIS yanlış denemeden sonra
        KILIT_SURESI saniye boyunca GirisKilitliHatasi fırlatır (şifre tahminini zorlaştırır)."""
        kalan = self.kilit_kalan_sure()
        if kalan:
            self.islem_kaydet("Kilitliyken giriş denendi", f"kullanıcı adı: {str(kullanici)[:30]}")
            raise GirisKilitliHatasi(f"Çok fazla hatalı deneme. {kalan} saniye sonra tekrar deneyin.")
        # Kullanıcı adı yanlış olsa bile şifre özeti hesaplanır: iki durum da aynı sürede yanıt verir
        sifre_dogru = self._sifre_dogru_mu(sifre)
        if hmac.compare_digest(str(kullanici).strip(), self._admin["kullanici"]) and sifre_dogru:
            self._hatali_giris = 0
            self.oturum = self._admin["kullanici"]
            self.islem_kaydet("Yönetici giriş yaptı")
            return True
        self._hatali_giris += 1
        # Denenen şifre asla kaydedilmez, sadece kullanıcı adı (kısaltılmış) yazılır
        self.islem_kaydet("Hatalı yönetici girişi", f"kullanıcı adı: {str(kullanici)[:30]}")
        if self._hatali_giris >= EN_FAZLA_HATALI_GIRIS:
            self._hatali_giris = 0
            self._kilit_bitis = time.monotonic() + KILIT_SURESI
            self.islem_kaydet("Giriş kilitlendi", f"{KILIT_SURESI} saniye")
            raise GirisKilitliHatasi(f"{EN_FAZLA_HATALI_GIRIS} kez hatalı giriş yapıldı. "
                                     f"Güvenlik için giriş {KILIT_SURESI} saniye kilitlendi.")
        return False

    def sifre_degistir(self, eski_sifre, yeni_sifre, yeni_sifre_tekrar):
        """Yönetici şifresini değiştirir. Yeni şifre en az 8 karakter, harf ve rakam içermeli."""
        if not self._sifre_dogru_mu(eski_sifre):
            raise GecersizGirisHatasi("Mevcut şifre yanlış.")
        if yeni_sifre != yeni_sifre_tekrar:
            raise GecersizGirisHatasi("Yeni şifreler birbirini tutmuyor.")
        if len(yeni_sifre) < SIFRE_EN_KISA:
            raise GecersizGirisHatasi(f"Yeni şifre en az {SIFRE_EN_KISA} karakter olmalı.")
        if not (any(h.isalpha() for h in yeni_sifre) and any(h.isdigit() for h in yeni_sifre)):
            raise GecersizGirisHatasi("Yeni şifre en az bir harf ve bir rakam içermeli.")
        if any(h.isspace() for h in yeni_sifre):
            raise GecersizGirisHatasi("Şifre boşluk içeremez.")
        if yeni_sifre == eski_sifre:
            raise GecersizGirisHatasi("Yeni şifre eskisiyle aynı olamaz.")
        self._admin = admin_kaydi_olustur(self._admin["kullanici"], yeni_sifre)
        self.depo.yaz(ADMIN_DOSYASI, self._admin)
        self.islem_kaydet("Yönetici şifresi değiştirildi")

    def musterileri_getir(self):
        """Her rezervasyon bir satır: müşteri bilgisi + rez no + oda + tarihler."""
        return [{"ad": r.musteri.ad, "soyad": r.musteri.soyad, "telefon": r.musteri.telefon,
                 "rez_no": r.rez_no, "oda_no": r.oda_no, "giris": r.giris, "cikis": r.cikis,
                 "durum": r.durum} for r in self.rezervasyonlar]

    def doluluk(self, tarih):
        """Seçilen gece için {'dolu': [(oda, rez)], 'bos': [oda], 'bakimda': [oda], 'oran': yüzde}.
        Bakımdaki odalar ne dolu ne boş sayılır; doluluk oranı kullanılabilir odalara göre hesaplanır."""
        tarih = tarih if isinstance(tarih, date) else tarih_coz(tarih)
        dolu, bos, bakimda = [], [], []
        for oda in self.odalar:
            if oda.bakimda:
                bakimda.append(oda)
                continue
            rez = next((r for r in self.rezervasyonlar
                        if r.aktif_mi and r.oda_no == oda.oda_no and r.giris <= tarih < r.cikis), None)
            if rez:
                dolu.append((oda, rez))
            else:
                bos.append(oda)
        kullanilabilir = len(dolu) + len(bos)
        oran = round(100 * len(dolu) / kullanilabilir, 1) if kullanilabilir else 0
        return {"dolu": dolu, "bos": bos, "bakimda": bakimda, "oran": oran}

    def gunluk_hareketler(self, tarih):
        """Seçilen gün giriş yapacak ve çıkış yapacak aktif rezervasyonlar (admin özet ekranı için)."""
        tarih = tarih if isinstance(tarih, date) else tarih_coz(tarih)
        aktif = [r for r in self.rezervasyonlar if r.aktif_mi]
        return {"girisler": [r for r in aktif if r.giris == tarih],
                "cikislar": [r for r in aktif if r.cikis == tarih]}

    def istatistikler(self):
        aktif = [r for r in self.rezervasyonlar if r.aktif_mi]
        tip_sayilari, tip_gelirleri, oda_sayilari, aylik_gelir = {}, {}, {}, {}
        for r in aktif:
            oda_sayilari[r.oda_no] = oda_sayilari.get(r.oda_no, 0) + 1
            ay = tarih_yaz(r.giris)[3:]                  # "10.12.2026" -> "12.2026" (giriş ayına yazılır)
            aylik_gelir[ay] = aylik_gelir.get(ay, 0) + r.toplam
            try:
                tip = self.oda_bul(r.oda_no).tip
            except KayitBulunamadiHatasi:
                continue
            tip_sayilari[tip] = tip_sayilari.get(tip, 0) + 1
            tip_gelirleri[tip] = tip_gelirleri.get(tip, 0) + r.toplam
        aylik_gelir = dict(sorted(aylik_gelir.items(), key=lambda ay: (ay[0][3:], ay[0][:2])))
        return {
            "toplam_oda": len(self.odalar),
            "toplam_rezervasyon": len(self.rezervasyonlar),
            "aktif": len(aktif),
            "iptal": len(self.rezervasyonlar) - len(aktif),
            "musteri_sayisi": len({r.musteri.telefon for r in self.rezervasyonlar}),
            "gelir": sum(r.toplam for r in aktif),
            "en_cok_tercih_edilen_tip": max(tip_sayilari, key=tip_sayilari.get) if tip_sayilari else "-",
            # Ek istatistikler (ödevde önerilenler): sadece aktif rezervasyonlar sayılır
            "en_cok_rezervasyon_yapilan_oda": max(oda_sayilari, key=oda_sayilari.get) if oda_sayilari else "-",
            "tip_gelirleri": tip_gelirleri,     # {"Suit": 13000.0, ...}
            "aylik_gelir": aylik_gelir,         # {"12.2026": 25000.0, "01.2027": ...}
        }

    # ------------------------------------------------------------ otel imkanları
    @staticmethod
    def imkanlari_getir():
        return list(OTEL_IMKANLARI)

    # ------------------------------------------------------------ yorum ve öneri kutusu
    def _yorumlari_kaydet(self):
        self.depo.yaz(YORUM_DOSYASI, [y.to_dict() for y in self.yorumlar])

    def yorum_ekle(self, ad, tur, puan, metin):
        """Müşterinin yazdığı yorum/öneriyi doğrulayıp kaydeder. Aynı mesaj iki kez gönderilemez."""
        yeni_no = max((y.yorum_no for y in self.yorumlar), default=0) + 1
        yorum = Yorum(yeni_no, ad, tur, puan, metin, date.today())
        if self.yorumlar and self.yorumlar[-1].metin == yorum.metin:      # çift tıklama / tekrar gönderme
            raise GecersizGirisHatasi("Bu mesaj zaten gönderildi.")
        self.yorumlar.append(yorum)
        self._yorumlari_kaydet()
        self.islem_kaydet("Görüş/öneri gönderildi", f"#{yorum.yorum_no} {yorum.tur}")
        return yorum

    def yorumlari_getir(self, tur=None, sadece_yeni=False, metin=""):
        """En yeni en üstte. tur ('Öneri' vb.), sadece okunmamışlar ve metin araması ile süzülebilir."""
        metin = metni_temizle(metin).casefold()
        return [y for y in reversed(self.yorumlar)
                if tur in (None, "", "Tümü") or y.tur == tur
                if not sadece_yeni or y.yeni_mi
                if metin in f"{y.ad} {y.metin}".casefold()]

    def yorum_bul(self, yorum_no):
        try:
            yorum_no = int(str(yorum_no).strip().lstrip("#"))
        except ValueError:
            raise GecersizGirisHatasi("Yorum numarası tam sayı olmalı.")
        for yorum in self.yorumlar:
            if yorum.yorum_no == yorum_no:
                return yorum
        raise KayitBulunamadiHatasi(f"#{yorum_no} numaralı yorum bulunamadı.")

    def yorum_okundu_yap(self, yorum_no, okundu=True):
        yorum = self.yorum_bul(yorum_no)
        yorum.durum = Yorum.OKUNDU if okundu else Yorum.YENI
        self._yorumlari_kaydet()
        self.islem_kaydet("Yorum okundu işaretlendi" if okundu else "Yorum okunmadı yapıldı", f"#{yorum.yorum_no}")
        return yorum

    def yorum_sil(self, yorum_no):
        yorum = self.yorum_bul(yorum_no)
        self.yorumlar.remove(yorum)
        self._yorumlari_kaydet()
        self.islem_kaydet("Yorum silindi", f"#{yorum.yorum_no} {yorum.tur}")

    def yorum_ozeti(self):
        """Admin özeti: toplam, okunmamış, ortalama puan ve türlere göre sayılar."""
        tur_sayilari = {tur: 0 for tur in YORUM_TURLERI}
        for y in self.yorumlar:
            tur_sayilari[y.tur] = tur_sayilari.get(y.tur, 0) + 1
        return {
            "toplam": len(self.yorumlar),
            "yeni": sum(1 for y in self.yorumlar if y.yeni_mi),
            "ortalama_puan": round(sum(y.puan for y in self.yorumlar) / len(self.yorumlar), 1)
            if self.yorumlar else 0,
            "tur_sayilari": tur_sayilari,
        }
