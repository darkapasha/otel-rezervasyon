"""OtelSistemi: projenin beyni. Arayüzler sadece bu sınıfın metotlarını çağırır."""
from datetime import date

from hatalar import (CakismaHatasi, GecersizGirisHatasi, KapasiteHatasi,
                     KayitBulunamadiHatasi, TarihHatasi)
from modeller import Musteri, Oda, Rezervasyon, tarih_coz, tarih_yaz
from veri import JsonDeposu

ODALAR_DOSYASI = "odalar.json"
REZERVASYON_DOSYASI = "rezervasyonlar.json"
ADMIN_DOSYASI = "admin.json"

VARSAYILAN_ODALAR = (
    [{"oda_no": n, "tip": "Tek Kişilik", "kapasite": 1, "fiyat": 1500} for n in (101, 102, 103)]
    + [{"oda_no": n, "tip": "Çift Kişilik", "kapasite": 2, "fiyat": 2500} for n in (104, 105, 106)]
    + [{"oda_no": n, "tip": "Aile Odası", "kapasite": 4, "fiyat": 3800} for n in (201, 202, 203, 204)]
    + [{"oda_no": n, "tip": "Suit", "kapasite": 4, "fiyat": 6500} for n in (301, 1905)]
)
VARSAYILAN_ADMIN = {"kullanici": "admin", "sifre": "antalya07"}

INDIRIM_GECE = 7        # Salim'in ek özelliği: 7 gece ve üstüne
INDIRIM_ORANI = 0.10    # %10 indirim


class OtelSistemi:
    def __init__(self, depo=None):
        self.depo = depo or JsonDeposu()
        self.odalar = [Oda.from_dict(d) for d in self.depo.oku(ODALAR_DOSYASI, VARSAYILAN_ODALAR)]
        self.rezervasyonlar = [Rezervasyon.from_dict(d) for d in self.depo.oku(REZERVASYON_DOSYASI, [])]
        self._admin = self.depo.oku(ADMIN_DOSYASI, VARSAYILAN_ADMIN)

    # ------------------------------------------------------------ kaydetme
    def _kaydet(self):
        self.depo.yaz(ODALAR_DOSYASI, [o.to_dict() for o in self.odalar])
        self.depo.yaz(REZERVASYON_DOSYASI, [r.to_dict() for r in self.rezervasyonlar])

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
        return yeni

    def oda_guncelle(self, oda_no, tip, kapasite, fiyat):
        oda = self.oda_bul(oda_no)
        yeni = Oda(oda.oda_no, tip, kapasite, fiyat)   # önce doğrula, hata varsa hiçbir şey değişmez
        bugun = date.today()
        for r in self.rezervasyonlar:
            if r.aktif_mi and r.oda_no == oda.oda_no and r.cikis > bugun and r.kisi > yeni.kapasite:
                raise KapasiteHatasi(f"{r.rez_no} numaralı rezervasyon {r.kisi} kişilik, "
                                     f"kapasite {yeni.kapasite} kişiye düşürülemez.")
        oda.tip, oda.kapasite, oda.fiyat = yeni.tip, yeni.kapasite, yeni.fiyat
        self._kaydet()
        return oda

    def oda_sil(self, oda_no):
        oda = self.oda_bul(oda_no)
        bugun = date.today()
        if any(r.aktif_mi and r.oda_no == oda.oda_no and r.cikis > bugun for r in self.rezervasyonlar):
            raise GecersizGirisHatasi(f"{oda.oda_no} numaralı odanın aktif rezervasyonu var, silinemez.")
        self.odalar.remove(oda)
        self._kaydet()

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
                if o.kapasite >= kisi and self.oda_musait_mi(o.oda_no, giris, cikis)]

    # ------------------------------------------------------------ ücret
    def ucret_hesapla(self, oda_no, giris, cikis):
        """(gece, ara_toplam, indirim, toplam) döner. Onay özetinde dördü de gösterilir."""
        giris, cikis = self.tarihleri_dogrula(giris, cikis, gecmise_izin=True)
        oda = self.oda_bul(oda_no)
        gece = (cikis - giris).days
        ara_toplam = gece * oda.fiyat
        indirim = ara_toplam * INDIRIM_ORANI if gece >= INDIRIM_GECE else 0
        return gece, ara_toplam, indirim, ara_toplam - indirim

    # ------------------------------------------------------------ rezervasyon
    def _yeni_rez_no(self):
        numaralar = [int(r.rez_no.split("-")[1]) for r in self.rezervasyonlar]
        return f"ANT-{max(numaralar, default=1000) + 1}"

    def _kontrol_et(self, oda_no, giris, cikis, kisi, haric_rez_no=None, gecmise_izin=False):
        giris, cikis = self.tarihleri_dogrula(giris, cikis, gecmise_izin)
        kisi = self.kisi_dogrula(kisi)
        oda = self.oda_bul(oda_no)
        if kisi > oda.kapasite:
            raise KapasiteHatasi(f"Oda {oda.oda_no} en fazla {oda.kapasite} kişilik.")
        if not self.oda_musait_mi(oda.oda_no, giris, cikis, haric_rez_no):
            raise CakismaHatasi(f"Oda {oda.oda_no} bu tarihlerde dolu. Başka tarih ya da oda seçin.")
        return oda, giris, cikis, kisi

    def rezervasyon_olustur(self, ad, soyad, telefon, oda_no, giris, cikis, kisi):
        musteri = Musteri(ad, soyad, telefon)
        oda, giris, cikis, kisi = self._kontrol_et(oda_no, giris, cikis, kisi)
        toplam = self.ucret_hesapla(oda.oda_no, giris, cikis)[3]
        rez = Rezervasyon(self._yeni_rez_no(), musteri, oda.oda_no, giris, cikis, kisi, toplam)
        self.rezervasyonlar.append(rez)
        self._kaydet()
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
        rez = self.rezervasyon_bul(rez_no)
        if not rez.aktif_mi:
            raise GecersizGirisHatasi("Bu rezervasyon zaten iptal edilmiş.")
        rez.durum = Rezervasyon.IPTAL
        self._kaydet()
        return rez

    def rezervasyon_guncelle(self, rez_no, oda_no, giris, cikis, kisi):
        """Admin için: oda ya da tarih değişirse uygunluk yeniden kontrol edilir."""
        rez = self.rezervasyon_bul(rez_no)
        if not rez.aktif_mi:
            raise GecersizGirisHatasi("İptal edilmiş rezervasyon güncellenemez.")
        oda, giris, cikis, kisi = self._kontrol_et(oda_no, giris, cikis, kisi,
                                                   haric_rez_no=rez.rez_no, gecmise_izin=True)
        rez.oda_no, rez.giris, rez.cikis, rez.kisi = oda.oda_no, giris, cikis, kisi
        rez.toplam = self.ucret_hesapla(oda.oda_no, giris, cikis)[3]
        self._kaydet()
        return rez

    def rezervasyon_ara(self, metin=""):
        """Rez no, ad soyad, telefon ya da oda no içinde arar. Boş metin = hepsi."""
        metin = str(metin).strip().lower()
        return [r for r in self.rezervasyonlar
                if metin in f"{r.rez_no} {r.musteri.tam_ad} {r.musteri.telefon} {r.oda_no}".lower()]

    # ------------------------------------------------------------ admin
    def admin_giris(self, kullanici, sifre):
        return str(kullanici).strip() == self._admin["kullanici"] and sifre == self._admin["sifre"]

    def musterileri_getir(self):
        """Her rezervasyon bir satır: müşteri bilgisi + rez no + oda + tarihler."""
        return [{"ad": r.musteri.ad, "soyad": r.musteri.soyad, "telefon": r.musteri.telefon,
                 "rez_no": r.rez_no, "oda_no": r.oda_no, "giris": r.giris, "cikis": r.cikis,
                 "durum": r.durum} for r in self.rezervasyonlar]

    def doluluk(self, tarih):
        """Seçilen gece için {'dolu': [(oda, rez)], 'bos': [oda], 'oran': yüzde}."""
        tarih = tarih if isinstance(tarih, date) else tarih_coz(tarih)
        dolu, bos = [], []
        for oda in self.odalar:
            rez = next((r for r in self.rezervasyonlar
                        if r.aktif_mi and r.oda_no == oda.oda_no and r.giris <= tarih < r.cikis), None)
            if rez:
                dolu.append((oda, rez))
            else:
                bos.append(oda)
        oran = round(100 * len(dolu) / len(self.odalar), 1) if self.odalar else 0
        return {"dolu": dolu, "bos": bos, "oran": oran}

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
