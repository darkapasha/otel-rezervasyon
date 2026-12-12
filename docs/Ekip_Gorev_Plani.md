# Mini Otel Rezervasyon Sistemi: Ekip Görev Planı

12 Aralık 2026 · Ahmed Salim Otlu, Mustafa Yiğit Koçer, Ataberk Mataracı

## Genel bakış

Python ve Tkinter ile Antalya'da bir otelin rezervasyon sistemini yazıyoruz. Müşteri oda arayıp rezervasyon yapacak, sorgulayıp iptal edecek. Yönetici şifreyle girip odaları, rezervasyonları, müşterileri, doluluğu ve geliri yönetecek. Tüm veriler JSON dosyalarında saklanacak, program kapanıp açılınca kaybolmayacak.

Sunumlar 14 Aralık 2026 ile 1 Ocak 2027 arasındaki lab saatlerinde. Sıramızı bilmediğimiz için plan en kötü ihtimale, yani **14 Aralık Pazartesi**'ye göre yapıldı. Sıramız daha geç çıkarsa takvimdeki "Süre uzarsa" bölümüne geçiyoruz.

| Kişi | Görev | Dosyalar |
| --- | --- | --- |
| Ahmed Salim Otlu | Çekirdek mantık: sınıflar, JSON, tarih çakışması algoritması, ücret, istatistik. Rapor ve sunumu birleştirme | `hatalar.py`, `modeller.py`, `veri.py`, `sistem.py`, `main.py` |
| Mustafa Yiğit Koçer | Ana pencere, sayfa geçişi, tasarım ve müşteri paneli | `stil.py`, `arayuz_ana.py`, `arayuz_musteri.py`, `gorseller/` |
| Ataberk Mataracı | Yönetici girişi ve yönetici paneli (dashboard, oda, rezervasyon, müşteri, doluluk, grafik) | `arayuz_admin.py` |

Bu dokümanın kullanımı şöyle: herkes önce "Ortak kurulum" bölümünü yapar. Sonra "Ortak mimari" bölümündeki sınıf ve metot isimlerini olduğu gibi kullanır. En sonda kendi bölümüne geçer. Kutucukları bitirdikçe işaretleyin, kimin nerede olduğu buradan görülsün.

**En önemli kural:** sınıf ve metot isimleri bu dokümandakiyle birebir aynı olacak. Üç kişi aynı anda kod yazıyor; isimler tutmazsa birleştirme günü her şey patlar.

**İyi haber:** çekirdek kodun (model sınıfları, JSON katmanı, `OtelSistemi`) çalışan ilk hali ve arayüz iskeleti hazır, `otel-proje/iskelet/` klasöründe. Test edildi: rezervasyon, çakışma, iptal, kapasite, hatalı giriş ve dosyaya kaydetme çalışıyor. Yani kimse sıfırdan başlamıyor.

## Projemizin kimliği

Ödev herkese aynı verildiği için farkımızı tasarım ve kişiye özel ek özelliklerle yaratıyoruz. Ödevdeki kurallar aynen geçerli: oda tipleri, ekranlar ve gereksinimler değişmiyor.

- **Konum:** Antalya (Yiğit'in memleketi). Ana ekranda "Antalya" yazısı ve bir otel ya da deniz görseli.
- **Ad:** grup koyacak. Şimdilik `stil.py` içinde `OTEL_ADI = "Otel Adı Burada"`. Ad bulununca sadece o satır değişir, her ekran oradan okur.
- **Oda tipleri ödevdeki gibi:** Tek Kişilik, Çift Kişilik, Aile Odası, Suit.
- **Odalar (12 tane):** 101-103 tek kişilik, 104-106 çift kişilik, 201-204 aile odası, 301 ve **1905** suit. 1905 Ataberk'e (ve Hüseyin'e) selam olsun. 12 oda olduğu için doluluk yüzdeleri kolay okunur.
- **Rezervasyon numarası:** `ANT-1001`, `ANT-1002` biçiminde. Küçük ama hemen "bizim proje" olduğu anlaşılır.
- **Renkler Antalya'dan:** deniz mavisi `#0E7490` (başlıklar), kum beji `#FAF3E3` (arka plan), portakal turuncusu `#F28C28` (butonlar). Admin panelinde üst bar koyu lacivert `#1E293B`, böylece müşteri panelinden görsel olarak ayrılır (ödev bunu istiyor).
- **Ekip sohbetinden:** geliştirme sırasında test müşterilerine CS haritası isimleri verilebilir (Dust Yılmaz, Mirage Kaya). Teslimden önce gerçekçi isimlerle değiştirilir.

### Kişiye özel ek özellikler

Ödevin "isteğe bağlı ek özellikler" listesinden her birimize bir tane seçtik. Sunumda herkesin anlatacak kendi özelliği olur. **Temel gereksinimler bitmeden ek özelliğe başlanmaz.**

| Kişi | Ek özellik | Nerede görünür | Durum |
| --- | --- | --- | --- |
| Salim | 7 gece ve üstü konaklamada %10 indirim | Ücret hesabı, onay özeti | İskelette hazır |
| Yiğit | Oda tipine göre filtre (Combobox) | Müşteri oda arama | İskelette hazır, tasarımı Yiğit'te |
| Ataberk | Matplotlib ile doluluk grafiği | Admin paneli, "Grafik" sekmesi | Kod örneği 3.8'de |

## Ortak kurulum (herkes yapacak)

Karar: **Python 3.12 veya daha yeni + VS Code + Git/GitHub.** Ek kütüphane yok; Tkinter ve JSON Python'un içinde geliyor. Tek istisna Matplotlib (sadece grafik için, kurulu değilse program yine çalışır).

### Adım 1: Python

1. python.org/downloads adresinden en güncel Python 3 sürümünü indirin.
2. **Windows'ta kurulumun ilk ekranında en alttaki "Add python.exe to PATH" kutusunu işaretleyin.** Bunu unutmak en sık yapılan hata.
3. "Install Now" deyin.

Kontrol: Komut İstemi'ni (cmd) açın, `python --version` yazın. `Python 3.12.x` ya da daha yeni bir sürüm görmelisiniz. Mac'te komut `python3 --version`.

### Adım 2: Tkinter testi

Komut İstemi'ne şunu yazın:

```
python -m tkinter
```

Küçük bir pencere açılmalı ve içinde "This is Tcl/Tk version 8.6" yazmalı. Açıldıysa Tkinter hazır. Ekran görüntüsünü gruba atın.

### Adım 3: VS Code

1. code.visualstudio.com adresinden indirip kurun.
2. Sol menüde Extensions (dört kare simgesi) → "Python" yazın → Microsoft'un Python eklentisini kurun.
3. Sağ alttaki Python sürümüne tıklayıp Adım 1'de kurduğunuz sürümü seçin.

PyCharm kullanmak isteyen kullanabilir, ama dokümandaki adımlar VS Code'a göre.

### Adım 4: Git ve GitHub

1. git-scm.com adresinden Git'i kurun (her şeye varsayılan "Next").
2. github.com'da hesabınız yoksa açın, kullanıcı adınızı gruba yazın.
3. Salim `otel-rezervasyon` adında **private** bir repo açar, Settings → Collaborators'tan Yiğit'i ve Ataberk'i ekler. Gelen daveti e-postadan kabul edin.
4. VS Code'da `Ctrl+Shift+P` → "Git: Clone" → repo adresini yapıştırın → bir klasör seçin. Bittiğinde "Open" deyin.

Git komutları yerine VS Code'un sol menüsündeki Source Control (dallanan çizgi simgesi) kullanılabilir:

- **Kod almak (Pull):** Source Control → üç nokta → Pull. **Her çalışmaya başlamadan önce mutlaka Pull.**
- **Kod göndermek:** değiştirdiğiniz dosyaların yanındaki `+` → üstteki kutuya kısa bir mesaj ("Oda arama formu eklendi") → Commit → Sync Changes.

### Adım 5: Matplotlib (Ataberk için zorunlu, diğerleri isterse)

```
python -m pip install matplotlib
```

Kontrol: `python -c "import matplotlib; print(matplotlib.__version__)"` bir sürüm numarası yazmalı.

### Adım 6: Kurulum testi

Repoyu klonladıktan sonra VS Code'da üst menüden Terminal → New Terminal ile terminal açın ve:

```
python main.py
```

Bitti sayılması için: otel adı, "Antalya", "Müşteri Paneli" ve "Yönetici Girişi" butonları olan bir pencere açılmalı. Ayrıca proje klasöründe `data/` klasörü ve içinde üç JSON dosyası oluşmuş olmalı. Ekran görüntüsünü gruba atın.

### Sık hatalar

- `'python' is not recognized` → Adım 1'deki PATH kutusu işaretlenmemiş. Python'u kaldırıp tekrar kurun ve kutuyu işaretleyin, ya da `py main.py` deneyin.
- `ModuleNotFoundError: No module named 'sistem'` → `main.py`'yi proje klasörünün dışından çalıştırıyorsunuz. Terminalde `cd` ile proje klasörüne geçin.
- `ModuleNotFoundError: No module named 'tkinter'` (Linux) → `sudo apt install python3-tk`.
- `ModuleNotFoundError: No module named 'matplotlib'` → Adım 5. Program bu durumda da açılır, sadece grafik sekmesi uyarı gösterir.
- VS Code yanlış Python'u kullanıyor → sağ alttaki sürüme tıklayıp doğru olanı seçin.

## Projenin klasör yapısı

```
otel-rezervasyon/
  main.py               programı başlatır                         (Salim)
  hatalar.py            kendi hata sınıflarımız                   (Salim)
  modeller.py           Oda, Musteri, Rezervasyon sınıfları       (Salim)
  veri.py               JSON okuma ve güvenli yazma               (Salim)
  sistem.py             OtelSistemi: tüm iş mantığı               (Salim)
  stil.py               renkler, yazı tipleri, otel adı           (Yiğit)
  arayuz_ana.py         Uygulama penceresi, BasePanel, AnaEkran   (Yiğit)
  arayuz_musteri.py     MusteriPaneli                             (Yiğit)
  arayuz_admin.py       AdminGiris, AdminPaneli                   (Ataberk)
  gorseller/            otel görselleri (PNG)                     (Yiğit)
  data/                 programın kayıt klasörü, program kendisi oluşturur
    odalar.json
    rezervasyonlar.json
    admin.json
  test_sistem.py        arayüzsüz hızlı test                      (Salim)
  README.md             nasıl çalıştırılır, admin şifresi
```

`data/` klasörü GitHub'a **yüklenir**, çünkü ödev JSON dosyalarının da teslim edilmesini istiyor. Teslimden önce içindeki test kayıtları temizlenip birkaç gerçekçi örnek rezervasyon bırakılır.

Dosya yolları her zaman `veri.py`'deki gibi `Path(__file__).parent / "data"` ile kurulur. `C:\Users\Salim\...` gibi kendi bilgisayarınıza özel bir yol **asla** yazılmaz; ödevde "başka bir bilgisayarda çalışma" açıkça puanlanıyor.

## Veri saklama: JSON dosyaları

Karar: tüm kayıtlar JSON dosyalarında. Ödev JSON ya da CSV'ye izin veriyor; JSON bizim için açık ara daha iyi.

| | JSON | CSV |
| --- | --- | --- |
| Yapı | Python sözlükleriyle birebir aynı: `json.load` sözlük listesi verir | Her satır düz metin, sütunları elle eşleştirmek gerekir |
| Okuma kodu | `json.load(f)` tek satır | `csv.DictReader`, sayıları elle `int()`'e çevirmek gerekir |
| Türkçe karakter | `ensure_ascii=False` ile dosyada düzgün görünür | Excel'de açınca bozulabilir |
| Sunumda | VS Code'da açınca okunaklı, girintili | Düz satırlar |

Nasıl çalışıyor:

- Üç dosya var: `odalar.json`, `rezervasyonlar.json`, `admin.json`.
- Program açılınca `OtelSistemi` bu dosyaları bir kere okur, sözlükleri `Oda` ve `Rezervasyon` nesnelerine çevirir (`from_dict`).
- Bir şey değişince (rezervasyon, iptal, oda ekleme, güncelleme, silme) dosyaların tamamı yeniden yazılır (`to_dict`). Veri küçük, bir saniyeden kısa sürer.
- Program ilk açıldığında dosyalar yoksa varsayılan 12 oda ve admin bilgisiyle oluşturulur.
- Yazma önce geçici bir `.tmp` dosyasına yapılır, sonra asıl dosyanın yerine konur. Yazarken program kapanırsa eski dosya bozulmaz. Raporda anlatmak için güzel bir detay.

`rezervasyonlar.json` şuna benzer:

```json
[
  {
    "rez_no": "ANT-1001",
    "ad": "Ayşe",
    "soyad": "Yılmaz",
    "telefon": "05551234567",
    "oda_no": 104,
    "giris": "22.12.2026",
    "cikis": "27.12.2026",
    "kisi": 2,
    "gece": 5,
    "toplam": 12500.0,
    "durum": "aktif"
  }
]
```

Tarihler her yerde `GG.AA.YYYY` metni. Durum sadece `"aktif"` ya da `"iptal"`. İptal edilen rezervasyon silinmez, durumu değişir; böylece iptal sayısı istatistikte görünür.

`admin.json`: `{"kullanici": "admin", "sifre": "antalya07"}`. Hocaya README'de yazılır.

## Ortak mimari: herkesin uyacağı sınıflar

Bu bölümdeki sınıflar projenin "sözleşmesi". Hepsi iskelette hazır. Kimse bu dosyalardaki sınıf adlarını, metot adlarını ve parametreleri gruba sormadan değiştirmez.

Veri akışı tek yönlü: **Arayüz → `OtelSistemi` → model sınıfları → `JsonDeposu` → JSON dosyası.** Arayüz JSON'a, tarih hesabına ya da `rezervasyonlar` listesine kendisi dokunmaz; sadece `self.sistem.<metot>()` çağırır. Hata olursa `OtelSistemi` bir `OtelHatasi` fırlatır, arayüz yakalayıp `hata_goster(e)` ile gösterir. Böylece bütün hata mesajları tek yerde yazılmış olur ve program hiçbir hatalı girişte kapanmaz.

### hatalar.py

Kendi hata sınıflarımız. Hepsi `OtelHatasi`'ndan türüyor (inheritance), arayüz sadece onu yakalayarak hepsini yakalamış olur. Mesajlar Türkçe ve kullanıcıya doğrudan gösterilebilir.

```python
"""Projedeki tüm hata sınıfları. Mesajlar Türkçe ve kullanıcıya doğrudan gösterilebilir."""


class OtelHatasi(Exception):
    """Tüm hatalarımızın atası. Arayüz sadece bunu yakalayarak hepsini yakalamış olur."""


class GecersizGirisHatasi(OtelHatasi):
    """Kullanıcı boş, harf yerine sayı, negatif değer gibi hatalı bir şey girdi."""


class TarihHatasi(GecersizGirisHatasi):
    """Tarih biçimi yanlış ya da çıkış tarihi girişten önce/aynı gün."""


class KapasiteHatasi(OtelHatasi):
    """Kişi sayısı oda kapasitesini aşıyor."""


class CakismaHatasi(OtelHatasi):
    """Oda seçilen tarihlerde başka bir aktif rezervasyonla çakışıyor."""


class KayitBulunamadiHatasi(OtelHatasi):
    """Olmayan oda ya da rezervasyon numarası."""


class VeriHatasi(OtelHatasi):
    """JSON dosyası okunamadı ya da yazılamadı."""
```

### modeller.py

`Oda`, `Musteri`, `Rezervasyon` sınıfları. Alanlar property ile korunuyor (encapsulation): geçersiz fiyat, kapasite ya da oda tipi nesneye hiç giremez. `to_dict` / `from_dict` JSON'a çevirme ve geri okuma için. Gece sayısı saklanmaz, her zaman tarihlerden hesaplanır.

```python
"""Oda, Musteri ve Rezervasyon sınıfları. JSON'a çevirme (to_dict) ve geri okuma (from_dict) burada."""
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
        if deger <= 0:
            raise GecersizGirisHatasi("Gecelik fiyat sıfırdan büyük olmalı.")
        self._fiyat = deger

    def to_dict(self):
        return {"oda_no": self.oda_no, "tip": self.tip, "kapasite": self.kapasite, "fiyat": self.fiyat}

    @classmethod
    def from_dict(cls, d):
        return cls(d["oda_no"], d["tip"], d["kapasite"], d["fiyat"])

    def __str__(self):
        return f"Oda {self.oda_no} ({self.tip}, {self.kapasite} kişi, {self.fiyat:.0f} TL)"

    def __eq__(self, diger):
        return isinstance(diger, Oda) and diger.oda_no == self.oda_no


class Musteri:
    def __init__(self, ad, soyad, telefon):
        self.ad = _bos_olamaz(ad, "Ad")
        self.soyad = _bos_olamaz(soyad, "Soyad")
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
```

### veri.py

```python
"""JSON dosyalarını okuyan ve güvenli şekilde yazan sınıf. Dosyalara sadece bu sınıf dokunur."""
import json
import os
from pathlib import Path

from hatalar import VeriHatasi

# data klasörü her zaman bu dosyanın yanında aranır; başka bilgisayarda da çalışır
VERI_KLASORU = Path(__file__).resolve().parent / "data"


class JsonDeposu:
    def __init__(self, klasor=VERI_KLASORU):
        self.klasor = Path(klasor)
        self.klasor.mkdir(parents=True, exist_ok=True)

    def oku(self, dosya_adi, varsayilan):
        """Dosya yoksa varsayılanı yazar ve onu döner."""
        yol = self.klasor / dosya_adi
        if not yol.exists():
            self.yaz(dosya_adi, varsayilan)
            return varsayilan
        try:
            with open(yol, "r", encoding="utf-8") as f:
                return json.load(f)
        except json.JSONDecodeError as e:
            raise VeriHatasi(f"{dosya_adi} bozuk (satır {e.lineno}). Dosyayı düzeltin ya da silin.")
        except OSError as e:
            raise VeriHatasi(f"{dosya_adi} okunamadı: {e}")

    def yaz(self, dosya_adi, veri):
        """Önce geçici dosyaya yazar, sonra yerine koyar: yazarken program kapanırsa eski dosya bozulmaz."""
        yol = self.klasor / dosya_adi
        gecici = yol.with_suffix(".tmp")
        try:
            with open(gecici, "w", encoding="utf-8") as f:
                json.dump(veri, f, ensure_ascii=False, indent=2)
            os.replace(gecici, yol)
        except OSError as e:
            raise VeriHatasi(f"{dosya_adi} kaydedilemedi: {e}")
        finally:
            if gecici.exists():
                gecici.unlink()
```

### sistem.py: OtelSistemi

Projenin beyni. Arayüzlerin çağıracağı metotlar şunlar:

| Metot | Ne döner | Kim kullanır |
| --- | --- | --- |
| `odalari_getir(tip=None)` | `Oda` listesi (tip verilirse filtreli) | Yiğit, Ataberk |
| `oda_bul(oda_no)` | `Oda` | Yiğit, Ataberk |
| `uygun_odalari_bul(giris, cikis, kisi, tip=None)` | uygun `Oda` listesi | Yiğit |
| `ucret_hesapla(oda_no, giris, cikis)` | `(gece, ara_toplam, indirim, toplam)` | Yiğit (onay özeti) |
| `rezervasyon_olustur(ad, soyad, telefon, oda_no, giris, cikis, kisi)` | yeni `Rezervasyon` | Yiğit |
| `rezervasyon_bul(rez_no)` | `Rezervasyon` | Yiğit, Ataberk |
| `rezervasyon_iptal(rez_no)` | `Rezervasyon` | Yiğit, Ataberk |
| `rezervasyon_guncelle(rez_no, oda_no, giris, cikis, kisi)` | güncel `Rezervasyon` | Ataberk |
| `rezervasyon_ara(metin)` | `Rezervasyon` listesi (rez no, ad, telefon, oda no içinde arar) | Ataberk |
| `admin_giris(kullanici, sifre)` | `True` / `False` | Ataberk |
| `oda_ekle(oda_no, tip, kapasite, fiyat)` | yeni `Oda` | Ataberk |
| `oda_guncelle(oda_no, tip, kapasite, fiyat)` | güncel `Oda` | Ataberk |
| `oda_sil(oda_no)` | yok | Ataberk |
| `musterileri_getir()` | sözlük listesi (ad, soyad, telefon, rez no, oda, tarihler, durum) | Ataberk |
| `doluluk(tarih)` | `{"dolu": [(oda, rez)], "bos": [oda], "oran": 75.0}` | Ataberk |
| `istatistikler()` | toplam oda, toplam/aktif/iptal rezervasyon, müşteri sayısı, gelir, en çok tercih edilen tip | Ataberk |

Tarih parametreleri `"10.11.2026"` metni olarak verilebilir; Entry kutusundan gelen değeri olduğu gibi gönderin, doğrulamayı `OtelSistemi` yapar. Kişi sayısı da metin olarak gelebilir ("iki" yazılırsa `GecersizGirisHatasi` döner).

Kullanım örneği (Yiğit'in kodunda):

```python
try:
    rez = self.sistem.rezervasyon_olustur(ad, soyad, telefon, oda_no, giris, cikis, kisi)
    messagebox.showinfo("Başarılı", f"Rezervasyon numaranız: {rez.rez_no}")
except Exception as e:
    hata_goster(e)
```

`sistem.py`'nin tamamı iskelette. Algoritmanın kalbi şu iki metot:

```python
def cakisiyor_mu(self, giris, cikis):          # Rezervasyon sınıfında
    """Bu rezervasyon [giris, cikis) aralığıyla çakışıyor mu? Çıkış günü yeni giriş yapılabilir."""
    return self.aktif_mi and giris < self.cikis and cikis > self.giris

def oda_musait_mi(self, oda_no, giris, cikis, haric_rez_no=None):   # OtelSistemi'nde
    for r in self.rezervasyonlar:
        if r.oda_no == int(oda_no) and r.rez_no != haric_rez_no and r.cakisiyor_mu(giris, cikis):
            return False
    return True
```

Ödevdeki örnekle: oda 10-15 Kasım dolu. 12-17 Kasım için `12 < 15` ve `17 > 10`, ikisi de doğru → çakışma, reddedilir. 15-18 Kasım için `15 < 15` yanlış → çakışma yok, kabul edilir (ilk müşteri 15'inde çıkıyor). `haric_rez_no`, admin bir rezervasyonu güncellerken rezervasyonun kendisiyle çakışmasını engeller.

### arayuz_ana.py: arayüz sözleşmesi

Her sayfa `BasePanel`'den türer ve `(uygulama, sistem)` alır. Sayfa her açıldığında `yenile()` çağrılır; tablolar orada doldurulur. Sayfa geçişi için sadece `self.uygulama.goster("ana")` yazılır. Sayfa adları: `"ana"`, `"musteri"`, `"admin_giris"`, `"admin"`.

```python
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
```

### main.py

```python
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
```

Henüz yazılmamış paneller programı bozmasın diye `try/except ImportError` var: ilk gün sadece ana ekran açılır, paneller eklendikçe butonları çalışmaya başlar.

## Not kriterleri: hangisi nerede, kimde

Hocanın her maddesi en az iki yerde karşılanıyor. Sunumda bu tabloyu gösterip her satır için ilgili dosyayı açmak en kolay anlatım yolu.

| Kriter | Puan | Nerede | Sorumlu |
| --- | --- | --- | --- |
| OOP ve kod organizasyonu | 15 | Aşağıdaki OOP tablosu; her dosyanın tek bir işi var | Herkes |
| Müşteri paneli ve rezervasyon | 15 | `MusteriPaneli`: listeleme, arama, rezervasyon, özet, sorgulama, iptal | Yiğit |
| Yönetici paneli | 15 | `AdminGiris`, `AdminPaneli`: 6 sekme | Ataberk |
| Rezervasyon algoritması ve tarih çakışması | 15 | `Rezervasyon.cakisiyor_mu`, `OtelSistemi.oda_musait_mi`, `uygun_odalari_bul`, `_kontrol_et` | Salim |
| Tkinter arayüzü | 10 | Frame ile sayfa geçişi, Treeview + Scrollbar, Combobox, Notebook, Messagebox, görseller | Yiğit, Ataberk |
| Dosya işlemleri (JSON) | 10 | `JsonDeposu`: okuma, güvenli yazma, bozuk dosya yakalama; her değişiklikte kayıt | Salim |
| Hata kontrolleri | 5 | 7 hata sınıfı, `hata_goster`, hiçbir girişte program kapanmıyor | Herkes |
| Proje raporu | 5 | "Rapor ve sunum" bölümü | Herkes, birleştirme Salim |
| Kod hâkimiyeti | 10 | Herkes kendi dosyasını ve `OtelSistemi`'nin ana metotlarını anlatabilmeli | Herkes |

OOP maddesi tek başına 15 puan, o yüzden ayrıntısı:

| OOP kavramı | Projede nerede |
| --- | --- |
| Sınıf ve nesne | `Oda`, `Musteri`, `Rezervasyon`, `JsonDeposu`, `OtelSistemi`, `Uygulama`, `AnaEkran`, `MusteriPaneli`, `AdminGiris`, `AdminPaneli`, 7 hata sınıfı |
| Constructor (`__init__`) | Her sınıfta; panellerde `super().__init__(...)` zinciri |
| Encapsulation | `Oda` alanları `@property` + setter ile korunuyor; `_admin` dışarıdan okunmuyor; JSON'a sadece `JsonDeposu` dokunuyor |
| Inheritance | Tüm hatalar → `OtelHatasi` → `Exception`; tüm sayfalar → `BasePanel` → `tk.Frame`; `Uygulama` → `tk.Tk` |
| Override / polymorphism | Her panel `yenile()`'yi kendine göre yazar, `Uygulama.goster` hangisi olduğunu bilmeden çağırır; `__str__`, `__eq__` |
| Composition | `Rezervasyon` içinde bir `Musteri` nesnesi; `OtelSistemi` içinde `JsonDeposu` |
| Class method / static method | `from_dict` (`@classmethod`), `tarihleri_dogrula`, `kisi_dogrula` (`@staticmethod`) |
| Sözlük ve liste | JSON verisi sözlük listesi; `istatistikler()` sözlük döner; `tip_sayilari` sayacı |

## Yapay zeka ile çalışma (herkes okusun)

Kodu yapay zeka asistanınız (Claude, ChatGPT, Copilot) yazacak. Her görevin altında **🤖 Yapay zekaya yapıştır** kutusu var. Her kutu tek başına yeterli, uzun ve eksiksiz bir prompt: projeyi, kuralları, kullanılacak metotları ve yapılacak işi anlatıyor.

Nasıl kullanılır:

1. Kendi bölümünüzdeki kutuları **sırayla** kullanın (ör. Yiğit 2.1, 2.2, 2.3...).
2. Kutudaki metnin tamamını kopyalayın. En altta "DOSYALARIM" kısmında hangi dosyaların istendiği yazıyor: her dosya adının altına o dosyanın **güncel** içeriğini yapıştırın (ya da dosyaları sohbete ekleyin). Gönderin.
3. Asistan dosyanın tamamını verecek. Kendi dosyanızın içini silip onu yapıştırın, kaydedin, `python main.py` ile çalıştırın, "Nasıl denerim" listesini deneyin.
4. Çalışıyorsa Commit + Push, sonra sıradaki kutu. Çalışmıyorsa aşağıdaki "Hata aldım" promptunu aynı sohbette gönderin.
5. Asistanın cevabın sonunda yazdığı 3 sunum sorusunu okuyun; hoca kodu size soracak.
6. Asistan "Salim'den iste" diye bir şey yazarsa gruba yazın.

**Hata aldım** (aynı sohbette gönder):

```text
Verdiğin kodu yapıştırdım ve çalıştırınca şu hatayı aldım. Hatanın nedenini 2 cümleyle açıkla, sonra düzeltilmiş dosyanın TAMAMINI ver (yarım kod yok). İsimleri değiştirme, başka dosyaya dokunma.
HATA (kırmızı yazının tamamı):
<yapıştır>
DOSYAMIN ŞU ANKİ HALİ:
<yapıştır>
```

**Yanlış çalışıyor** (aynı sohbette gönder):

```text
Kod hata vermiyor ama şöyle davranıyor: <ne oluyor>. Olması gereken: <ne olmalı>. Nedenini açıkla ve düzeltilmiş dosyanın TAMAMINI ver.
DOSYAMIN ŞU ANKİ HALİ:
<yapıştır>
```

**Pull yaptım, conflict çıktı:**

```text
Git Pull yaptım ve aşağıdaki dosyada conflict çıktı (<<<<<<< ve >>>>>>> işaretli). İki tarafı da koruyarak dosyanın birleşmiş, çalışan TAMAMINI ver ve hangi kısmın kimden geldiğini kısaca açıkla.
<dosyanın tamamını yapıştır>
```

## Görev 1: Ahmed Salim Otlu (çekirdek mantık ve veri katmanı)

Salim üç şey teslim ediyor: herkesin kullandığı ortak sınıflar, JSON veri katmanı ve rezervasyon algoritması. Rapor ve sunumu birleştirmek de sende. İskelet hazır olduğu için asıl iş: kodu baştan sona anlamak, test etmek, eksikleri tamamlamak ve raporun teknik bölümlerini yazmak.

### 1.1 İskeleti repoya koy (12 Aralık gece, öncelik 1)

Repo açıldı ve iskelet yüklendi: https://github.com/darkapasha/otel-rezervasyon. Bu adım için prompt gerekmiyor.

Yiğit ve Ataberk bunu beklemeden ilerleyemez.

- [ ] GitHub'da private `otel-rezervasyon` reposunu aç, Yiğit ve Ataberk'i ekle.
- [x] `otel-proje/iskelet/` içindeki dosyaları repoya koy, `python main.py` ile ana ekranın açıldığını gör.
- [x] `.gitignore` dosyası ekle, içine `__pycache__/` ve `*.tmp` yaz.
- [ ] Commit and Push, gruba "iskelet hazır, Pull yapın" yaz.

### 1.2 Kodu anla (12 Aralık gece / 13 Aralık sabah)

Hoca algoritmayı sana soracak. Şu soruların cevabını kendi cümlelerinle verebilmelisin:

- [ ] Bir oda neden 12-17 Kasım'a verilmiyor ama 15-18 Kasım'a veriliyor? (`cakisiyor_mu`)
- [ ] Gece sayısı nasıl hesaplanıyor, neden JSON'daki `gece` alanına güvenilmiyor? (`Rezervasyon.gece` property'si)
- [ ] Rezervasyon numarası nasıl benzersiz oluyor? (`_yeni_rez_no`: en büyük numara + 1)
- [ ] Admin bir rezervasyonun tarihini değiştirince neden kendi kendisiyle çakışmıyor? (`haric_rez_no`)
- [ ] İptal edilen rezervasyon neden gelire ve doluluğa girmiyor? (`aktif_mi`)
- [ ] Yazarken program kapanırsa JSON neden bozulmuyor? (`.tmp` + `os.replace`)


**🤖 Yapay zekaya yapıştır** (promptu kopyala, en alttaki dosya adlarının altına o dosyaların güncel içeriğini yapıştır ya da dosyaları ekle, gönder. Gelen kodu dosyaya yapıştır, `python main.py` ile dene, çalışıyorsa Commit + Push):

```text
Sen deneyimli bir Python ve Tkinter geliştiricisisin. Bu işi baştan sona SEN yapacaksın: ben sadece verdiğin kodu dosyaya yapıştırıp çalıştıracağım. Yarım kod, "buraya kendin ekle", "..." ya da "geri kalanı aynı" YAZMA.

PROJE: Üniversite "Bilgisayar Programlama 2" dersi için 3 kişilik ekip olarak "Mini Otel Rezervasyon Sistemi" yazıyoruz. Otel Antalya'da. Ben Salim (Ahmed Salim Otlu); görevim: çekirdek mantık ve veri katmanı. Benim dosyalarım: hatalar.py, modeller.py, veri.py, sistem.py, main.py, test_sistem.py.

PROJENİN YAPISI (bunlar hazır ve çalışıyor, isimlerini değiştirme):
- Python 3.12+, sadece Tkinter (ttk dahil) ve standart kütüphane. Tek istisna: admin panelinde isteğe bağlı Matplotlib. Pillow, customtkinter vb. KULLANMA.
- Veriler data/ klasöründe JSON (odalar.json, rezervasyonlar.json, admin.json). Dosyalara sadece veri.py içindeki JsonDeposu dokunur.
- Tüm iş mantığı sistem.py içindeki OtelSistemi sınıfında. Metotları: odalari_getir(tip=None), oda_bul(oda_no), oda_ekle(oda_no, tip, kapasite, fiyat), oda_guncelle(oda_no, tip, kapasite, fiyat), oda_sil(oda_no), uygun_odalari_bul(giris, cikis, kisi, tip=None), ucret_hesapla(oda_no, giris, cikis) -> (gece, ara_toplam, indirim, toplam), rezervasyon_olustur(ad, soyad, telefon, oda_no, giris, cikis, kisi), rezervasyon_bul(rez_no), rezervasyon_iptal(rez_no), rezervasyon_guncelle(rez_no, oda_no, giris, cikis, kisi), rezervasyon_ara(metin), admin_giris(kullanici, sifre) -> bool, musterileri_getir() -> sözlük listesi (ad, soyad, telefon, rez_no, oda_no, giris, cikis, durum), doluluk(tarih) -> {"dolu": [(oda, rez)], "bos": [oda], "oran": yüzde}, istatistikler() -> {toplam_oda, toplam_rezervasyon, aktif, iptal, musteri_sayisi, gelir, en_cok_tercih_edilen_tip}.
- modeller.py: Oda (oda_no, tip, kapasite, fiyat), Musteri (ad, soyad, telefon, tam_ad), Rezervasyon (rez_no, musteri, oda_no, giris, cikis, kisi, toplam, durum, gece, aktif_mi, cakisiyor_mu), ODA_TIPLERI, tarih_coz(metin), tarih_yaz(gun). Tarihler arayüzde GG.AA.YYYY metni, içeride date.
- hatalar.py: OtelHatasi ve alt sınıfları (GecersizGirisHatasi, TarihHatasi, KayitBulunamadiHatasi, VeriHatasi...). OtelSistemi hatalı her durumda bunlardan birini fırlatır.
- arayuz_ana.py: Uygulama(tk.Tk) penceresi (sayfa_ekle, goster("ana" / "musteri" / "admin_giris" / "admin")), BasePanel(tk.Frame) (self.uygulama, self.sistem, yenile(), buton(ebeveyn, yazi, komut)), AnaEkran, hata_goster(hata) fonksiyonu.
- stil.py: OTEL_ADI, RENKLER (deniz #0E7490, kum #FAF3E3, portakal #F28C28, lacivert #1E293B, yazi, beyaz), FONTLAR (baslik, alt_baslik, normal).
- 12 oda: 101-103 Tek Kişilik, 104-106 Çift Kişilik, 201-204 Aile Odası, 301 ve 1905 Suit. Rezervasyon no ANT-1001 biçiminde. 7+ gece %10 indirim. Admin: admin / antalya07.

KURALLAR:
1. Mevcut sınıf, metot ve değişken isimlerini değiştirme; ekip aynı isimlerle çalışıyor.
2. Sadece benim dosyamı yaz. OtelSistemi'nde olmayan bir şey gerekirse onu uydurma; cevabın sonunda "Salim'den iste:" başlığıyla ne gerektiğini yaz.
3. Arayüz hesap yapmaz, her şeyi self.sistem üzerinden çağırır. Hiçbir sayı kodda sabit yazılmaz.
4. Program hiçbir hatalı girişte kapanmamalı: try/except ile yakala, hata_goster(e) ile göster.
5. Dosya yolu gerekirse Path(__file__).resolve().parent ile kur, sabit yol (C:\Users\...) yazma.
6. Aynı Frame içinde pack ve grid karıştırma. command=self.metot (parantezsiz). Görselleri self ile sakla. Treeview'i doldurmadan önce temizle.
7. Kod OOP olsun (not kriteri): her ekran sınıf, her bölüm ayrı metot. Türkçe değişken isimleri, kısa Türkçe yorumlar, öğrenci kodu gibi sade.

YAPILACAK İŞ:
Bu bölümde kod yazmayacaksın; bana kodu ÖĞRETECEKSİN. Sunumda hoca rezervasyon algoritmasını bana soracak (15 puan). Aşağıdaki dosyaları oku ve şunları hazırla:
A) Her dosyanın görevini ve sınıflar arası ilişkiyi (hangi sınıf hangisini kullanıyor) basit bir şemayla anlat.
B) Şu 6 soruyu, ilgili kod satırlarını alıntılayıp örnek tarihlerle cevapla. Her cevabın sonunda sunumda söyleyeceğim 1-2 cümlelik "ezber cevap" ver:
 1. Bir oda 10-15 Kasım'da doluyken neden 12-17 Kasım'a verilmiyor ama 15-18 Kasım'a veriliyor? (Rezervasyon.cakisiyor_mu, koşulu formül olarak da yaz)
 2. Gece sayısı nasıl hesaplanıyor, neden JSON'daki "gece" alanına güvenilmiyor? (Rezervasyon.gece property'si)
 3. Rezervasyon numarası nasıl benzersiz oluyor? (_yeni_rez_no)
 4. Admin bir rezervasyonun tarihini değiştirince neden kendi kendisiyle çakışmıyor? (haric_rez_no)
 5. İptal edilen rezervasyon neden gelire ve doluluğa girmiyor? (aktif_mi)
 6. Yazarken program kapanırsa JSON neden bozulmuyor? (.tmp + os.replace)
C) Kodda OOP'nin nerede kullanıldığını tablo yap: kalıtım, kapsülleme (property/setter), sınıf metodu (from_dict), özel hata sınıfları, __str__/__eq__.
D) Hocanın sorabileceği 10 zor soru ve kısa cevapları.
E) Kodda gördüğün bir hata ya da eksik varsa listele ve düzeltilmiş metodun tamamını ver.

CEVABIN ŞEKLİ:
1. Önce ne yaptığını 3-4 cümleyle anlat.
2. Sonra değiştirdiğin dosyanın TAMAMINI tek kod bloğunda ver (import'lar dahil, ben dosyanın içini silip bunu yapıştıracağım). Birden fazla dosya değiştiyse her birini ayrı blokta, başında dosya adıyla ver. (Bu iş rapor ya da açıklama ise kod yerine istenen metnin tamamını ver.)
3. Sonra "Nasıl denerim" başlığıyla adım adım test listesi yaz (ne tıklayınca ne görmeliyim, hatalı giriş denemeleri dahil).
4. En sonda sunumda hocanın bu kısımla ilgili sorabileceği 3 soru ve kısa cevaplarını yaz.

DOSYALARIM (güncel halleri aşağıda):
--- modeller.py ---
<modeller.py içeriğini buraya yapıştır>
--- sistem.py ---
<sistem.py içeriğini buraya yapıştır>
--- veri.py ---
<veri.py içeriğini buraya yapıştır>
--- hatalar.py ---
<hatalar.py içeriğini buraya yapıştır>
```

### 1.3 Test dosyası (13 Aralık sabah)

Arayüzsüz, saniyeler içinde tüm mantığı deneyen bir dosya. Hem hata bulursun hem de rapordaki test tablosunun "gerçekleşen" sütunu buradan çıkar.

```python


**🤖 Yapay zekaya yapıştır** (promptu kopyala, en alttaki dosya adlarının altına o dosyaların güncel içeriğini yapıştır ya da dosyaları ekle, gönder. Gelen kodu dosyaya yapıştır, `python main.py` ile dene, çalışıyorsa Commit + Push):

```text
Sen deneyimli bir Python ve Tkinter geliştiricisisin. Bu işi baştan sona SEN yapacaksın: ben sadece verdiğin kodu dosyaya yapıştırıp çalıştıracağım. Yarım kod, "buraya kendin ekle", "..." ya da "geri kalanı aynı" YAZMA.

PROJE: Üniversite "Bilgisayar Programlama 2" dersi için 3 kişilik ekip olarak "Mini Otel Rezervasyon Sistemi" yazıyoruz. Otel Antalya'da. Ben Salim (Ahmed Salim Otlu); görevim: çekirdek mantık ve veri katmanı. Benim dosyalarım: hatalar.py, modeller.py, veri.py, sistem.py, main.py, test_sistem.py.

PROJENİN YAPISI (bunlar hazır ve çalışıyor, isimlerini değiştirme):
- Python 3.12+, sadece Tkinter (ttk dahil) ve standart kütüphane. Tek istisna: admin panelinde isteğe bağlı Matplotlib. Pillow, customtkinter vb. KULLANMA.
- Veriler data/ klasöründe JSON (odalar.json, rezervasyonlar.json, admin.json). Dosyalara sadece veri.py içindeki JsonDeposu dokunur.
- Tüm iş mantığı sistem.py içindeki OtelSistemi sınıfında. Metotları: odalari_getir(tip=None), oda_bul(oda_no), oda_ekle(oda_no, tip, kapasite, fiyat), oda_guncelle(oda_no, tip, kapasite, fiyat), oda_sil(oda_no), uygun_odalari_bul(giris, cikis, kisi, tip=None), ucret_hesapla(oda_no, giris, cikis) -> (gece, ara_toplam, indirim, toplam), rezervasyon_olustur(ad, soyad, telefon, oda_no, giris, cikis, kisi), rezervasyon_bul(rez_no), rezervasyon_iptal(rez_no), rezervasyon_guncelle(rez_no, oda_no, giris, cikis, kisi), rezervasyon_ara(metin), admin_giris(kullanici, sifre) -> bool, musterileri_getir() -> sözlük listesi (ad, soyad, telefon, rez_no, oda_no, giris, cikis, durum), doluluk(tarih) -> {"dolu": [(oda, rez)], "bos": [oda], "oran": yüzde}, istatistikler() -> {toplam_oda, toplam_rezervasyon, aktif, iptal, musteri_sayisi, gelir, en_cok_tercih_edilen_tip}.
- modeller.py: Oda (oda_no, tip, kapasite, fiyat), Musteri (ad, soyad, telefon, tam_ad), Rezervasyon (rez_no, musteri, oda_no, giris, cikis, kisi, toplam, durum, gece, aktif_mi, cakisiyor_mu), ODA_TIPLERI, tarih_coz(metin), tarih_yaz(gun). Tarihler arayüzde GG.AA.YYYY metni, içeride date.
- hatalar.py: OtelHatasi ve alt sınıfları (GecersizGirisHatasi, TarihHatasi, KayitBulunamadiHatasi, VeriHatasi...). OtelSistemi hatalı her durumda bunlardan birini fırlatır.
- arayuz_ana.py: Uygulama(tk.Tk) penceresi (sayfa_ekle, goster("ana" / "musteri" / "admin_giris" / "admin")), BasePanel(tk.Frame) (self.uygulama, self.sistem, yenile(), buton(ebeveyn, yazi, komut)), AnaEkran, hata_goster(hata) fonksiyonu.
- stil.py: OTEL_ADI, RENKLER (deniz #0E7490, kum #FAF3E3, portakal #F28C28, lacivert #1E293B, yazi, beyaz), FONTLAR (baslik, alt_baslik, normal).
- 12 oda: 101-103 Tek Kişilik, 104-106 Çift Kişilik, 201-204 Aile Odası, 301 ve 1905 Suit. Rezervasyon no ANT-1001 biçiminde. 7+ gece %10 indirim. Admin: admin / antalya07.

KURALLAR:
1. Mevcut sınıf, metot ve değişken isimlerini değiştirme; ekip aynı isimlerle çalışıyor.
2. Sadece benim dosyamı yaz. OtelSistemi'nde olmayan bir şey gerekirse onu uydurma; cevabın sonunda "Salim'den iste:" başlığıyla ne gerektiğini yaz.
3. Arayüz hesap yapmaz, her şeyi self.sistem üzerinden çağırır. Hiçbir sayı kodda sabit yazılmaz.
4. Program hiçbir hatalı girişte kapanmamalı: try/except ile yakala, hata_goster(e) ile göster.
5. Dosya yolu gerekirse Path(__file__).resolve().parent ile kur, sabit yol (C:\Users\...) yazma.
6. Aynı Frame içinde pack ve grid karıştırma. command=self.metot (parantezsiz). Görselleri self ile sakla. Treeview'i doldurmadan önce temizle.
7. Kod OOP olsun (not kriteri): her ekran sınıf, her bölüm ayrı metot. Türkçe değişken isimleri, kısa Türkçe yorumlar, öğrenci kodu gibi sade.

YAPILACAK İŞ:
test_sistem.py'yi genişlet ve rapora hazır hale getir:
1. Mevcut testleri koru. Şu senaryoları da dene(...) satırı olarak ekle: boş ad, boş telefon, harf içeren telefon, geçmiş tarihli rezervasyon, aynı gün giriş-çıkış, olmayan odaya rezervasyon, iptal edilmiş rezervasyonu tekrar iptal, rezervasyon güncellemede başka rezervasyonla çakışma, kendi tarihini değiştirirken kendisiyle çakışmama, iptal edilen rezervasyonun tarihine yeni rezervasyon yapılabilmesi, kapasite tam sınırda (ör. Çift Kişilik'e 2 kişi), oda fiyatı güncelleme, aktif rezervasyonu olmayan odayı silme, doluluk oranı, uygun_odalari_bul ile tip filtresi.
2. Her testin yanına beklenen sonucu yaz ve çıktıda "BEKLENEN / GERÇEKLEŞEN / UYUMLU MU" görünsün; sonda "X testten Y'si beklendiği gibi" özeti çıksın.
3. Testler gerçek data/ klasörüne dokunmasın (tempfile ile geçici klasör).
4. Bir test beklenmedik sonuç verirse sistem.py'de neyin düzeltilmesi gerektiğini yaz ve düzeltilmiş sistem.py'nin TAMAMINI da ver.
5. Rapordaki "Test senaryoları" bölümüne koyacağım tabloyu Markdown olarak hazırla: No | Test | Girdi | Beklenen | Gerçekleşen.

CEVABIN ŞEKLİ:
1. Önce ne yaptığını 3-4 cümleyle anlat.
2. Sonra değiştirdiğin dosyanın TAMAMINI tek kod bloğunda ver (import'lar dahil, ben dosyanın içini silip bunu yapıştıracağım). Birden fazla dosya değiştiyse her birini ayrı blokta, başında dosya adıyla ver. (Bu iş rapor ya da açıklama ise kod yerine istenen metnin tamamını ver.)
3. Sonra "Nasıl denerim" başlığıyla adım adım test listesi yaz (ne tıklayınca ne görmeliyim, hatalı giriş denemeleri dahil).
4. En sonda sunumda hocanın bu kısımla ilgili sorabileceği 3 soru ve kısa cevaplarını yaz.

DOSYALARIM (güncel halleri aşağıda):
--- test_sistem.py ---
<test_sistem.py içeriğini buraya yapıştır>
--- sistem.py ---
<sistem.py içeriğini buraya yapıştır>
--- modeller.py ---
<modeller.py içeriğini buraya yapıştır>
--- hatalar.py ---
<hatalar.py içeriğini buraya yapıştır>
```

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
```

Beklenen: çakışan tarih, kapasite, metin, negatif, olmayan tarih, ters tarih, olmayan rezervasyon, aynı oda ve aktif rezervasyonlu oda silme REDDEDİLDİ; diğerleri BAŞARILI. 7 gece için `(7, 10500.0, 1050.0, 9450.0)` görmelisin.

- [ ] `test_sistem.py`'yi yaz ve çalıştır, çıktının ekran görüntüsünü al (rapora girecek).
- [ ] Bir test beklenmedik sonuç verirse düzelt ve gruba yaz.

### 1.4 Eksikleri tamamla ve birleştir (13 Aralık gün içinde)

- [ ] Yiğit ya da Ataberk yeni bir metoda ihtiyaç duyarsa `sistem.py`'ye sen ekle ve gruba duyur.
- [ ] Gelen kodu Pull edip `python main.py` ile uçtan uca dene: rezervasyon yap → admin panelinde gör → iptal et → müşteri panelinde oda tekrar uygun.
- [ ] Teslimden önce `data/` klasörünü temizle: 12 oda + 4-5 gerçekçi örnek rezervasyon (1-2 tanesi iptal) kalsın, ekranlar boş görünmesin.
- [ ] `README.md`: nasıl çalıştırılır (`python main.py`), admin kullanıcı adı ve şifresi, Matplotlib'in isteğe bağlı olduğu.


**🤖 Yapay zekaya yapıştır** (promptu kopyala, en alttaki dosya adlarının altına o dosyaların güncel içeriğini yapıştır ya da dosyaları ekle, gönder. Gelen kodu dosyaya yapıştır, `python main.py` ile dene, çalışıyorsa Commit + Push):

```text
Sen deneyimli bir Python ve Tkinter geliştiricisisin. Bu işi baştan sona SEN yapacaksın: ben sadece verdiğin kodu dosyaya yapıştırıp çalıştıracağım. Yarım kod, "buraya kendin ekle", "..." ya da "geri kalanı aynı" YAZMA.

PROJE: Üniversite "Bilgisayar Programlama 2" dersi için 3 kişilik ekip olarak "Mini Otel Rezervasyon Sistemi" yazıyoruz. Otel Antalya'da. Ben Salim (Ahmed Salim Otlu); görevim: çekirdek mantık ve veri katmanı. Benim dosyalarım: hatalar.py, modeller.py, veri.py, sistem.py, main.py, test_sistem.py.

PROJENİN YAPISI (bunlar hazır ve çalışıyor, isimlerini değiştirme):
- Python 3.12+, sadece Tkinter (ttk dahil) ve standart kütüphane. Tek istisna: admin panelinde isteğe bağlı Matplotlib. Pillow, customtkinter vb. KULLANMA.
- Veriler data/ klasöründe JSON (odalar.json, rezervasyonlar.json, admin.json). Dosyalara sadece veri.py içindeki JsonDeposu dokunur.
- Tüm iş mantığı sistem.py içindeki OtelSistemi sınıfında. Metotları: odalari_getir(tip=None), oda_bul(oda_no), oda_ekle(oda_no, tip, kapasite, fiyat), oda_guncelle(oda_no, tip, kapasite, fiyat), oda_sil(oda_no), uygun_odalari_bul(giris, cikis, kisi, tip=None), ucret_hesapla(oda_no, giris, cikis) -> (gece, ara_toplam, indirim, toplam), rezervasyon_olustur(ad, soyad, telefon, oda_no, giris, cikis, kisi), rezervasyon_bul(rez_no), rezervasyon_iptal(rez_no), rezervasyon_guncelle(rez_no, oda_no, giris, cikis, kisi), rezervasyon_ara(metin), admin_giris(kullanici, sifre) -> bool, musterileri_getir() -> sözlük listesi (ad, soyad, telefon, rez_no, oda_no, giris, cikis, durum), doluluk(tarih) -> {"dolu": [(oda, rez)], "bos": [oda], "oran": yüzde}, istatistikler() -> {toplam_oda, toplam_rezervasyon, aktif, iptal, musteri_sayisi, gelir, en_cok_tercih_edilen_tip}.
- modeller.py: Oda (oda_no, tip, kapasite, fiyat), Musteri (ad, soyad, telefon, tam_ad), Rezervasyon (rez_no, musteri, oda_no, giris, cikis, kisi, toplam, durum, gece, aktif_mi, cakisiyor_mu), ODA_TIPLERI, tarih_coz(metin), tarih_yaz(gun). Tarihler arayüzde GG.AA.YYYY metni, içeride date.
- hatalar.py: OtelHatasi ve alt sınıfları (GecersizGirisHatasi, TarihHatasi, KayitBulunamadiHatasi, VeriHatasi...). OtelSistemi hatalı her durumda bunlardan birini fırlatır.
- arayuz_ana.py: Uygulama(tk.Tk) penceresi (sayfa_ekle, goster("ana" / "musteri" / "admin_giris" / "admin")), BasePanel(tk.Frame) (self.uygulama, self.sistem, yenile(), buton(ebeveyn, yazi, komut)), AnaEkran, hata_goster(hata) fonksiyonu.
- stil.py: OTEL_ADI, RENKLER (deniz #0E7490, kum #FAF3E3, portakal #F28C28, lacivert #1E293B, yazi, beyaz), FONTLAR (baslik, alt_baslik, normal).
- 12 oda: 101-103 Tek Kişilik, 104-106 Çift Kişilik, 201-204 Aile Odası, 301 ve 1905 Suit. Rezervasyon no ANT-1001 biçiminde. 7+ gece %10 indirim. Admin: admin / antalya07.

KURALLAR:
1. Mevcut sınıf, metot ve değişken isimlerini değiştirme; ekip aynı isimlerle çalışıyor.
2. Sadece benim dosyamı yaz. OtelSistemi'nde olmayan bir şey gerekirse onu uydurma; cevabın sonunda "Salim'den iste:" başlığıyla ne gerektiğini yaz.
3. Arayüz hesap yapmaz, her şeyi self.sistem üzerinden çağırır. Hiçbir sayı kodda sabit yazılmaz.
4. Program hiçbir hatalı girişte kapanmamalı: try/except ile yakala, hata_goster(e) ile göster.
5. Dosya yolu gerekirse Path(__file__).resolve().parent ile kur, sabit yol (C:\Users\...) yazma.
6. Aynı Frame içinde pack ve grid karıştırma. command=self.metot (parantezsiz). Görselleri self ile sakla. Treeview'i doldurmadan önce temizle.
7. Kod OOP olsun (not kriteri): her ekran sınıf, her bölüm ayrı metot. Türkçe değişken isimleri, kısa Türkçe yorumlar, öğrenci kodu gibi sade.

YAPILACAK İŞ:
Ekip arkadaşlarımın kodu geldi, birleştirme ve teslim hazırlığı yapıyorum:
1. Arayüz dosyalarında çağrılan ama sistem.py'de olmayan ya da yanlış parametreyle çağrılan her OtelSistemi metodunu bul. Eksik metotları sistem.py'ye ekle ve sistem.py'nin TAMAMINI ver. Arayüz dosyalarında yanlış çağrı varsa hangi satırın nasıl düzeltileceğini (arkadaşıma ileteceğim) yaz.
2. main.py'de tüm sayfaların eklendiğini, program açılışında veri hatası olursa düzgün mesaj verdiğini kontrol et; gerekirse main.py'nin TAMAMINI ver.
3. Teslim için yeni data/rezervasyonlar.json'un TAMAMINI üret: 5 gerçekçi Türk isimli rezervasyon (2 tanesi "iptal"), tarihler 15 Aralık 2026 - 20 Ocak 2027 arası, birbiriyle çakışmayan, farklı oda tiplerinde, biri 7+ gece (indirimli), ANT-1001'den başlayan numaralar. Alan adları ve tarih biçimi modeller.py'deki Rezervasyon.to_dict() ile BİREBİR aynı olsun; toplam ücretleri oda fiyatlarına göre doğru hesapla.
4. README.md'yi gözden geçir; eksik varsa (çalıştırma, admin bilgisi, Matplotlib isteğe bağlı, ekran görüntüsü yeri, klasör yapısı) README'nin TAMAMINI ver.
5. Son olarak uçtan uca test listesi yaz: müşteri rezervasyon yapar → admin panelinde görünür → admin iptal eder → müşteri panelinde oda tekrar uygun → program kapatılıp açılınca veriler duruyor.

CEVABIN ŞEKLİ:
1. Önce ne yaptığını 3-4 cümleyle anlat.
2. Sonra değiştirdiğin dosyanın TAMAMINI tek kod bloğunda ver (import'lar dahil, ben dosyanın içini silip bunu yapıştıracağım). Birden fazla dosya değiştiyse her birini ayrı blokta, başında dosya adıyla ver. (Bu iş rapor ya da açıklama ise kod yerine istenen metnin tamamını ver.)
3. Sonra "Nasıl denerim" başlığıyla adım adım test listesi yaz (ne tıklayınca ne görmeliyim, hatalı giriş denemeleri dahil).
4. En sonda sunumda hocanın bu kısımla ilgili sorabileceği 3 soru ve kısa cevaplarını yaz.

DOSYALARIM (güncel halleri aşağıda):
--- main.py ---
<main.py içeriğini buraya yapıştır>
--- sistem.py ---
<sistem.py içeriğini buraya yapıştır>
--- modeller.py ---
<modeller.py içeriğini buraya yapıştır>
--- arayuz_ana.py ---
<arayuz_ana.py içeriğini buraya yapıştır>
--- arayuz_musteri.py ---
<arayuz_musteri.py içeriğini buraya yapıştır>
--- arayuz_admin.py ---
<arayuz_admin.py içeriğini buraya yapıştır>
--- data/odalar.json ---
<data/odalar.json içeriğini buraya yapıştır>
--- data/rezervasyonlar.json ---
<data/rezervasyonlar.json içeriğini buraya yapıştır>
--- README.md ---
<README.md içeriğini buraya yapıştır>
```

### 1.5 Rapor (13 Aralık akşam)

- [ ] Giriş: amaç, kapsam, çözülen problem, kullanıcı rolleri, kullanılan teknolojiler (Python, Tkinter, JSON, Matplotlib).
- [ ] Yazılım tasarımı ve kod organizasyonu: dosya tablosu, sınıflar, "Not kriterleri" bölümündeki OOP tablosu.
- [ ] Veri yapıları: oda, müşteri ve rezervasyonun nesne ve sözlük olarak nasıl tutulduğu, neden JSON.
- [ ] Tarih ve oda uygunluğu algoritması: çakışma koşulu, örnek tarihlerle tablo, kapasite kontrolü, gece ve ücret hesabı, indirim.
- [ ] Dosya yapısı: üç JSON dosyasının örnek içeriği, ne zaman okunup yazıldığı, güvenli yazma.
- [ ] Test senaryoları tablosu (beklenen / gerçekleşen).
- [ ] Herkesin bölümünü tek dosyada birleştir, başlık numaralarını ve şekil numaralarını düzelt.


**🤖 Yapay zekaya yapıştır** (promptu kopyala, en alttaki dosya adlarının altına o dosyaların güncel içeriğini yapıştır ya da dosyaları ekle, gönder. Gelen kodu dosyaya yapıştır, `python main.py` ile dene, çalışıyorsa Commit + Push):

```text
Sen deneyimli bir Python ve Tkinter geliştiricisisin. Bu işi baştan sona SEN yapacaksın: ben sadece verdiğin kodu dosyaya yapıştırıp çalıştıracağım. Yarım kod, "buraya kendin ekle", "..." ya da "geri kalanı aynı" YAZMA.

PROJE: Üniversite "Bilgisayar Programlama 2" dersi için 3 kişilik ekip olarak "Mini Otel Rezervasyon Sistemi" yazıyoruz. Otel Antalya'da. Ben Salim (Ahmed Salim Otlu); görevim: çekirdek mantık ve veri katmanı. Benim dosyalarım: hatalar.py, modeller.py, veri.py, sistem.py, main.py, test_sistem.py.

PROJENİN YAPISI (bunlar hazır ve çalışıyor, isimlerini değiştirme):
- Python 3.12+, sadece Tkinter (ttk dahil) ve standart kütüphane. Tek istisna: admin panelinde isteğe bağlı Matplotlib. Pillow, customtkinter vb. KULLANMA.
- Veriler data/ klasöründe JSON (odalar.json, rezervasyonlar.json, admin.json). Dosyalara sadece veri.py içindeki JsonDeposu dokunur.
- Tüm iş mantığı sistem.py içindeki OtelSistemi sınıfında. Metotları: odalari_getir(tip=None), oda_bul(oda_no), oda_ekle(oda_no, tip, kapasite, fiyat), oda_guncelle(oda_no, tip, kapasite, fiyat), oda_sil(oda_no), uygun_odalari_bul(giris, cikis, kisi, tip=None), ucret_hesapla(oda_no, giris, cikis) -> (gece, ara_toplam, indirim, toplam), rezervasyon_olustur(ad, soyad, telefon, oda_no, giris, cikis, kisi), rezervasyon_bul(rez_no), rezervasyon_iptal(rez_no), rezervasyon_guncelle(rez_no, oda_no, giris, cikis, kisi), rezervasyon_ara(metin), admin_giris(kullanici, sifre) -> bool, musterileri_getir() -> sözlük listesi (ad, soyad, telefon, rez_no, oda_no, giris, cikis, durum), doluluk(tarih) -> {"dolu": [(oda, rez)], "bos": [oda], "oran": yüzde}, istatistikler() -> {toplam_oda, toplam_rezervasyon, aktif, iptal, musteri_sayisi, gelir, en_cok_tercih_edilen_tip}.
- modeller.py: Oda (oda_no, tip, kapasite, fiyat), Musteri (ad, soyad, telefon, tam_ad), Rezervasyon (rez_no, musteri, oda_no, giris, cikis, kisi, toplam, durum, gece, aktif_mi, cakisiyor_mu), ODA_TIPLERI, tarih_coz(metin), tarih_yaz(gun). Tarihler arayüzde GG.AA.YYYY metni, içeride date.
- hatalar.py: OtelHatasi ve alt sınıfları (GecersizGirisHatasi, TarihHatasi, KayitBulunamadiHatasi, VeriHatasi...). OtelSistemi hatalı her durumda bunlardan birini fırlatır.
- arayuz_ana.py: Uygulama(tk.Tk) penceresi (sayfa_ekle, goster("ana" / "musteri" / "admin_giris" / "admin")), BasePanel(tk.Frame) (self.uygulama, self.sistem, yenile(), buton(ebeveyn, yazi, komut)), AnaEkran, hata_goster(hata) fonksiyonu.
- stil.py: OTEL_ADI, RENKLER (deniz #0E7490, kum #FAF3E3, portakal #F28C28, lacivert #1E293B, yazi, beyaz), FONTLAR (baslik, alt_baslik, normal).
- 12 oda: 101-103 Tek Kişilik, 104-106 Çift Kişilik, 201-204 Aile Odası, 301 ve 1905 Suit. Rezervasyon no ANT-1001 biçiminde. 7+ gece %10 indirim. Admin: admin / antalya07.

KURALLAR:
1. Mevcut sınıf, metot ve değişken isimlerini değiştirme; ekip aynı isimlerle çalışıyor.
2. Sadece benim dosyamı yaz. OtelSistemi'nde olmayan bir şey gerekirse onu uydurma; cevabın sonunda "Salim'den iste:" başlığıyla ne gerektiğini yaz.
3. Arayüz hesap yapmaz, her şeyi self.sistem üzerinden çağırır. Hiçbir sayı kodda sabit yazılmaz.
4. Program hiçbir hatalı girişte kapanmamalı: try/except ile yakala, hata_goster(e) ile göster.
5. Dosya yolu gerekirse Path(__file__).resolve().parent ile kur, sabit yol (C:\Users\...) yazma.
6. Aynı Frame içinde pack ve grid karıştırma. command=self.metot (parantezsiz). Görselleri self ile sakla. Treeview'i doldurmadan önce temizle.
7. Kod OOP olsun (not kriteri): her ekran sınıf, her bölüm ayrı metot. Türkçe değişken isimleri, kısa Türkçe yorumlar, öğrenci kodu gibi sade.

YAPILACAK İŞ:
Proje raporunun teknik bölümlerini YAZ. Ödev "detaylı yazılım proje dokümanı" istiyor, kısa rapor kabul edilmiyor. Akademik ama anlaşılır Türkçe, Word'e yapıştırılacak düzende (başlıklar numaralı, tablolar Markdown). Toplam en az 8-10 sayfa tutacak uzunlukta yaz:
1. Giriş: projenin amacı, kapsamı, çözülen problem, kullanıcı rolleri (müşteri, yönetici), kullanılan teknolojiler (Python, Tkinter, JSON, Matplotlib) ve neden seçildikleri.
2. Yazılım tasarımı ve kod organizasyonu: dosya tablosu (Dosya | Sorumlu | Görevi), sınıf listesi ve her sınıfın sorumluluğu, sınıflar arası ilişki (metin halinde UML sınıf diyagramı tarifi), katmanlı mimari (arayüz → OtelSistemi → JsonDeposu → JSON), OOP kullanımı tablosu (kalıtım, kapsülleme, property, sınıf metodu, özel hatalar, polimorfizm: BasePanel.yenile).
3. Veri yapıları: Oda, Musteri, Rezervasyon nesneleri ve JSON'daki karşılıkları (örnek JSON ile), neden JSON.
4. Tarih ve oda uygunluğu algoritması: çakışma koşulu formülü, 5-6 örnek tarihle Çakışır mı tablosu, kapasite kontrolü, gece ve ücret hesabı, 7+ gece %10 indirim örneği, sözde kod (pseudocode).
5. Dosya yapısı: üç JSON dosyasının örnek içeriği, ne zaman okunup yazıldığı, .tmp + os.replace ile güvenli yazma.
6. Hata yönetimi: özel hata sınıfları hiyerarşisi ve hangi durumda hangisinin fırlatıldığı tablosu.
7. Test senaryoları tablosu (No | Test | Girdi | Beklenen | Gerçekleşen) test çıktısına göre.
8. Sonuç ve geliştirme önerileri.
Koddan emin olmadığın bir şey yazma; emin değilsen "[kontrol et]" diye işaretle. Şekil yerlerini "[Şekil X: ...]" diye belirt.

CEVABIN ŞEKLİ:
1. Önce ne yaptığını 3-4 cümleyle anlat.
2. Sonra değiştirdiğin dosyanın TAMAMINI tek kod bloğunda ver (import'lar dahil, ben dosyanın içini silip bunu yapıştıracağım). Birden fazla dosya değiştiyse her birini ayrı blokta, başında dosya adıyla ver. (Bu iş rapor ya da açıklama ise kod yerine istenen metnin tamamını ver.)
3. Sonra "Nasıl denerim" başlığıyla adım adım test listesi yaz (ne tıklayınca ne görmeliyim, hatalı giriş denemeleri dahil).
4. En sonda sunumda hocanın bu kısımla ilgili sorabileceği 3 soru ve kısa cevaplarını yaz.

DOSYALARIM (güncel halleri aşağıda):
--- hatalar.py ---
<hatalar.py içeriğini buraya yapıştır>
--- modeller.py ---
<modeller.py içeriğini buraya yapıştır>
--- veri.py ---
<veri.py içeriğini buraya yapıştır>
--- sistem.py ---
<sistem.py içeriğini buraya yapıştır>
--- test_sistem.py çıktısı ---
<test_sistem.py çıktısı içeriğini buraya yapıştır>
--- Ekip_Gorev_Plani.md (Not kriterleri bölümü) ---
<Ekip_Gorev_Plani.md (Not kriterleri bölümü) içeriğini buraya yapıştır>
```

## Görev 2: Mustafa Yiğit Koçer (müşteri arayüzü ve tasarım)

Yiğit, kullanıcının ilk gördüğü her şeyi yapıyor: ana ekran, tasarım dili ve müşteri paneli. Hoca ilk buna bakacak. Tarih hesabı, çakışma ya da JSON yazmıyorsun; hepsini `self.sistem` üzerinden hazır metot olarak çağırıyorsun.

### 2.0 Ekranlar

| Ekran | Sınıf | Ne gösterir |
| --- | --- | --- |
| Ana giriş | `AnaEkran` (`arayuz_ana.py`) | Otel adı, Antalya görseli, "Müşteri Paneli" ve "Yönetici Girişi" butonları |
| Müşteri paneli | `MusteriPaneli` (`arayuz_musteri.py`) | Odalar tablosu, uygun oda arama, rezervasyon formu, sorgulama ve iptal |

Müşteri panelinin içi için önerimiz `ttk.Notebook` ile üç sekme: **Odalar ve Arama**, **Rezervasyon Yap**, **Rezervasyonum**. Ya da tek sayfada üst üste; tasarım senin kararın.

### 2.1 İlk iş (12 Aralık gece)

- [ ] "Ortak kurulum"u bitir, `python main.py` ekran görüntüsünü gruba at.
- [ ] `stil.py`'deki renkleri ve yazı tiplerini beğenmediysen değiştir. Herkes oradan okuduğu için tek yerden değişir.
- [ ] Telifsiz bir Antalya/otel görseli bul (Unsplash, Pexels), **önceden** 800x300 gibi uygun boyuta küçült ve `gorseller/ana.png` olarak kaydet.


**🤖 Yapay zekaya yapıştır** (promptu kopyala, en alttaki dosya adlarının altına o dosyaların güncel içeriğini yapıştır ya da dosyaları ekle, gönder. Gelen kodu dosyaya yapıştır, `python main.py` ile dene, çalışıyorsa Commit + Push):

```text
Sen deneyimli bir Python ve Tkinter geliştiricisisin. Bu işi baştan sona SEN yapacaksın: ben sadece verdiğin kodu dosyaya yapıştırıp çalıştıracağım. Yarım kod, "buraya kendin ekle", "..." ya da "geri kalanı aynı" YAZMA.

PROJE: Üniversite "Bilgisayar Programlama 2" dersi için 3 kişilik ekip olarak "Mini Otel Rezervasyon Sistemi" yazıyoruz. Otel Antalya'da. Ben Yiğit (Mustafa Yiğit Koçer); görevim: ana pencere, tasarım ve müşteri paneli. Benim dosyalarım: stil.py, arayuz_ana.py, arayuz_musteri.py, gorseller/.

PROJENİN YAPISI (bunlar hazır ve çalışıyor, isimlerini değiştirme):
- Python 3.12+, sadece Tkinter (ttk dahil) ve standart kütüphane. Tek istisna: admin panelinde isteğe bağlı Matplotlib. Pillow, customtkinter vb. KULLANMA.
- Veriler data/ klasöründe JSON (odalar.json, rezervasyonlar.json, admin.json). Dosyalara sadece veri.py içindeki JsonDeposu dokunur.
- Tüm iş mantığı sistem.py içindeki OtelSistemi sınıfında. Metotları: odalari_getir(tip=None), oda_bul(oda_no), oda_ekle(oda_no, tip, kapasite, fiyat), oda_guncelle(oda_no, tip, kapasite, fiyat), oda_sil(oda_no), uygun_odalari_bul(giris, cikis, kisi, tip=None), ucret_hesapla(oda_no, giris, cikis) -> (gece, ara_toplam, indirim, toplam), rezervasyon_olustur(ad, soyad, telefon, oda_no, giris, cikis, kisi), rezervasyon_bul(rez_no), rezervasyon_iptal(rez_no), rezervasyon_guncelle(rez_no, oda_no, giris, cikis, kisi), rezervasyon_ara(metin), admin_giris(kullanici, sifre) -> bool, musterileri_getir() -> sözlük listesi (ad, soyad, telefon, rez_no, oda_no, giris, cikis, durum), doluluk(tarih) -> {"dolu": [(oda, rez)], "bos": [oda], "oran": yüzde}, istatistikler() -> {toplam_oda, toplam_rezervasyon, aktif, iptal, musteri_sayisi, gelir, en_cok_tercih_edilen_tip}.
- modeller.py: Oda (oda_no, tip, kapasite, fiyat), Musteri (ad, soyad, telefon, tam_ad), Rezervasyon (rez_no, musteri, oda_no, giris, cikis, kisi, toplam, durum, gece, aktif_mi, cakisiyor_mu), ODA_TIPLERI, tarih_coz(metin), tarih_yaz(gun). Tarihler arayüzde GG.AA.YYYY metni, içeride date.
- hatalar.py: OtelHatasi ve alt sınıfları (GecersizGirisHatasi, TarihHatasi, KayitBulunamadiHatasi, VeriHatasi...). OtelSistemi hatalı her durumda bunlardan birini fırlatır.
- arayuz_ana.py: Uygulama(tk.Tk) penceresi (sayfa_ekle, goster("ana" / "musteri" / "admin_giris" / "admin")), BasePanel(tk.Frame) (self.uygulama, self.sistem, yenile(), buton(ebeveyn, yazi, komut)), AnaEkran, hata_goster(hata) fonksiyonu.
- stil.py: OTEL_ADI, RENKLER (deniz #0E7490, kum #FAF3E3, portakal #F28C28, lacivert #1E293B, yazi, beyaz), FONTLAR (baslik, alt_baslik, normal).
- 12 oda: 101-103 Tek Kişilik, 104-106 Çift Kişilik, 201-204 Aile Odası, 301 ve 1905 Suit. Rezervasyon no ANT-1001 biçiminde. 7+ gece %10 indirim. Admin: admin / antalya07.

KURALLAR:
1. Mevcut sınıf, metot ve değişken isimlerini değiştirme; ekip aynı isimlerle çalışıyor.
2. Sadece benim dosyamı yaz. OtelSistemi'nde olmayan bir şey gerekirse onu uydurma; cevabın sonunda "Salim'den iste:" başlığıyla ne gerektiğini yaz.
3. Arayüz hesap yapmaz, her şeyi self.sistem üzerinden çağırır. Hiçbir sayı kodda sabit yazılmaz.
4. Program hiçbir hatalı girişte kapanmamalı: try/except ile yakala, hata_goster(e) ile göster.
5. Dosya yolu gerekirse Path(__file__).resolve().parent ile kur, sabit yol (C:\Users\...) yazma.
6. Aynı Frame içinde pack ve grid karıştırma. command=self.metot (parantezsiz). Görselleri self ile sakla. Treeview'i doldurmadan önce temizle.
7. Kod OOP olsun (not kriteri): her ekran sınıf, her bölüm ayrı metot. Türkçe değişken isimleri, kısa Türkçe yorumlar, öğrenci kodu gibi sade.

YAPILACAK İŞ:
Uygulamanın tasarım dilini kur. Antalya teması: deniz mavisi, kum beji, portakal turuncusu. Sade ama şık ve modern görünsün, hoca ilk buna bakacak.
1. stil.py: mevcut OTEL_ADI, RENKLER ve FONTLAR anahtarlarını KORU, yanına gerekenleri ekle (ör. "deniz_koyu", "portakal_koyu" hover için, "gri_acik" tablo satırı için, "kirmizi" hata/iptal için, "yesil" başarılı için; FONTLAR'a "buyuk_sayi", "kucuk"). Bir stil_uygula(pencere) fonksiyonu yaz: ttk.Style ile "clam" temasını seç; Treeview (satır yüksekliği 28, başlık deniz mavisi zemin beyaz yazı, seçili satır portakal), Treeview.Heading, TNotebook ve TNotebook.Tab (seçili sekme deniz mavisi), TCombobox, TEntry, TScrollbar stillerini RENKLER'den ayarla.
2. arayuz_ana.py: Uygulama.__init__ içinde stil_uygula(self) çağır, pencere başlığı OTEL_ADI, pencere boyutu 1100x700, minsize 950x620, ekranın ortasında açılsın. BasePanel.buton metodu üzerine gelince (Enter/Leave) koyu turuncuya dönsün. BasePanel'e başlık çubuğu yapan yardımcı bir ust_bar(yazi, renk) metodu ekle (diğer paneller kullanabilsin), içinde sağda "Ana Sayfa" butonu olsun.
3. Başka hiçbir sınıfın ya da metodun adını değiştirme; hata_goster, Uygulama.sayfa_ekle, goster aynen kalsın.
Ayrıca: Unsplash ya da Pexels'ten telifsiz bir Antalya/deniz/otel görselini 800x300 PNG olarak Windows'ta ek program kurmadan (Paint: Yeniden Boyutlandır + Kırp) nasıl hazırlayıp gorseller/ana.png olarak kaydedeceğimi adım adım yaz.

CEVABIN ŞEKLİ:
1. Önce ne yaptığını 3-4 cümleyle anlat.
2. Sonra değiştirdiğin dosyanın TAMAMINI tek kod bloğunda ver (import'lar dahil, ben dosyanın içini silip bunu yapıştıracağım). Birden fazla dosya değiştiyse her birini ayrı blokta, başında dosya adıyla ver. (Bu iş rapor ya da açıklama ise kod yerine istenen metnin tamamını ver.)
3. Sonra "Nasıl denerim" başlığıyla adım adım test listesi yaz (ne tıklayınca ne görmeliyim, hatalı giriş denemeleri dahil).
4. En sonda sunumda hocanın bu kısımla ilgili sorabileceği 3 soru ve kısa cevaplarını yaz.

DOSYALARIM (güncel halleri aşağıda):
--- stil.py ---
<stil.py içeriğini buraya yapıştır>
--- arayuz_ana.py ---
<arayuz_ana.py içeriğini buraya yapıştır>
```

### 2.2 Ana ekran görseli

`tk.PhotoImage` PNG açabilir, ek kütüphane gerekmez. Ama görseli büyütüp küçültemez, o yüzden dosyayı önceden doğru boyutta hazırla.

```python
from pathlib import Path

GORSEL_KLASORU = Path(__file__).resolve().parent / "gorseller"


**🤖 Yapay zekaya yapıştır** (promptu kopyala, en alttaki dosya adlarının altına o dosyaların güncel içeriğini yapıştır ya da dosyaları ekle, gönder. Gelen kodu dosyaya yapıştır, `python main.py` ile dene, çalışıyorsa Commit + Push):

```text
Sen deneyimli bir Python ve Tkinter geliştiricisisin. Bu işi baştan sona SEN yapacaksın: ben sadece verdiğin kodu dosyaya yapıştırıp çalıştıracağım. Yarım kod, "buraya kendin ekle", "..." ya da "geri kalanı aynı" YAZMA.

PROJE: Üniversite "Bilgisayar Programlama 2" dersi için 3 kişilik ekip olarak "Mini Otel Rezervasyon Sistemi" yazıyoruz. Otel Antalya'da. Ben Yiğit (Mustafa Yiğit Koçer); görevim: ana pencere, tasarım ve müşteri paneli. Benim dosyalarım: stil.py, arayuz_ana.py, arayuz_musteri.py, gorseller/.

PROJENİN YAPISI (bunlar hazır ve çalışıyor, isimlerini değiştirme):
- Python 3.12+, sadece Tkinter (ttk dahil) ve standart kütüphane. Tek istisna: admin panelinde isteğe bağlı Matplotlib. Pillow, customtkinter vb. KULLANMA.
- Veriler data/ klasöründe JSON (odalar.json, rezervasyonlar.json, admin.json). Dosyalara sadece veri.py içindeki JsonDeposu dokunur.
- Tüm iş mantığı sistem.py içindeki OtelSistemi sınıfında. Metotları: odalari_getir(tip=None), oda_bul(oda_no), oda_ekle(oda_no, tip, kapasite, fiyat), oda_guncelle(oda_no, tip, kapasite, fiyat), oda_sil(oda_no), uygun_odalari_bul(giris, cikis, kisi, tip=None), ucret_hesapla(oda_no, giris, cikis) -> (gece, ara_toplam, indirim, toplam), rezervasyon_olustur(ad, soyad, telefon, oda_no, giris, cikis, kisi), rezervasyon_bul(rez_no), rezervasyon_iptal(rez_no), rezervasyon_guncelle(rez_no, oda_no, giris, cikis, kisi), rezervasyon_ara(metin), admin_giris(kullanici, sifre) -> bool, musterileri_getir() -> sözlük listesi (ad, soyad, telefon, rez_no, oda_no, giris, cikis, durum), doluluk(tarih) -> {"dolu": [(oda, rez)], "bos": [oda], "oran": yüzde}, istatistikler() -> {toplam_oda, toplam_rezervasyon, aktif, iptal, musteri_sayisi, gelir, en_cok_tercih_edilen_tip}.
- modeller.py: Oda (oda_no, tip, kapasite, fiyat), Musteri (ad, soyad, telefon, tam_ad), Rezervasyon (rez_no, musteri, oda_no, giris, cikis, kisi, toplam, durum, gece, aktif_mi, cakisiyor_mu), ODA_TIPLERI, tarih_coz(metin), tarih_yaz(gun). Tarihler arayüzde GG.AA.YYYY metni, içeride date.
- hatalar.py: OtelHatasi ve alt sınıfları (GecersizGirisHatasi, TarihHatasi, KayitBulunamadiHatasi, VeriHatasi...). OtelSistemi hatalı her durumda bunlardan birini fırlatır.
- arayuz_ana.py: Uygulama(tk.Tk) penceresi (sayfa_ekle, goster("ana" / "musteri" / "admin_giris" / "admin")), BasePanel(tk.Frame) (self.uygulama, self.sistem, yenile(), buton(ebeveyn, yazi, komut)), AnaEkran, hata_goster(hata) fonksiyonu.
- stil.py: OTEL_ADI, RENKLER (deniz #0E7490, kum #FAF3E3, portakal #F28C28, lacivert #1E293B, yazi, beyaz), FONTLAR (baslik, alt_baslik, normal).
- 12 oda: 101-103 Tek Kişilik, 104-106 Çift Kişilik, 201-204 Aile Odası, 301 ve 1905 Suit. Rezervasyon no ANT-1001 biçiminde. 7+ gece %10 indirim. Admin: admin / antalya07.

KURALLAR:
1. Mevcut sınıf, metot ve değişken isimlerini değiştirme; ekip aynı isimlerle çalışıyor.
2. Sadece benim dosyamı yaz. OtelSistemi'nde olmayan bir şey gerekirse onu uydurma; cevabın sonunda "Salim'den iste:" başlığıyla ne gerektiğini yaz.
3. Arayüz hesap yapmaz, her şeyi self.sistem üzerinden çağırır. Hiçbir sayı kodda sabit yazılmaz.
4. Program hiçbir hatalı girişte kapanmamalı: try/except ile yakala, hata_goster(e) ile göster.
5. Dosya yolu gerekirse Path(__file__).resolve().parent ile kur, sabit yol (C:\Users\...) yazma.
6. Aynı Frame içinde pack ve grid karıştırma. command=self.metot (parantezsiz). Görselleri self ile sakla. Treeview'i doldurmadan önce temizle.
7. Kod OOP olsun (not kriteri): her ekran sınıf, her bölüm ayrı metot. Türkçe değişken isimleri, kısa Türkçe yorumlar, öğrenci kodu gibi sade.

YAPILACAK İŞ:
AnaEkran sınıfını (arayuz_ana.py) şık bir karşılama ekranına çevir:
1. Yerleşim (yukarıdan aşağı, ortalı): büyük otel adı (stil.OTEL_ADI, deniz mavisi), altında turuncu "Antalya" ve kısa bir slogan ("Akdeniz'in kalbinde huzurlu bir konaklama" gibi), ortada gorseller/ana.png görseli, altında yan yana iki büyük buton: "Müşteri Paneli" (uygulama.goster("musteri")) ve "Yönetici Girişi" (uygulama.goster("admin_giris")), en altta küçük gri yazıyla "Bilgisayar Programlama 2 Projesi".
2. Görsel: tk.PhotoImage ile, yol Path(__file__).resolve().parent / "gorseller" / "ana.png". self.gorsel olarak sakla (neden gerektiğini yorumla açıkla). Dosya yoksa ya da açılamazsa (tk.TclError) program çökmesin; görselin yerine deniz mavisi zeminli, 800x300 boyutunda içinde beyaz "☀ Antalya" yazan bir Frame/Canvas göster.
3. AnaEkran.yenile() boş kalabilir ama metot dursun.
Sadece arayuz_ana.py'nin TAMAMINI ver (Uygulama, BasePanel, hata_goster dahil, onları bozmadan).

CEVABIN ŞEKLİ:
1. Önce ne yaptığını 3-4 cümleyle anlat.
2. Sonra değiştirdiğin dosyanın TAMAMINI tek kod bloğunda ver (import'lar dahil, ben dosyanın içini silip bunu yapıştıracağım). Birden fazla dosya değiştiyse her birini ayrı blokta, başında dosya adıyla ver. (Bu iş rapor ya da açıklama ise kod yerine istenen metnin tamamını ver.)
3. Sonra "Nasıl denerim" başlığıyla adım adım test listesi yaz (ne tıklayınca ne görmeliyim, hatalı giriş denemeleri dahil).
4. En sonda sunumda hocanın bu kısımla ilgili sorabileceği 3 soru ve kısa cevaplarını yaz.

DOSYALARIM (güncel halleri aşağıda):
--- stil.py ---
<stil.py içeriğini buraya yapıştır>
--- arayuz_ana.py ---
<arayuz_ana.py içeriğini buraya yapıştır>
```

# AnaEkran.__init__ içinde, başlıktan önce:
try:
    self.gorsel = tk.PhotoImage(file=GORSEL_KLASORU / "ana.png")   # self. ile sakla!
    tk.Label(self, image=self.gorsel, bg=RENKLER["kum"]).pack(pady=(20, 0))
except tk.TclError:
    pass    # görsel yoksa program yine açılır
```

`self.gorsel` yerine düz `gorsel` yazarsan Python değişkeni silince görsel boş görünür. En sık yapılan Tkinter hatası budur.

### 2.3 Odaları listeleme ve uygun oda arama

İskeletteki `arayuz_musteri.py` bu kısmı içeriyor; sen tasarımını ve yerleşimini düzenleyeceksin.

```python
import tkinter as tk
from tkinter import messagebox, ttk

from arayuz_ana import BasePanel, hata_goster
from modeller import ODA_TIPLERI
from stil import FONTLAR, RENKLER


class MusteriPaneli(BasePanel):
    def __init__(self, uygulama, sistem):
        super().__init__(uygulama, sistem)
        self.buton(self, "Ana Sayfa", lambda: uygulama.goster("ana")).pack(anchor="w", padx=10, pady=8)

        # --- arama formu ---
        form = tk.Frame(self, bg=RENKLER["kum"])
        form.pack(fill="x", padx=10)
        self.giris = self.etiketli_kutu(form, "Giriş (GG.AA.YYYY)", 0)
        self.cikis = self.etiketli_kutu(form, "Çıkış (GG.AA.YYYY)", 1)
        self.kisi = self.etiketli_kutu(form, "Kişi", 2)
        tk.Label(form, text="Oda tipi", bg=RENKLER["kum"]).grid(row=0, column=3)
        self.tip = ttk.Combobox(form, values=("Tümü",) + ODA_TIPLERI, state="readonly", width=14)
        self.tip.current(0)
        self.tip.grid(row=1, column=3, padx=4)
        self.buton(form, "Uygun Oda Ara", self.ara).grid(row=1, column=4, padx=8)

        # --- oda tablosu (Treeview + Scrollbar) ---
        kutu = tk.Frame(self)
        kutu.pack(fill="both", expand=True, padx=10, pady=10)
        kolonlar = ("no", "tip", "kapasite", "fiyat")
        self.tablo = ttk.Treeview(kutu, columns=kolonlar, show="headings", height=10)
        for kolon, baslik in zip(kolonlar, ("Oda No", "Tip", "Kapasite", "Gecelik (TL)")):
            self.tablo.heading(kolon, text=baslik)
            self.tablo.column(kolon, anchor="center")
        kaydirma = ttk.Scrollbar(kutu, orient="vertical", command=self.tablo.yview)
        self.tablo.configure(yscrollcommand=kaydirma.set)
        self.tablo.pack(side="left", fill="both", expand=True)
        kaydirma.pack(side="right", fill="y")

    def etiketli_kutu(self, ebeveyn, yazi, sutun):
        tk.Label(ebeveyn, text=yazi, bg=RENKLER["kum"]).grid(row=0, column=sutun, padx=4)
        kutu = tk.Entry(ebeveyn, width=14)
        kutu.grid(row=1, column=sutun, padx=4)
        return kutu

    def tabloyu_doldur(self, odalar):
        self.tablo.delete(*self.tablo.get_children())
        for oda in odalar:
            self.tablo.insert("", "end", values=(oda.oda_no, oda.tip, oda.kapasite, f"{oda.fiyat:.0f}"))

    def yenile(self):
        self.tabloyu_doldur(self.sistem.odalari_getir())

    def ara(self):
        try:
            odalar = self.sistem.uygun_odalari_bul(self.giris.get(), self.cikis.get(),
                                                   self.kisi.get(), self.tip.get())
        except Exception as e:
            hata_goster(e)
            return
        self.tabloyu_doldur(odalar)
        if not odalar:
            messagebox.showinfo("Sonuç", "Bu tarihlerde uygun oda yok.")

    def onay_ozeti_goster(self, oda_no):
        """Rezervasyondan önce özet gösterir, kullanıcı Evet derse True döner."""
        gece, ara_toplam, indirim, toplam = self.sistem.ucret_hesapla(
            oda_no, self.giris.get(), self.cikis.get())
        oda = self.sistem.oda_bul(oda_no)
        metin = (f"Oda: {oda}\nGiriş: {self.giris.get()}   Çıkış: {self.cikis.get()}\n"
                 f"Gece: {gece}   Gecelik: {oda.fiyat:.0f} TL\n")
        if indirim:
            metin += f"Ara toplam: {ara_toplam:.0f} TL\n7+ gece indirimi: -{indirim:.0f} TL\n"
        metin += f"TOPLAM: {toplam:.0f} TL\n\nRezervasyon oluşturulsun mu?"
        return messagebox.askyesno("Rezervasyon özeti", metin)
```

- [ ] Panel açılınca tüm odalar tabloda görünüyor (`yenile`).
- [ ] Tarih, kişi ve tip girip "Uygun Oda Ara" → sadece uygun odalar kalıyor.
- [ ] Hatalı girişte uyarı penceresi çıkıyor, program kapanmıyor.


**🤖 Yapay zekaya yapıştır** (promptu kopyala, en alttaki dosya adlarının altına o dosyaların güncel içeriğini yapıştır ya da dosyaları ekle, gönder. Gelen kodu dosyaya yapıştır, `python main.py` ile dene, çalışıyorsa Commit + Push):

```text
Sen deneyimli bir Python ve Tkinter geliştiricisisin. Bu işi baştan sona SEN yapacaksın: ben sadece verdiğin kodu dosyaya yapıştırıp çalıştıracağım. Yarım kod, "buraya kendin ekle", "..." ya da "geri kalanı aynı" YAZMA.

PROJE: Üniversite "Bilgisayar Programlama 2" dersi için 3 kişilik ekip olarak "Mini Otel Rezervasyon Sistemi" yazıyoruz. Otel Antalya'da. Ben Yiğit (Mustafa Yiğit Koçer); görevim: ana pencere, tasarım ve müşteri paneli. Benim dosyalarım: stil.py, arayuz_ana.py, arayuz_musteri.py, gorseller/.

PROJENİN YAPISI (bunlar hazır ve çalışıyor, isimlerini değiştirme):
- Python 3.12+, sadece Tkinter (ttk dahil) ve standart kütüphane. Tek istisna: admin panelinde isteğe bağlı Matplotlib. Pillow, customtkinter vb. KULLANMA.
- Veriler data/ klasöründe JSON (odalar.json, rezervasyonlar.json, admin.json). Dosyalara sadece veri.py içindeki JsonDeposu dokunur.
- Tüm iş mantığı sistem.py içindeki OtelSistemi sınıfında. Metotları: odalari_getir(tip=None), oda_bul(oda_no), oda_ekle(oda_no, tip, kapasite, fiyat), oda_guncelle(oda_no, tip, kapasite, fiyat), oda_sil(oda_no), uygun_odalari_bul(giris, cikis, kisi, tip=None), ucret_hesapla(oda_no, giris, cikis) -> (gece, ara_toplam, indirim, toplam), rezervasyon_olustur(ad, soyad, telefon, oda_no, giris, cikis, kisi), rezervasyon_bul(rez_no), rezervasyon_iptal(rez_no), rezervasyon_guncelle(rez_no, oda_no, giris, cikis, kisi), rezervasyon_ara(metin), admin_giris(kullanici, sifre) -> bool, musterileri_getir() -> sözlük listesi (ad, soyad, telefon, rez_no, oda_no, giris, cikis, durum), doluluk(tarih) -> {"dolu": [(oda, rez)], "bos": [oda], "oran": yüzde}, istatistikler() -> {toplam_oda, toplam_rezervasyon, aktif, iptal, musteri_sayisi, gelir, en_cok_tercih_edilen_tip}.
- modeller.py: Oda (oda_no, tip, kapasite, fiyat), Musteri (ad, soyad, telefon, tam_ad), Rezervasyon (rez_no, musteri, oda_no, giris, cikis, kisi, toplam, durum, gece, aktif_mi, cakisiyor_mu), ODA_TIPLERI, tarih_coz(metin), tarih_yaz(gun). Tarihler arayüzde GG.AA.YYYY metni, içeride date.
- hatalar.py: OtelHatasi ve alt sınıfları (GecersizGirisHatasi, TarihHatasi, KayitBulunamadiHatasi, VeriHatasi...). OtelSistemi hatalı her durumda bunlardan birini fırlatır.
- arayuz_ana.py: Uygulama(tk.Tk) penceresi (sayfa_ekle, goster("ana" / "musteri" / "admin_giris" / "admin")), BasePanel(tk.Frame) (self.uygulama, self.sistem, yenile(), buton(ebeveyn, yazi, komut)), AnaEkran, hata_goster(hata) fonksiyonu.
- stil.py: OTEL_ADI, RENKLER (deniz #0E7490, kum #FAF3E3, portakal #F28C28, lacivert #1E293B, yazi, beyaz), FONTLAR (baslik, alt_baslik, normal).
- 12 oda: 101-103 Tek Kişilik, 104-106 Çift Kişilik, 201-204 Aile Odası, 301 ve 1905 Suit. Rezervasyon no ANT-1001 biçiminde. 7+ gece %10 indirim. Admin: admin / antalya07.

KURALLAR:
1. Mevcut sınıf, metot ve değişken isimlerini değiştirme; ekip aynı isimlerle çalışıyor.
2. Sadece benim dosyamı yaz. OtelSistemi'nde olmayan bir şey gerekirse onu uydurma; cevabın sonunda "Salim'den iste:" başlığıyla ne gerektiğini yaz.
3. Arayüz hesap yapmaz, her şeyi self.sistem üzerinden çağırır. Hiçbir sayı kodda sabit yazılmaz.
4. Program hiçbir hatalı girişte kapanmamalı: try/except ile yakala, hata_goster(e) ile göster.
5. Dosya yolu gerekirse Path(__file__).resolve().parent ile kur, sabit yol (C:\Users\...) yazma.
6. Aynı Frame içinde pack ve grid karıştırma. command=self.metot (parantezsiz). Görselleri self ile sakla. Treeview'i doldurmadan önce temizle.
7. Kod OOP olsun (not kriteri): her ekran sınıf, her bölüm ayrı metot. Türkçe değişken isimleri, kısa Türkçe yorumlar, öğrenci kodu gibi sade.

YAPILACAK İŞ:
MusteriPaneli'ni (arayuz_musteri.py) baştan düzenle. Mevcut metot isimleri (etiketli_kutu, tabloyu_doldur, yenile, ara, onay_ozeti_goster) KALSIN.
1. Üstte BasePanel'deki ust_bar varsa onu kullanarak "Müşteri Paneli" başlığı ve "Ana Sayfa" butonu; yoksa kendin yap.
2. ttk.Notebook ile üç sekme: "Odalar ve Arama", "Rezervasyon Yap", "Rezervasyonum". Her sekme ayrı metotta kurulsun: _odalar_sekmesi(), _rezervasyon_sekmesi(), _sorgu_sekmesi(). Bu adımda son ikisine sadece "Yakında" etiketi koy (sonraki adımlarda dolduracağım).
3. "Odalar ve Arama" sekmesi: arama formu (giriş tarihi, çıkış tarihi GG.AA.YYYY, kişi sayısı Spinbox 1-6, oda tipi Combobox: "Tümü" + ODA_TIPLERI, state="readonly") + "Uygun Oda Ara" ve "Tümünü Göster" butonları. Giriş kutusu varsayılan olarak yarının, çıkış 3 gün sonrasının tarihiyle dolu gelsin.
4. Altında Treeview tablo + dikey Scrollbar: Oda No, Tip, Kapasite, Gecelik Fiyat ("1.500 TL" biçiminde). Satırlar zebra (tag ile bir açık bir koyu). Tablonun altında "12 oda listeleniyor" gibi bir bilgi yazısı.
5. ara(): tarihler boşsa ve sadece tip seçiliyse self.sistem.odalari_getir(tip) ile filtrele (bu benim ek özelliğim: oda tipine göre filtre). Tarihler doluysa self.sistem.uygun_odalari_bul(giris, cikis, kisi, tip). Sonuç boşsa "Bu tarihlerde uygun oda yok" bilgisi. Hata olursa hata_goster(e).
6. yenile(): panel her açıldığında tüm odaları göstersin.
7. onay_ozeti_goster mevcut haliyle kalsın.
arayuz_musteri.py'nin TAMAMINI ver.

CEVABIN ŞEKLİ:
1. Önce ne yaptığını 3-4 cümleyle anlat.
2. Sonra değiştirdiğin dosyanın TAMAMINI tek kod bloğunda ver (import'lar dahil, ben dosyanın içini silip bunu yapıştıracağım). Birden fazla dosya değiştiyse her birini ayrı blokta, başında dosya adıyla ver. (Bu iş rapor ya da açıklama ise kod yerine istenen metnin tamamını ver.)
3. Sonra "Nasıl denerim" başlığıyla adım adım test listesi yaz (ne tıklayınca ne görmeliyim, hatalı giriş denemeleri dahil).
4. En sonda sunumda hocanın bu kısımla ilgili sorabileceği 3 soru ve kısa cevaplarını yaz.

DOSYALARIM (güncel halleri aşağıda):
--- arayuz_musteri.py ---
<arayuz_musteri.py içeriğini buraya yapıştır>
--- arayuz_ana.py ---
<arayuz_ana.py içeriğini buraya yapıştır>
--- stil.py ---
<stil.py içeriğini buraya yapıştır>
```

### 2.4 Rezervasyon formu ve onay özeti (13 Aralık öğlene kadar)

Akış: kullanıcı tablodan bir oda seçer → ad, soyad, telefon girer → "Rezervasyon Yap" → onay özeti (`onay_ozeti_goster`, iskelette hazır) → Evet derse `rezervasyon_olustur`.

```python
def rezervasyon_yap(self):
    secili = self.tablo.selection()
    if not secili:
        messagebox.showwarning("Uyarı", "Önce tablodan bir oda seçin.")
        return
    oda_no = self.tablo.item(secili[0])["values"][0]
    try:
        if not self.onay_ozeti_goster(oda_no):
            return
        rez = self.sistem.rezervasyon_olustur(self.ad.get(), self.soyad.get(), self.telefon.get(),
                                              oda_no, self.giris.get(), self.cikis.get(), self.kisi.get())
    except Exception as e:
        hata_goster(e)
        return
    messagebox.showinfo("Rezervasyon tamam", f"Rezervasyon numaranız: {rez.rez_no}\nBu numarayı saklayın.")
    self.ara()      # tablo güncellensin, az önce alınan oda listeden düşsün
```

- [ ] Ad, soyad, telefon kutuları.
- [ ] Onay özetinde oda, giriş, çıkış, gece, gecelik fiyat, (varsa) indirim ve toplam görünüyor. Ödev bunu açıkça istiyor.
- [ ] Başarılı rezervasyondan sonra rezervasyon numarası gösteriliyor ve form temizleniyor.


**🤖 Yapay zekaya yapıştır** (promptu kopyala, en alttaki dosya adlarının altına o dosyaların güncel içeriğini yapıştır ya da dosyaları ekle, gönder. Gelen kodu dosyaya yapıştır, `python main.py` ile dene, çalışıyorsa Commit + Push):

```text
Sen deneyimli bir Python ve Tkinter geliştiricisisin. Bu işi baştan sona SEN yapacaksın: ben sadece verdiğin kodu dosyaya yapıştırıp çalıştıracağım. Yarım kod, "buraya kendin ekle", "..." ya da "geri kalanı aynı" YAZMA.

PROJE: Üniversite "Bilgisayar Programlama 2" dersi için 3 kişilik ekip olarak "Mini Otel Rezervasyon Sistemi" yazıyoruz. Otel Antalya'da. Ben Yiğit (Mustafa Yiğit Koçer); görevim: ana pencere, tasarım ve müşteri paneli. Benim dosyalarım: stil.py, arayuz_ana.py, arayuz_musteri.py, gorseller/.

PROJENİN YAPISI (bunlar hazır ve çalışıyor, isimlerini değiştirme):
- Python 3.12+, sadece Tkinter (ttk dahil) ve standart kütüphane. Tek istisna: admin panelinde isteğe bağlı Matplotlib. Pillow, customtkinter vb. KULLANMA.
- Veriler data/ klasöründe JSON (odalar.json, rezervasyonlar.json, admin.json). Dosyalara sadece veri.py içindeki JsonDeposu dokunur.
- Tüm iş mantığı sistem.py içindeki OtelSistemi sınıfında. Metotları: odalari_getir(tip=None), oda_bul(oda_no), oda_ekle(oda_no, tip, kapasite, fiyat), oda_guncelle(oda_no, tip, kapasite, fiyat), oda_sil(oda_no), uygun_odalari_bul(giris, cikis, kisi, tip=None), ucret_hesapla(oda_no, giris, cikis) -> (gece, ara_toplam, indirim, toplam), rezervasyon_olustur(ad, soyad, telefon, oda_no, giris, cikis, kisi), rezervasyon_bul(rez_no), rezervasyon_iptal(rez_no), rezervasyon_guncelle(rez_no, oda_no, giris, cikis, kisi), rezervasyon_ara(metin), admin_giris(kullanici, sifre) -> bool, musterileri_getir() -> sözlük listesi (ad, soyad, telefon, rez_no, oda_no, giris, cikis, durum), doluluk(tarih) -> {"dolu": [(oda, rez)], "bos": [oda], "oran": yüzde}, istatistikler() -> {toplam_oda, toplam_rezervasyon, aktif, iptal, musteri_sayisi, gelir, en_cok_tercih_edilen_tip}.
- modeller.py: Oda (oda_no, tip, kapasite, fiyat), Musteri (ad, soyad, telefon, tam_ad), Rezervasyon (rez_no, musteri, oda_no, giris, cikis, kisi, toplam, durum, gece, aktif_mi, cakisiyor_mu), ODA_TIPLERI, tarih_coz(metin), tarih_yaz(gun). Tarihler arayüzde GG.AA.YYYY metni, içeride date.
- hatalar.py: OtelHatasi ve alt sınıfları (GecersizGirisHatasi, TarihHatasi, KayitBulunamadiHatasi, VeriHatasi...). OtelSistemi hatalı her durumda bunlardan birini fırlatır.
- arayuz_ana.py: Uygulama(tk.Tk) penceresi (sayfa_ekle, goster("ana" / "musteri" / "admin_giris" / "admin")), BasePanel(tk.Frame) (self.uygulama, self.sistem, yenile(), buton(ebeveyn, yazi, komut)), AnaEkran, hata_goster(hata) fonksiyonu.
- stil.py: OTEL_ADI, RENKLER (deniz #0E7490, kum #FAF3E3, portakal #F28C28, lacivert #1E293B, yazi, beyaz), FONTLAR (baslik, alt_baslik, normal).
- 12 oda: 101-103 Tek Kişilik, 104-106 Çift Kişilik, 201-204 Aile Odası, 301 ve 1905 Suit. Rezervasyon no ANT-1001 biçiminde. 7+ gece %10 indirim. Admin: admin / antalya07.

KURALLAR:
1. Mevcut sınıf, metot ve değişken isimlerini değiştirme; ekip aynı isimlerle çalışıyor.
2. Sadece benim dosyamı yaz. OtelSistemi'nde olmayan bir şey gerekirse onu uydurma; cevabın sonunda "Salim'den iste:" başlığıyla ne gerektiğini yaz.
3. Arayüz hesap yapmaz, her şeyi self.sistem üzerinden çağırır. Hiçbir sayı kodda sabit yazılmaz.
4. Program hiçbir hatalı girişte kapanmamalı: try/except ile yakala, hata_goster(e) ile göster.
5. Dosya yolu gerekirse Path(__file__).resolve().parent ile kur, sabit yol (C:\Users\...) yazma.
6. Aynı Frame içinde pack ve grid karıştırma. command=self.metot (parantezsiz). Görselleri self ile sakla. Treeview'i doldurmadan önce temizle.
7. Kod OOP olsun (not kriteri): her ekran sınıf, her bölüm ayrı metot. Türkçe değişken isimleri, kısa Türkçe yorumlar, öğrenci kodu gibi sade.

YAPILACAK İŞ:
MusteriPaneli'nin "Rezervasyon Yap" sekmesini (_rezervasyon_sekmesi) yaz:
1. Sol tarafta "Seçilen oda" kartı: kullanıcı "Odalar ve Arama" sekmesindeki tablodan bir oda seçince (<<TreeviewSelect>>) bu kartta oda no, tip, kapasite, gecelik fiyat görünsün. Ayrıca Odalar sekmesine "Bu Odayı Seç ve Rezervasyona Geç" butonu ekle, basınca bu sekmeye geçsin.
2. Sağ tarafta form: Ad, Soyad, Telefon (Entry), giriş ve çıkış tarihi ile kişi sayısı (arama formundakiler buraya otomatik kopyalansın ama değiştirilebilsin). Form altında canlı ücret önizleme: tarihler geçerliyse self.sistem.ucret_hesapla ile "5 gece x 2.500 TL = 12.500 TL" (7+ gece ise indirimli hali) yazsın; geçersizse boş kalsın.
3. "Rezervasyon Yap" butonu: oda seçilmemişse uyarı. Sonra onay_ozeti_goster(oda_no) ile özet göster (onay_ozeti_goster'ı bu sekmedeki tarih kutularını kullanacak şekilde güncelle; özet: oda, giriş, çıkış, gece, gecelik fiyat, varsa %10 indirim, toplam). Evet derse self.sistem.rezervasyon_olustur(ad, soyad, telefon, oda_no, giris, cikis, kisi).
4. Başarılıysa ayrı bir şık bilgi penceresi (Toplevel ya da messagebox): "Rezervasyonunuz alındı! Rezervasyon numaranız: ANT-1003. Lütfen not alın." Sonra form temizlensin, oda tablosu yenilensin.
5. Tüm hatalar (boş alan, kapasite, çakışma, hatalı tarih) yakalanıp hata_goster(e) ile gösterilsin, program kapanmasın.
arayuz_musteri.py'nin TAMAMINI ver.

CEVABIN ŞEKLİ:
1. Önce ne yaptığını 3-4 cümleyle anlat.
2. Sonra değiştirdiğin dosyanın TAMAMINI tek kod bloğunda ver (import'lar dahil, ben dosyanın içini silip bunu yapıştıracağım). Birden fazla dosya değiştiyse her birini ayrı blokta, başında dosya adıyla ver. (Bu iş rapor ya da açıklama ise kod yerine istenen metnin tamamını ver.)
3. Sonra "Nasıl denerim" başlığıyla adım adım test listesi yaz (ne tıklayınca ne görmeliyim, hatalı giriş denemeleri dahil).
4. En sonda sunumda hocanın bu kısımla ilgili sorabileceği 3 soru ve kısa cevaplarını yaz.

DOSYALARIM (güncel halleri aşağıda):
--- arayuz_musteri.py ---
<arayuz_musteri.py içeriğini buraya yapıştır>
--- arayuz_ana.py ---
<arayuz_ana.py içeriğini buraya yapıştır>
--- stil.py ---
<stil.py içeriğini buraya yapıştır>
```

### 2.5 Sorgulama ve iptal (13 Aralık öğleden sonra)

- [ ] Rezervasyon numarası kutusu + "Sorgula" butonu → `self.sistem.rezervasyon_bul(no)`.
- [ ] Bulunursa göster: rezervasyon no, müşteri (`rez.musteri.tam_ad`, telefon), oda bilgisi (`self.sistem.oda_bul(rez.oda_no)`), giriş, çıkış (`tarih_yaz(rez.giris)`), gece (`rez.gece`), toplam, durum.
- [ ] "İptal Et" butonu: önce `messagebox.askyesno("Emin misiniz?", ...)`, sonra `self.sistem.rezervasyon_iptal(no)`, durum yazısı "iptal" olarak güncellenir.
- [ ] Olmayan numarada `KayitBulunamadiHatasi` uyarısı çıkıyor.


**🤖 Yapay zekaya yapıştır** (promptu kopyala, en alttaki dosya adlarının altına o dosyaların güncel içeriğini yapıştır ya da dosyaları ekle, gönder. Gelen kodu dosyaya yapıştır, `python main.py` ile dene, çalışıyorsa Commit + Push):

```text
Sen deneyimli bir Python ve Tkinter geliştiricisisin. Bu işi baştan sona SEN yapacaksın: ben sadece verdiğin kodu dosyaya yapıştırıp çalıştıracağım. Yarım kod, "buraya kendin ekle", "..." ya da "geri kalanı aynı" YAZMA.

PROJE: Üniversite "Bilgisayar Programlama 2" dersi için 3 kişilik ekip olarak "Mini Otel Rezervasyon Sistemi" yazıyoruz. Otel Antalya'da. Ben Yiğit (Mustafa Yiğit Koçer); görevim: ana pencere, tasarım ve müşteri paneli. Benim dosyalarım: stil.py, arayuz_ana.py, arayuz_musteri.py, gorseller/.

PROJENİN YAPISI (bunlar hazır ve çalışıyor, isimlerini değiştirme):
- Python 3.12+, sadece Tkinter (ttk dahil) ve standart kütüphane. Tek istisna: admin panelinde isteğe bağlı Matplotlib. Pillow, customtkinter vb. KULLANMA.
- Veriler data/ klasöründe JSON (odalar.json, rezervasyonlar.json, admin.json). Dosyalara sadece veri.py içindeki JsonDeposu dokunur.
- Tüm iş mantığı sistem.py içindeki OtelSistemi sınıfında. Metotları: odalari_getir(tip=None), oda_bul(oda_no), oda_ekle(oda_no, tip, kapasite, fiyat), oda_guncelle(oda_no, tip, kapasite, fiyat), oda_sil(oda_no), uygun_odalari_bul(giris, cikis, kisi, tip=None), ucret_hesapla(oda_no, giris, cikis) -> (gece, ara_toplam, indirim, toplam), rezervasyon_olustur(ad, soyad, telefon, oda_no, giris, cikis, kisi), rezervasyon_bul(rez_no), rezervasyon_iptal(rez_no), rezervasyon_guncelle(rez_no, oda_no, giris, cikis, kisi), rezervasyon_ara(metin), admin_giris(kullanici, sifre) -> bool, musterileri_getir() -> sözlük listesi (ad, soyad, telefon, rez_no, oda_no, giris, cikis, durum), doluluk(tarih) -> {"dolu": [(oda, rez)], "bos": [oda], "oran": yüzde}, istatistikler() -> {toplam_oda, toplam_rezervasyon, aktif, iptal, musteri_sayisi, gelir, en_cok_tercih_edilen_tip}.
- modeller.py: Oda (oda_no, tip, kapasite, fiyat), Musteri (ad, soyad, telefon, tam_ad), Rezervasyon (rez_no, musteri, oda_no, giris, cikis, kisi, toplam, durum, gece, aktif_mi, cakisiyor_mu), ODA_TIPLERI, tarih_coz(metin), tarih_yaz(gun). Tarihler arayüzde GG.AA.YYYY metni, içeride date.
- hatalar.py: OtelHatasi ve alt sınıfları (GecersizGirisHatasi, TarihHatasi, KayitBulunamadiHatasi, VeriHatasi...). OtelSistemi hatalı her durumda bunlardan birini fırlatır.
- arayuz_ana.py: Uygulama(tk.Tk) penceresi (sayfa_ekle, goster("ana" / "musteri" / "admin_giris" / "admin")), BasePanel(tk.Frame) (self.uygulama, self.sistem, yenile(), buton(ebeveyn, yazi, komut)), AnaEkran, hata_goster(hata) fonksiyonu.
- stil.py: OTEL_ADI, RENKLER (deniz #0E7490, kum #FAF3E3, portakal #F28C28, lacivert #1E293B, yazi, beyaz), FONTLAR (baslik, alt_baslik, normal).
- 12 oda: 101-103 Tek Kişilik, 104-106 Çift Kişilik, 201-204 Aile Odası, 301 ve 1905 Suit. Rezervasyon no ANT-1001 biçiminde. 7+ gece %10 indirim. Admin: admin / antalya07.

KURALLAR:
1. Mevcut sınıf, metot ve değişken isimlerini değiştirme; ekip aynı isimlerle çalışıyor.
2. Sadece benim dosyamı yaz. OtelSistemi'nde olmayan bir şey gerekirse onu uydurma; cevabın sonunda "Salim'den iste:" başlığıyla ne gerektiğini yaz.
3. Arayüz hesap yapmaz, her şeyi self.sistem üzerinden çağırır. Hiçbir sayı kodda sabit yazılmaz.
4. Program hiçbir hatalı girişte kapanmamalı: try/except ile yakala, hata_goster(e) ile göster.
5. Dosya yolu gerekirse Path(__file__).resolve().parent ile kur, sabit yol (C:\Users\...) yazma.
6. Aynı Frame içinde pack ve grid karıştırma. command=self.metot (parantezsiz). Görselleri self ile sakla. Treeview'i doldurmadan önce temizle.
7. Kod OOP olsun (not kriteri): her ekran sınıf, her bölüm ayrı metot. Türkçe değişken isimleri, kısa Türkçe yorumlar, öğrenci kodu gibi sade.

YAPILACAK İŞ:
MusteriPaneli'nin "Rezervasyonum" sekmesini (_sorgu_sekmesi) yaz:
1. Ortada rezervasyon numarası kutusu (placeholder gibi gri "ANT-1001" ipucu) + "Sorgula" butonu; Enter tuşu da sorgulasın. self.sistem.rezervasyon_bul(no) kullan (büyük/küçük harf ve boşluğu OtelSistemi hallediyor).
2. Bulunursa düzenli bir bilgi kartı: Rezervasyon No, Müşteri (rez.musteri.tam_ad), Telefon, Oda (self.sistem.oda_bul(rez.oda_no) ile no ve tip), Giriş ve Çıkış (tarih_yaz ile GG.AA.YYYY), Gece (rez.gece), Kişi, Toplam Ücret ("12.500 TL"), Durum. Durum aktifse yeşil "AKTİF", iptalse kırmızı "İPTAL EDİLDİ".
3. "Rezervasyonu İptal Et" butonu: sadece aktif rezervasyonda etkin. Önce messagebox.askyesno("Emin misiniz?", "ANT-1001 numaralı rezervasyon iptal edilecek. Bu işlem geri alınamaz."), Evet ise self.sistem.rezervasyon_iptal(no), kart yenilensin, buton pasifleşsin, bilgi mesajı çıksın.
4. Olmayan numarada KayitBulunamadiHatasi hata_goster ile gösterilsin ve kart temizlensin.
5. Panel her açıldığında (yenile) bu sekmedeki kutu ve kart temizlensin.
arayuz_musteri.py'nin TAMAMINI ver.

CEVABIN ŞEKLİ:
1. Önce ne yaptığını 3-4 cümleyle anlat.
2. Sonra değiştirdiğin dosyanın TAMAMINI tek kod bloğunda ver (import'lar dahil, ben dosyanın içini silip bunu yapıştıracağım). Birden fazla dosya değiştiyse her birini ayrı blokta, başında dosya adıyla ver. (Bu iş rapor ya da açıklama ise kod yerine istenen metnin tamamını ver.)
3. Sonra "Nasıl denerim" başlığıyla adım adım test listesi yaz (ne tıklayınca ne görmeliyim, hatalı giriş denemeleri dahil).
4. En sonda sunumda hocanın bu kısımla ilgili sorabileceği 3 soru ve kısa cevaplarını yaz.

DOSYALARIM (güncel halleri aşağıda):
--- arayuz_musteri.py ---
<arayuz_musteri.py içeriğini buraya yapıştır>
--- arayuz_ana.py ---
<arayuz_ana.py içeriğini buraya yapıştır>
--- stil.py ---
<stil.py içeriğini buraya yapıştır>
```

### 2.6 Sık hatalar

- Buton tıklanınca hemen çalışıyor ya da hiç çalışmıyor → `command=self.ara()` değil `command=self.ara` yazılır (parantezsiz).
- `pack` ile `grid` aynı Frame içinde karışırsa pencere donar → bir Frame'in içinde sadece birini kullan.
- Treeview'den seçili satır: `self.tablo.item(self.tablo.selection()[0])["values"]`. Sayılar `int` olarak gelir.
- Görsel görünmüyor → `self.gorsel` ile sakla (2.2).


**🤖 Yapay zekaya yapıştır** (promptu kopyala, en alttaki dosya adlarının altına o dosyaların güncel içeriğini yapıştır ya da dosyaları ekle, gönder. Gelen kodu dosyaya yapıştır, `python main.py` ile dene, çalışıyorsa Commit + Push):

```text
Sen deneyimli bir Python ve Tkinter geliştiricisisin. Bu işi baştan sona SEN yapacaksın: ben sadece verdiğin kodu dosyaya yapıştırıp çalıştıracağım. Yarım kod, "buraya kendin ekle", "..." ya da "geri kalanı aynı" YAZMA.

PROJE: Üniversite "Bilgisayar Programlama 2" dersi için 3 kişilik ekip olarak "Mini Otel Rezervasyon Sistemi" yazıyoruz. Otel Antalya'da. Ben Yiğit (Mustafa Yiğit Koçer); görevim: ana pencere, tasarım ve müşteri paneli. Benim dosyalarım: stil.py, arayuz_ana.py, arayuz_musteri.py, gorseller/.

PROJENİN YAPISI (bunlar hazır ve çalışıyor, isimlerini değiştirme):
- Python 3.12+, sadece Tkinter (ttk dahil) ve standart kütüphane. Tek istisna: admin panelinde isteğe bağlı Matplotlib. Pillow, customtkinter vb. KULLANMA.
- Veriler data/ klasöründe JSON (odalar.json, rezervasyonlar.json, admin.json). Dosyalara sadece veri.py içindeki JsonDeposu dokunur.
- Tüm iş mantığı sistem.py içindeki OtelSistemi sınıfında. Metotları: odalari_getir(tip=None), oda_bul(oda_no), oda_ekle(oda_no, tip, kapasite, fiyat), oda_guncelle(oda_no, tip, kapasite, fiyat), oda_sil(oda_no), uygun_odalari_bul(giris, cikis, kisi, tip=None), ucret_hesapla(oda_no, giris, cikis) -> (gece, ara_toplam, indirim, toplam), rezervasyon_olustur(ad, soyad, telefon, oda_no, giris, cikis, kisi), rezervasyon_bul(rez_no), rezervasyon_iptal(rez_no), rezervasyon_guncelle(rez_no, oda_no, giris, cikis, kisi), rezervasyon_ara(metin), admin_giris(kullanici, sifre) -> bool, musterileri_getir() -> sözlük listesi (ad, soyad, telefon, rez_no, oda_no, giris, cikis, durum), doluluk(tarih) -> {"dolu": [(oda, rez)], "bos": [oda], "oran": yüzde}, istatistikler() -> {toplam_oda, toplam_rezervasyon, aktif, iptal, musteri_sayisi, gelir, en_cok_tercih_edilen_tip}.
- modeller.py: Oda (oda_no, tip, kapasite, fiyat), Musteri (ad, soyad, telefon, tam_ad), Rezervasyon (rez_no, musteri, oda_no, giris, cikis, kisi, toplam, durum, gece, aktif_mi, cakisiyor_mu), ODA_TIPLERI, tarih_coz(metin), tarih_yaz(gun). Tarihler arayüzde GG.AA.YYYY metni, içeride date.
- hatalar.py: OtelHatasi ve alt sınıfları (GecersizGirisHatasi, TarihHatasi, KayitBulunamadiHatasi, VeriHatasi...). OtelSistemi hatalı her durumda bunlardan birini fırlatır.
- arayuz_ana.py: Uygulama(tk.Tk) penceresi (sayfa_ekle, goster("ana" / "musteri" / "admin_giris" / "admin")), BasePanel(tk.Frame) (self.uygulama, self.sistem, yenile(), buton(ebeveyn, yazi, komut)), AnaEkran, hata_goster(hata) fonksiyonu.
- stil.py: OTEL_ADI, RENKLER (deniz #0E7490, kum #FAF3E3, portakal #F28C28, lacivert #1E293B, yazi, beyaz), FONTLAR (baslik, alt_baslik, normal).
- 12 oda: 101-103 Tek Kişilik, 104-106 Çift Kişilik, 201-204 Aile Odası, 301 ve 1905 Suit. Rezervasyon no ANT-1001 biçiminde. 7+ gece %10 indirim. Admin: admin / antalya07.

KURALLAR:
1. Mevcut sınıf, metot ve değişken isimlerini değiştirme; ekip aynı isimlerle çalışıyor.
2. Sadece benim dosyamı yaz. OtelSistemi'nde olmayan bir şey gerekirse onu uydurma; cevabın sonunda "Salim'den iste:" başlığıyla ne gerektiğini yaz.
3. Arayüz hesap yapmaz, her şeyi self.sistem üzerinden çağırır. Hiçbir sayı kodda sabit yazılmaz.
4. Program hiçbir hatalı girişte kapanmamalı: try/except ile yakala, hata_goster(e) ile göster.
5. Dosya yolu gerekirse Path(__file__).resolve().parent ile kur, sabit yol (C:\Users\...) yazma.
6. Aynı Frame içinde pack ve grid karıştırma. command=self.metot (parantezsiz). Görselleri self ile sakla. Treeview'i doldurmadan önce temizle.
7. Kod OOP olsun (not kriteri): her ekran sınıf, her bölüm ayrı metot. Türkçe değişken isimleri, kısa Türkçe yorumlar, öğrenci kodu gibi sade.

YAPILACAK İŞ:
Müşteri tarafının son kontrolünü ve cilasını yap:
1. Dosyalarımda şu hataları ara ve düzelt: command=self.metot() (parantezli), aynı Frame içinde pack+grid karışımı, self ile saklanmayan görseller, temizlenmeden doldurulan Treeview, yakalanmayan hatalar, sabit yazılmış sayılar, kullanılmayan import'lar.
2. Tüm akışı zihinde test et: ana ekran → müşteri paneli → arama (geçerli, geçersiz tarih, harf girilmiş kişi, ters tarih) → oda seç → rezervasyon (boş ad, kapasite aşımı, çakışma) → sorgula → iptal → tekrar iptal. Her birinde program kapanmadan anlaşılır mesaj çıkıyor mu?
3. Görsel cila: boşluklar (padx/pady) tutarlı, pencere küçültülünce düzen bozulmuyor, tüm yazılar Türkçe ve düzgün.
Düzelttiğin her dosyanın TAMAMINI ver ve neyi neden değiştirdiğini madde madde yaz.

CEVABIN ŞEKLİ:
1. Önce ne yaptığını 3-4 cümleyle anlat.
2. Sonra değiştirdiğin dosyanın TAMAMINI tek kod bloğunda ver (import'lar dahil, ben dosyanın içini silip bunu yapıştıracağım). Birden fazla dosya değiştiyse her birini ayrı blokta, başında dosya adıyla ver. (Bu iş rapor ya da açıklama ise kod yerine istenen metnin tamamını ver.)
3. Sonra "Nasıl denerim" başlığıyla adım adım test listesi yaz (ne tıklayınca ne görmeliyim, hatalı giriş denemeleri dahil).
4. En sonda sunumda hocanın bu kısımla ilgili sorabileceği 3 soru ve kısa cevaplarını yaz.

DOSYALARIM (güncel halleri aşağıda):
--- arayuz_ana.py ---
<arayuz_ana.py içeriğini buraya yapıştır>
--- arayuz_musteri.py ---
<arayuz_musteri.py içeriğini buraya yapıştır>
--- stil.py ---
<stil.py içeriğini buraya yapıştır>
```

### 2.7 Rapor ve sunum (13 Aralık akşam)

- [ ] Müşteri gereksinim analizi: müşterinin yapabildiği işlemler ve hangi gereksinimi karşıladıkları.
- [ ] Akış şemaları: genel program akışı, uygun oda arama, rezervasyon oluşturma, rezervasyon iptali. draw.io (app.diagrams.net) ücretsiz; başlangıç/bitiş oval, karar baklava, işlem dikdörtgen, hata durumları ayrı ok.
- [ ] Ana ekran ve müşteri ekranlarının ekran görüntüleri, her birinin altına 2-3 cümle açıklama.
- [ ] Müşteri tarafı hata mesajlarının ekran görüntüleri.
- [ ] Sunumda kendi slaytların: ana ekran, müşteri paneli, oda tipi filtresi.


**🤖 Yapay zekaya yapıştır** (promptu kopyala, en alttaki dosya adlarının altına o dosyaların güncel içeriğini yapıştır ya da dosyaları ekle, gönder. Gelen kodu dosyaya yapıştır, `python main.py` ile dene, çalışıyorsa Commit + Push):

```text
Sen deneyimli bir Python ve Tkinter geliştiricisisin. Bu işi baştan sona SEN yapacaksın: ben sadece verdiğin kodu dosyaya yapıştırıp çalıştıracağım. Yarım kod, "buraya kendin ekle", "..." ya da "geri kalanı aynı" YAZMA.

PROJE: Üniversite "Bilgisayar Programlama 2" dersi için 3 kişilik ekip olarak "Mini Otel Rezervasyon Sistemi" yazıyoruz. Otel Antalya'da. Ben Yiğit (Mustafa Yiğit Koçer); görevim: ana pencere, tasarım ve müşteri paneli. Benim dosyalarım: stil.py, arayuz_ana.py, arayuz_musteri.py, gorseller/.

PROJENİN YAPISI (bunlar hazır ve çalışıyor, isimlerini değiştirme):
- Python 3.12+, sadece Tkinter (ttk dahil) ve standart kütüphane. Tek istisna: admin panelinde isteğe bağlı Matplotlib. Pillow, customtkinter vb. KULLANMA.
- Veriler data/ klasöründe JSON (odalar.json, rezervasyonlar.json, admin.json). Dosyalara sadece veri.py içindeki JsonDeposu dokunur.
- Tüm iş mantığı sistem.py içindeki OtelSistemi sınıfında. Metotları: odalari_getir(tip=None), oda_bul(oda_no), oda_ekle(oda_no, tip, kapasite, fiyat), oda_guncelle(oda_no, tip, kapasite, fiyat), oda_sil(oda_no), uygun_odalari_bul(giris, cikis, kisi, tip=None), ucret_hesapla(oda_no, giris, cikis) -> (gece, ara_toplam, indirim, toplam), rezervasyon_olustur(ad, soyad, telefon, oda_no, giris, cikis, kisi), rezervasyon_bul(rez_no), rezervasyon_iptal(rez_no), rezervasyon_guncelle(rez_no, oda_no, giris, cikis, kisi), rezervasyon_ara(metin), admin_giris(kullanici, sifre) -> bool, musterileri_getir() -> sözlük listesi (ad, soyad, telefon, rez_no, oda_no, giris, cikis, durum), doluluk(tarih) -> {"dolu": [(oda, rez)], "bos": [oda], "oran": yüzde}, istatistikler() -> {toplam_oda, toplam_rezervasyon, aktif, iptal, musteri_sayisi, gelir, en_cok_tercih_edilen_tip}.
- modeller.py: Oda (oda_no, tip, kapasite, fiyat), Musteri (ad, soyad, telefon, tam_ad), Rezervasyon (rez_no, musteri, oda_no, giris, cikis, kisi, toplam, durum, gece, aktif_mi, cakisiyor_mu), ODA_TIPLERI, tarih_coz(metin), tarih_yaz(gun). Tarihler arayüzde GG.AA.YYYY metni, içeride date.
- hatalar.py: OtelHatasi ve alt sınıfları (GecersizGirisHatasi, TarihHatasi, KayitBulunamadiHatasi, VeriHatasi...). OtelSistemi hatalı her durumda bunlardan birini fırlatır.
- arayuz_ana.py: Uygulama(tk.Tk) penceresi (sayfa_ekle, goster("ana" / "musteri" / "admin_giris" / "admin")), BasePanel(tk.Frame) (self.uygulama, self.sistem, yenile(), buton(ebeveyn, yazi, komut)), AnaEkran, hata_goster(hata) fonksiyonu.
- stil.py: OTEL_ADI, RENKLER (deniz #0E7490, kum #FAF3E3, portakal #F28C28, lacivert #1E293B, yazi, beyaz), FONTLAR (baslik, alt_baslik, normal).
- 12 oda: 101-103 Tek Kişilik, 104-106 Çift Kişilik, 201-204 Aile Odası, 301 ve 1905 Suit. Rezervasyon no ANT-1001 biçiminde. 7+ gece %10 indirim. Admin: admin / antalya07.

KURALLAR:
1. Mevcut sınıf, metot ve değişken isimlerini değiştirme; ekip aynı isimlerle çalışıyor.
2. Sadece benim dosyamı yaz. OtelSistemi'nde olmayan bir şey gerekirse onu uydurma; cevabın sonunda "Salim'den iste:" başlığıyla ne gerektiğini yaz.
3. Arayüz hesap yapmaz, her şeyi self.sistem üzerinden çağırır. Hiçbir sayı kodda sabit yazılmaz.
4. Program hiçbir hatalı girişte kapanmamalı: try/except ile yakala, hata_goster(e) ile göster.
5. Dosya yolu gerekirse Path(__file__).resolve().parent ile kur, sabit yol (C:\Users\...) yazma.
6. Aynı Frame içinde pack ve grid karıştırma. command=self.metot (parantezsiz). Görselleri self ile sakla. Treeview'i doldurmadan önce temizle.
7. Kod OOP olsun (not kriteri): her ekran sınıf, her bölüm ayrı metot. Türkçe değişken isimleri, kısa Türkçe yorumlar, öğrenci kodu gibi sade.

YAPILACAK İŞ:
Proje raporunun müşteri tarafı bölümlerini ve sunum slaytlarımı YAZ (Word'e yapıştırılacak düzende, akademik ama anlaşılır Türkçe):
1. Müşteri gereksinim analizi: müşterinin yapabildiği her işlem için tablo: İşlem | Karşıladığı ödev gereksinimi | Ekran/Sekme | Kullanılan sınıf ve metot.
2. Arayüz tasarımı: renk paleti ve neden Antalya teması, ekran düzeni, kullanılabilirlik kararları (onay özeti, iptal onayı, hata mesajları).
3. Dört akış şemasını draw.io'da (app.diagrams.net) çizebileceğim şekilde adım adım tarif et: genel program akışı, uygun oda arama, rezervasyon oluşturma, rezervasyon iptali. Her şema için sırayla kutuları yaz ve tipini belirt (Başlangıç/Bitiş = oval, İşlem = dikdörtgen, Karar = baklava, Giriş/Çıkış = paralelkenar), karar kutularının Evet/Hayır oklarının nereye gittiğini ve hata durumlarını yaz. İstersen draw.io'ya içe aktarılabilecek Mermaid flowchart kodunu da ver.
4. Ekran görüntüsü açıklamaları: ana ekran, oda listesi, arama sonucu, oda tipi filtresi, rezervasyon formu, onay özeti, başarı mesajı, sorgulama kartı, iptal onayı, hata mesajları. Her biri için "[Şekil X: ...]" başlığı ve 2-3 cümle açıklama.
5. Sunum: 5 slaytlık içerik (başlık + 3-4 madde) ve her slayt için 30-40 saniyelik konuşma metni: ana ekran ve tasarım, müşteri paneli, oda tipi filtresi (ek özelliğim), rezervasyon akışı, sorgulama ve iptal. Canlı demo sırasını da yaz.

CEVABIN ŞEKLİ:
1. Önce ne yaptığını 3-4 cümleyle anlat.
2. Sonra değiştirdiğin dosyanın TAMAMINI tek kod bloğunda ver (import'lar dahil, ben dosyanın içini silip bunu yapıştıracağım). Birden fazla dosya değiştiyse her birini ayrı blokta, başında dosya adıyla ver. (Bu iş rapor ya da açıklama ise kod yerine istenen metnin tamamını ver.)
3. Sonra "Nasıl denerim" başlığıyla adım adım test listesi yaz (ne tıklayınca ne görmeliyim, hatalı giriş denemeleri dahil).
4. En sonda sunumda hocanın bu kısımla ilgili sorabileceği 3 soru ve kısa cevaplarını yaz.

DOSYALARIM (güncel halleri aşağıda):
--- arayuz_ana.py ---
<arayuz_ana.py içeriğini buraya yapıştır>
--- arayuz_musteri.py ---
<arayuz_musteri.py içeriğini buraya yapıştır>
--- stil.py ---
<stil.py içeriğini buraya yapıştır>
```

## Görev 3: Ataberk Mataracı (yönetici paneli)

Ataberk, otelin "arka ofisini" yapıyor. Ödevde en çok madde bu panelde, o yüzden sekmelerle düzenli ilerlemek önemli. Hesaplama yazmıyorsun: doluluk, gelir, arama, çakışma kontrolü `OtelSistemi`'de hazır.

### 3.0 Ekranlar

| Sekme | Ne gösterir | Kullanılan metot |
| --- | --- | --- |
| Giriş | Kullanıcı adı, şifre, hatalı girişte uyarı | `admin_giris` |
| Özet | Toplam oda, aktif rezervasyon, iptal, müşteri sayısı, toplam gelir, en çok tercih edilen tip, bugünün doluluğu | `istatistikler`, `doluluk` |
| Odalar | Tablo + ekle, güncelle, sil | `odalari_getir`, `oda_ekle`, `oda_guncelle`, `oda_sil` |
| Rezervasyonlar | Tablo, arama kutusu, detay, güncelle, iptal | `rezervasyon_ara`, `rezervasyon_bul`, `rezervasyon_guncelle`, `rezervasyon_iptal` |
| Müşteriler | Ad, soyad, telefon, rez no, oda, tarihler; arama | `musterileri_getir` |
| Doluluk | Tarih kutusu → dolu/boş odalar, oteldeki müşteriler, doluluk % | `doluluk` |
| Grafik | Önümüzdeki 14 günün doluluk grafiği | `doluluk` (3.8) |

### 3.1 Admin girişi (12 Aralık gece)

İskeletteki `arayuz_admin.py` giriş ekranını ve Odalar sekmesinin tablosunu içeriyor:

```python
import tkinter as tk
from tkinter import ttk
from arayuz_ana import BasePanel, hata_goster
from stil import FONTLAR, RENKLER


class AdminGiris(BasePanel):
    def __init__(self, uygulama, sistem):
        super().__init__(uygulama, sistem)
        tk.Label(self, text="Yönetici Girişi", font=FONTLAR["baslik"], bg=RENKLER["kum"]).pack(pady=(80, 20))
        self.kullanici = tk.Entry(self, font=FONTLAR["normal"])
        self.sifre = tk.Entry(self, font=FONTLAR["normal"], show="*")
        for etiket, kutu in (("Kullanıcı adı", self.kullanici), ("Şifre", self.sifre)):
            tk.Label(self, text=etiket, bg=RENKLER["kum"]).pack()
            kutu.pack(pady=(0, 10))
        self.buton(self, "Giriş", self.giris_yap).pack(pady=6)
        self.buton(self, "Ana Sayfa", lambda: uygulama.goster("ana")).pack()

    def yenile(self):
        self.kullanici.delete(0, tk.END)
        self.sifre.delete(0, tk.END)

    def giris_yap(self):
        if self.sistem.admin_giris(self.kullanici.get(), self.sifre.get()):
            self.uygulama.goster("admin")
        else:
            hata_goster(ValueError("Kullanıcı adı ya da şifre hatalı."))


class AdminPaneli(BasePanel):
    def __init__(self, uygulama, sistem):
        super().__init__(uygulama, sistem)
        ust = tk.Frame(self, bg=RENKLER["lacivert"])
        ust.pack(fill="x")
        tk.Label(ust, text="Yönetim", font=FONTLAR["alt_baslik"], bg=RENKLER["lacivert"],
                 fg=RENKLER["beyaz"]).pack(side="left", padx=12, pady=8)
        self.buton(ust, "Çıkış", lambda: uygulama.goster("ana")).pack(side="right", padx=8, pady=6)
        sekmeler = ttk.Notebook(self)
        sekmeler.pack(fill="both", expand=True, padx=10, pady=10)
        self.odalar_sekmesi = tk.Frame(sekmeler)
        sekmeler.add(self.odalar_sekmesi, text="Odalar")
        self.tablo = ttk.Treeview(self.odalar_sekmesi, columns=("no", "tip", "kap", "fiyat"), show="headings")
        for kolon, baslik in zip(("no", "tip", "kap", "fiyat"), ("Oda No", "Tip", "Kapasite", "Gecelik (TL)")):
            self.tablo.heading(kolon, text=baslik)
        self.tablo.pack(fill="both", expand=True)

    def yenile(self):
        self.tablo.delete(*self.tablo.get_children())
        for oda in self.sistem.odalari_getir():
            self.tablo.insert("", "end", values=(oda.oda_no, oda.tip, oda.kapasite, f"{oda.fiyat:.0f}"))
```

- [ ] Doğru bilgiyle (`admin` / `antalya07`) panel açılıyor, yanlışta uyarı çıkıyor ve panel açılmıyor.
- [ ] Şifre kutusu `show="*"` ile gizli.
- [ ] "Çıkış" ana ekrana dönüyor; tekrar girişte kutular boş (`yenile`).


**🤖 Yapay zekaya yapıştır** (promptu kopyala, en alttaki dosya adlarının altına o dosyaların güncel içeriğini yapıştır ya da dosyaları ekle, gönder. Gelen kodu dosyaya yapıştır, `python main.py` ile dene, çalışıyorsa Commit + Push):

```text
Sen deneyimli bir Python ve Tkinter geliştiricisisin. Bu işi baştan sona SEN yapacaksın: ben sadece verdiğin kodu dosyaya yapıştırıp çalıştıracağım. Yarım kod, "buraya kendin ekle", "..." ya da "geri kalanı aynı" YAZMA.

PROJE: Üniversite "Bilgisayar Programlama 2" dersi için 3 kişilik ekip olarak "Mini Otel Rezervasyon Sistemi" yazıyoruz. Otel Antalya'da. Ben Ataberk (Ataberk Mataracı); görevim: yönetici girişi ve yönetici paneli. Benim dosyalarım: arayuz_admin.py.

PROJENİN YAPISI (bunlar hazır ve çalışıyor, isimlerini değiştirme):
- Python 3.12+, sadece Tkinter (ttk dahil) ve standart kütüphane. Tek istisna: admin panelinde isteğe bağlı Matplotlib. Pillow, customtkinter vb. KULLANMA.
- Veriler data/ klasöründe JSON (odalar.json, rezervasyonlar.json, admin.json). Dosyalara sadece veri.py içindeki JsonDeposu dokunur.
- Tüm iş mantığı sistem.py içindeki OtelSistemi sınıfında. Metotları: odalari_getir(tip=None), oda_bul(oda_no), oda_ekle(oda_no, tip, kapasite, fiyat), oda_guncelle(oda_no, tip, kapasite, fiyat), oda_sil(oda_no), uygun_odalari_bul(giris, cikis, kisi, tip=None), ucret_hesapla(oda_no, giris, cikis) -> (gece, ara_toplam, indirim, toplam), rezervasyon_olustur(ad, soyad, telefon, oda_no, giris, cikis, kisi), rezervasyon_bul(rez_no), rezervasyon_iptal(rez_no), rezervasyon_guncelle(rez_no, oda_no, giris, cikis, kisi), rezervasyon_ara(metin), admin_giris(kullanici, sifre) -> bool, musterileri_getir() -> sözlük listesi (ad, soyad, telefon, rez_no, oda_no, giris, cikis, durum), doluluk(tarih) -> {"dolu": [(oda, rez)], "bos": [oda], "oran": yüzde}, istatistikler() -> {toplam_oda, toplam_rezervasyon, aktif, iptal, musteri_sayisi, gelir, en_cok_tercih_edilen_tip}.
- modeller.py: Oda (oda_no, tip, kapasite, fiyat), Musteri (ad, soyad, telefon, tam_ad), Rezervasyon (rez_no, musteri, oda_no, giris, cikis, kisi, toplam, durum, gece, aktif_mi, cakisiyor_mu), ODA_TIPLERI, tarih_coz(metin), tarih_yaz(gun). Tarihler arayüzde GG.AA.YYYY metni, içeride date.
- hatalar.py: OtelHatasi ve alt sınıfları (GecersizGirisHatasi, TarihHatasi, KayitBulunamadiHatasi, VeriHatasi...). OtelSistemi hatalı her durumda bunlardan birini fırlatır.
- arayuz_ana.py: Uygulama(tk.Tk) penceresi (sayfa_ekle, goster("ana" / "musteri" / "admin_giris" / "admin")), BasePanel(tk.Frame) (self.uygulama, self.sistem, yenile(), buton(ebeveyn, yazi, komut)), AnaEkran, hata_goster(hata) fonksiyonu.
- stil.py: OTEL_ADI, RENKLER (deniz #0E7490, kum #FAF3E3, portakal #F28C28, lacivert #1E293B, yazi, beyaz), FONTLAR (baslik, alt_baslik, normal).
- 12 oda: 101-103 Tek Kişilik, 104-106 Çift Kişilik, 201-204 Aile Odası, 301 ve 1905 Suit. Rezervasyon no ANT-1001 biçiminde. 7+ gece %10 indirim. Admin: admin / antalya07.

KURALLAR:
1. Mevcut sınıf, metot ve değişken isimlerini değiştirme; ekip aynı isimlerle çalışıyor.
2. Sadece benim dosyamı yaz. OtelSistemi'nde olmayan bir şey gerekirse onu uydurma; cevabın sonunda "Salim'den iste:" başlığıyla ne gerektiğini yaz.
3. Arayüz hesap yapmaz, her şeyi self.sistem üzerinden çağırır. Hiçbir sayı kodda sabit yazılmaz.
4. Program hiçbir hatalı girişte kapanmamalı: try/except ile yakala, hata_goster(e) ile göster.
5. Dosya yolu gerekirse Path(__file__).resolve().parent ile kur, sabit yol (C:\Users\...) yazma.
6. Aynı Frame içinde pack ve grid karıştırma. command=self.metot (parantezsiz). Görselleri self ile sakla. Treeview'i doldurmadan önce temizle.
7. Kod OOP olsun (not kriteri): her ekran sınıf, her bölüm ayrı metot. Türkçe değişken isimleri, kısa Türkçe yorumlar, öğrenci kodu gibi sade.

YAPILACAK İŞ:
AdminGiris sınıfını (arayuz_admin.py) şık ve eksiksiz yap:
1. Koyu lacivert (RENKLER["lacivert"]) üst bar ile müşteri panelinden görsel olarak ayrılsın (ödev bunu istiyor). Ortada beyaz bir kart içinde: "Yönetici Girişi" başlığı, kilit simgesi (🔒 yazısı yeterli), Kullanıcı adı ve Şifre kutuları (şifre show="*"), "Şifreyi göster" Checkbutton'ı, "Giriş Yap" ve "Ana Sayfa" butonları.
2. Enter tuşu giriş yapsın. Boş alan varsa "Kullanıcı adı ve şifre boş bırakılamaz" uyarısı.
3. giris_yap(): self.sistem.admin_giris(kullanici, sifre) True ise uygulama.goster("admin"), değilse "Kullanıcı adı ya da şifre hatalı" uyarısı, şifre kutusu temizlensin, panel açılmasın. 3 hatalı denemeden sonra butonu 10 saniye pasif yap (after ile) ve bunu kullanıcıya yaz.
4. yenile(): her açılışta kutular boşalsın, imleç kullanıcı adı kutusuna gelsin.
5. AdminPaneli sınıfına şimdilik dokunma, olduğu gibi kalsın.
arayuz_admin.py'nin TAMAMINI ver.

CEVABIN ŞEKLİ:
1. Önce ne yaptığını 3-4 cümleyle anlat.
2. Sonra değiştirdiğin dosyanın TAMAMINI tek kod bloğunda ver (import'lar dahil, ben dosyanın içini silip bunu yapıştıracağım). Birden fazla dosya değiştiyse her birini ayrı blokta, başında dosya adıyla ver. (Bu iş rapor ya da açıklama ise kod yerine istenen metnin tamamını ver.)
3. Sonra "Nasıl denerim" başlığıyla adım adım test listesi yaz (ne tıklayınca ne görmeliyim, hatalı giriş denemeleri dahil).
4. En sonda sunumda hocanın bu kısımla ilgili sorabileceği 3 soru ve kısa cevaplarını yaz.

DOSYALARIM (güncel halleri aşağıda):
--- arayuz_admin.py ---
<arayuz_admin.py içeriğini buraya yapıştır>
--- arayuz_ana.py ---
<arayuz_ana.py içeriğini buraya yapıştır>
--- stil.py ---
<stil.py içeriğini buraya yapıştır>
```

### 3.2 Sekmeler

`ttk.Notebook` ile her bölüm ayrı bir sekme. Her sekme için ayrı bir metotta kur ki `__init__` şişmesin:

```python
self.sekmeler = ttk.Notebook(self)
self.sekmeler.pack(fill="both", expand=True, padx=10, pady=10)
self.ozet_sekmesini_kur()
self.oda_sekmesini_kur()
self.rezervasyon_sekmesini_kur()
self.musteri_sekmesini_kur()
self.doluluk_sekmesini_kur()
self.grafik_sekmesini_kur()

def yenile(self):          # panel her açıldığında
    self.ozeti_yenile()
    self.oda_tablosunu_yenile()
    self.rezervasyon_tablosunu_yenile()
    self.musteri_tablosunu_yenile()
```

Bir sekmede değişiklik yapılınca (oda silme, iptal) `self.yenile()` çağır, diğer sekmeler de güncellensin.


**🤖 Yapay zekaya yapıştır** (promptu kopyala, en alttaki dosya adlarının altına o dosyaların güncel içeriğini yapıştır ya da dosyaları ekle, gönder. Gelen kodu dosyaya yapıştır, `python main.py` ile dene, çalışıyorsa Commit + Push):

```text
Sen deneyimli bir Python ve Tkinter geliştiricisisin. Bu işi baştan sona SEN yapacaksın: ben sadece verdiğin kodu dosyaya yapıştırıp çalıştıracağım. Yarım kod, "buraya kendin ekle", "..." ya da "geri kalanı aynı" YAZMA.

PROJE: Üniversite "Bilgisayar Programlama 2" dersi için 3 kişilik ekip olarak "Mini Otel Rezervasyon Sistemi" yazıyoruz. Otel Antalya'da. Ben Ataberk (Ataberk Mataracı); görevim: yönetici girişi ve yönetici paneli. Benim dosyalarım: arayuz_admin.py.

PROJENİN YAPISI (bunlar hazır ve çalışıyor, isimlerini değiştirme):
- Python 3.12+, sadece Tkinter (ttk dahil) ve standart kütüphane. Tek istisna: admin panelinde isteğe bağlı Matplotlib. Pillow, customtkinter vb. KULLANMA.
- Veriler data/ klasöründe JSON (odalar.json, rezervasyonlar.json, admin.json). Dosyalara sadece veri.py içindeki JsonDeposu dokunur.
- Tüm iş mantığı sistem.py içindeki OtelSistemi sınıfında. Metotları: odalari_getir(tip=None), oda_bul(oda_no), oda_ekle(oda_no, tip, kapasite, fiyat), oda_guncelle(oda_no, tip, kapasite, fiyat), oda_sil(oda_no), uygun_odalari_bul(giris, cikis, kisi, tip=None), ucret_hesapla(oda_no, giris, cikis) -> (gece, ara_toplam, indirim, toplam), rezervasyon_olustur(ad, soyad, telefon, oda_no, giris, cikis, kisi), rezervasyon_bul(rez_no), rezervasyon_iptal(rez_no), rezervasyon_guncelle(rez_no, oda_no, giris, cikis, kisi), rezervasyon_ara(metin), admin_giris(kullanici, sifre) -> bool, musterileri_getir() -> sözlük listesi (ad, soyad, telefon, rez_no, oda_no, giris, cikis, durum), doluluk(tarih) -> {"dolu": [(oda, rez)], "bos": [oda], "oran": yüzde}, istatistikler() -> {toplam_oda, toplam_rezervasyon, aktif, iptal, musteri_sayisi, gelir, en_cok_tercih_edilen_tip}.
- modeller.py: Oda (oda_no, tip, kapasite, fiyat), Musteri (ad, soyad, telefon, tam_ad), Rezervasyon (rez_no, musteri, oda_no, giris, cikis, kisi, toplam, durum, gece, aktif_mi, cakisiyor_mu), ODA_TIPLERI, tarih_coz(metin), tarih_yaz(gun). Tarihler arayüzde GG.AA.YYYY metni, içeride date.
- hatalar.py: OtelHatasi ve alt sınıfları (GecersizGirisHatasi, TarihHatasi, KayitBulunamadiHatasi, VeriHatasi...). OtelSistemi hatalı her durumda bunlardan birini fırlatır.
- arayuz_ana.py: Uygulama(tk.Tk) penceresi (sayfa_ekle, goster("ana" / "musteri" / "admin_giris" / "admin")), BasePanel(tk.Frame) (self.uygulama, self.sistem, yenile(), buton(ebeveyn, yazi, komut)), AnaEkran, hata_goster(hata) fonksiyonu.
- stil.py: OTEL_ADI, RENKLER (deniz #0E7490, kum #FAF3E3, portakal #F28C28, lacivert #1E293B, yazi, beyaz), FONTLAR (baslik, alt_baslik, normal).
- 12 oda: 101-103 Tek Kişilik, 104-106 Çift Kişilik, 201-204 Aile Odası, 301 ve 1905 Suit. Rezervasyon no ANT-1001 biçiminde. 7+ gece %10 indirim. Admin: admin / antalya07.

KURALLAR:
1. Mevcut sınıf, metot ve değişken isimlerini değiştirme; ekip aynı isimlerle çalışıyor.
2. Sadece benim dosyamı yaz. OtelSistemi'nde olmayan bir şey gerekirse onu uydurma; cevabın sonunda "Salim'den iste:" başlığıyla ne gerektiğini yaz.
3. Arayüz hesap yapmaz, her şeyi self.sistem üzerinden çağırır. Hiçbir sayı kodda sabit yazılmaz.
4. Program hiçbir hatalı girişte kapanmamalı: try/except ile yakala, hata_goster(e) ile göster.
5. Dosya yolu gerekirse Path(__file__).resolve().parent ile kur, sabit yol (C:\Users\...) yazma.
6. Aynı Frame içinde pack ve grid karıştırma. command=self.metot (parantezsiz). Görselleri self ile sakla. Treeview'i doldurmadan önce temizle.
7. Kod OOP olsun (not kriteri): her ekran sınıf, her bölüm ayrı metot. Türkçe değişken isimleri, kısa Türkçe yorumlar, öğrenci kodu gibi sade.

YAPILACAK İŞ:
AdminPaneli'nin iskeletini kur (AdminGiris'e dokunma):
1. Üstte koyu lacivert bar: solda "Yönetim Paneli · " + OTEL_ADI, sağda "Çıkış" butonu (uygulama.goster("ana")).
2. ttk.Notebook ile 6 sekme: Özet, Odalar, Rezervasyonlar, Müşteriler, Doluluk, Grafik. Her sekme ayrı metotta kurulsun: _ozet_sekmesi, _odalar_sekmesi, _rezervasyonlar_sekmesi, _musteriler_sekmesi, _doluluk_sekmesi, _grafik_sekmesi. Odalar sekmesine mevcut oda tablosunu taşı (self.tablo adı korunsun ya da self.oda_tablosu yap, ama yenile() çalışsın). Diğer sekmelere şimdilik "Yakında" etiketi koy.
3. yenile(): her sekmenin kendi yenileme metodunu çağırsın (_ozet_yenile, _odalar_yenile, ... henüz boş olanlar pass). Bir sekmede veri değişince (oda silme, iptal) self.yenile() çağrılacak, böylece tüm sekmeler güncel kalacak.
4. Yardımcı metot: tablo_olustur(ebeveyn, kolonlar, basliklar, genislikler) → Scrollbar'lı Treeview döndürsün; tüm sekmeler bunu kullanacak. tabloyu_temizle(tablo) da ekle.
arayuz_admin.py'nin TAMAMINI ver.

CEVABIN ŞEKLİ:
1. Önce ne yaptığını 3-4 cümleyle anlat.
2. Sonra değiştirdiğin dosyanın TAMAMINI tek kod bloğunda ver (import'lar dahil, ben dosyanın içini silip bunu yapıştıracağım). Birden fazla dosya değiştiyse her birini ayrı blokta, başında dosya adıyla ver. (Bu iş rapor ya da açıklama ise kod yerine istenen metnin tamamını ver.)
3. Sonra "Nasıl denerim" başlığıyla adım adım test listesi yaz (ne tıklayınca ne görmeliyim, hatalı giriş denemeleri dahil).
4. En sonda sunumda hocanın bu kısımla ilgili sorabileceği 3 soru ve kısa cevaplarını yaz.

DOSYALARIM (güncel halleri aşağıda):
--- arayuz_admin.py ---
<arayuz_admin.py içeriğini buraya yapıştır>
--- arayuz_ana.py ---
<arayuz_ana.py içeriğini buraya yapıştır>
--- stil.py ---
<stil.py içeriğini buraya yapıştır>
```

### 3.3 Özet dashboard (13 Aralık sabah)

- [ ] `self.sistem.istatistikler()` sözlüğündeki değerleri büyük kutucuklar (Label) halinde göster: Toplam Oda, Aktif Rezervasyon, İptal, Müşteri, Toplam Gelir (TL).
- [ ] Bugünün doluluğu: `self.sistem.doluluk(date.today())["oran"]`.
- [ ] Ödev uyarısı: bu değerler **asla kodda sabit yazılmaz**, hep `OtelSistemi`'den gelir.


**🤖 Yapay zekaya yapıştır** (promptu kopyala, en alttaki dosya adlarının altına o dosyaların güncel içeriğini yapıştır ya da dosyaları ekle, gönder. Gelen kodu dosyaya yapıştır, `python main.py` ile dene, çalışıyorsa Commit + Push):

```text
Sen deneyimli bir Python ve Tkinter geliştiricisisin. Bu işi baştan sona SEN yapacaksın: ben sadece verdiğin kodu dosyaya yapıştırıp çalıştıracağım. Yarım kod, "buraya kendin ekle", "..." ya da "geri kalanı aynı" YAZMA.

PROJE: Üniversite "Bilgisayar Programlama 2" dersi için 3 kişilik ekip olarak "Mini Otel Rezervasyon Sistemi" yazıyoruz. Otel Antalya'da. Ben Ataberk (Ataberk Mataracı); görevim: yönetici girişi ve yönetici paneli. Benim dosyalarım: arayuz_admin.py.

PROJENİN YAPISI (bunlar hazır ve çalışıyor, isimlerini değiştirme):
- Python 3.12+, sadece Tkinter (ttk dahil) ve standart kütüphane. Tek istisna: admin panelinde isteğe bağlı Matplotlib. Pillow, customtkinter vb. KULLANMA.
- Veriler data/ klasöründe JSON (odalar.json, rezervasyonlar.json, admin.json). Dosyalara sadece veri.py içindeki JsonDeposu dokunur.
- Tüm iş mantığı sistem.py içindeki OtelSistemi sınıfında. Metotları: odalari_getir(tip=None), oda_bul(oda_no), oda_ekle(oda_no, tip, kapasite, fiyat), oda_guncelle(oda_no, tip, kapasite, fiyat), oda_sil(oda_no), uygun_odalari_bul(giris, cikis, kisi, tip=None), ucret_hesapla(oda_no, giris, cikis) -> (gece, ara_toplam, indirim, toplam), rezervasyon_olustur(ad, soyad, telefon, oda_no, giris, cikis, kisi), rezervasyon_bul(rez_no), rezervasyon_iptal(rez_no), rezervasyon_guncelle(rez_no, oda_no, giris, cikis, kisi), rezervasyon_ara(metin), admin_giris(kullanici, sifre) -> bool, musterileri_getir() -> sözlük listesi (ad, soyad, telefon, rez_no, oda_no, giris, cikis, durum), doluluk(tarih) -> {"dolu": [(oda, rez)], "bos": [oda], "oran": yüzde}, istatistikler() -> {toplam_oda, toplam_rezervasyon, aktif, iptal, musteri_sayisi, gelir, en_cok_tercih_edilen_tip}.
- modeller.py: Oda (oda_no, tip, kapasite, fiyat), Musteri (ad, soyad, telefon, tam_ad), Rezervasyon (rez_no, musteri, oda_no, giris, cikis, kisi, toplam, durum, gece, aktif_mi, cakisiyor_mu), ODA_TIPLERI, tarih_coz(metin), tarih_yaz(gun). Tarihler arayüzde GG.AA.YYYY metni, içeride date.
- hatalar.py: OtelHatasi ve alt sınıfları (GecersizGirisHatasi, TarihHatasi, KayitBulunamadiHatasi, VeriHatasi...). OtelSistemi hatalı her durumda bunlardan birini fırlatır.
- arayuz_ana.py: Uygulama(tk.Tk) penceresi (sayfa_ekle, goster("ana" / "musteri" / "admin_giris" / "admin")), BasePanel(tk.Frame) (self.uygulama, self.sistem, yenile(), buton(ebeveyn, yazi, komut)), AnaEkran, hata_goster(hata) fonksiyonu.
- stil.py: OTEL_ADI, RENKLER (deniz #0E7490, kum #FAF3E3, portakal #F28C28, lacivert #1E293B, yazi, beyaz), FONTLAR (baslik, alt_baslik, normal).
- 12 oda: 101-103 Tek Kişilik, 104-106 Çift Kişilik, 201-204 Aile Odası, 301 ve 1905 Suit. Rezervasyon no ANT-1001 biçiminde. 7+ gece %10 indirim. Admin: admin / antalya07.

KURALLAR:
1. Mevcut sınıf, metot ve değişken isimlerini değiştirme; ekip aynı isimlerle çalışıyor.
2. Sadece benim dosyamı yaz. OtelSistemi'nde olmayan bir şey gerekirse onu uydurma; cevabın sonunda "Salim'den iste:" başlığıyla ne gerektiğini yaz.
3. Arayüz hesap yapmaz, her şeyi self.sistem üzerinden çağırır. Hiçbir sayı kodda sabit yazılmaz.
4. Program hiçbir hatalı girişte kapanmamalı: try/except ile yakala, hata_goster(e) ile göster.
5. Dosya yolu gerekirse Path(__file__).resolve().parent ile kur, sabit yol (C:\Users\...) yazma.
6. Aynı Frame içinde pack ve grid karıştırma. command=self.metot (parantezsiz). Görselleri self ile sakla. Treeview'i doldurmadan önce temizle.
7. Kod OOP olsun (not kriteri): her ekran sınıf, her bölüm ayrı metot. Türkçe değişken isimleri, kısa Türkçe yorumlar, öğrenci kodu gibi sade.

YAPILACAK İŞ:
AdminPaneli'nin "Özet" sekmesini (_ozet_sekmesi + _ozet_yenile) yaz:
1. 3x2 kart düzeni (grid): Toplam Oda, Aktif Rezervasyon, İptal Edilen, Müşteri Sayısı, Toplam Gelir, En Çok Tercih Edilen Oda Tipi. Her kart beyaz zemin, üstte küçük gri başlık, altta büyük renkli sayı (FONTLAR'da yoksa ("Segoe UI", 26, "bold")). Gelir "45.000 TL" biçiminde binlik ayraçlı.
2. Kartların altında geniş bir "Bugünün doluluğu" şeridi: self.sistem.doluluk(date.today()) ile "12 odadan 3'ü dolu · %25" ve ttk.Progressbar ile görsel çubuk.
3. Altında "Son 5 rezervasyon" küçük tablosu (self.sistem.rezervasyon_ara("") listesinin sonu): Rez No, Müşteri, Oda, Giriş, Durum.
4. Değerlerin HİÇBİRİ kodda sabit olmasın; hepsi self.sistem.istatistikler() ve doluluk()'tan gelsin. _ozet_yenile() çağrılınca güncellensin.
arayuz_admin.py'nin TAMAMINI ver.

CEVABIN ŞEKLİ:
1. Önce ne yaptığını 3-4 cümleyle anlat.
2. Sonra değiştirdiğin dosyanın TAMAMINI tek kod bloğunda ver (import'lar dahil, ben dosyanın içini silip bunu yapıştıracağım). Birden fazla dosya değiştiyse her birini ayrı blokta, başında dosya adıyla ver. (Bu iş rapor ya da açıklama ise kod yerine istenen metnin tamamını ver.)
3. Sonra "Nasıl denerim" başlığıyla adım adım test listesi yaz (ne tıklayınca ne görmeliyim, hatalı giriş denemeleri dahil).
4. En sonda sunumda hocanın bu kısımla ilgili sorabileceği 3 soru ve kısa cevaplarını yaz.

DOSYALARIM (güncel halleri aşağıda):
--- arayuz_admin.py ---
<arayuz_admin.py içeriğini buraya yapıştır>
--- stil.py ---
<stil.py içeriğini buraya yapıştır>
```

### 3.4 Oda yönetimi (13 Aralık sabah)

- [ ] Tablonun altında dört kutu (oda no, tip için Combobox `ODA_TIPLERI`, kapasite, fiyat) ve Ekle / Güncelle / Sil butonları.
- [ ] Tablodan bir satır seçilince kutular o odanın bilgileriyle dolsun (`self.tablo.bind("<<TreeviewSelect>>", self.oda_secildi)`).
- [ ] Sil'den önce `askyesno` ile onay; aktif rezervasyonlu oda için `OtelSistemi` uyarı verir, sen sadece `hata_goster(e)` ile gösterirsin.
- [ ] Fiyat güncelleyince program kapatıp açıldığında yeni fiyat duruyor mu? (Ödev bunu özellikle istiyor.)


**🤖 Yapay zekaya yapıştır** (promptu kopyala, en alttaki dosya adlarının altına o dosyaların güncel içeriğini yapıştır ya da dosyaları ekle, gönder. Gelen kodu dosyaya yapıştır, `python main.py` ile dene, çalışıyorsa Commit + Push):

```text
Sen deneyimli bir Python ve Tkinter geliştiricisisin. Bu işi baştan sona SEN yapacaksın: ben sadece verdiğin kodu dosyaya yapıştırıp çalıştıracağım. Yarım kod, "buraya kendin ekle", "..." ya da "geri kalanı aynı" YAZMA.

PROJE: Üniversite "Bilgisayar Programlama 2" dersi için 3 kişilik ekip olarak "Mini Otel Rezervasyon Sistemi" yazıyoruz. Otel Antalya'da. Ben Ataberk (Ataberk Mataracı); görevim: yönetici girişi ve yönetici paneli. Benim dosyalarım: arayuz_admin.py.

PROJENİN YAPISI (bunlar hazır ve çalışıyor, isimlerini değiştirme):
- Python 3.12+, sadece Tkinter (ttk dahil) ve standart kütüphane. Tek istisna: admin panelinde isteğe bağlı Matplotlib. Pillow, customtkinter vb. KULLANMA.
- Veriler data/ klasöründe JSON (odalar.json, rezervasyonlar.json, admin.json). Dosyalara sadece veri.py içindeki JsonDeposu dokunur.
- Tüm iş mantığı sistem.py içindeki OtelSistemi sınıfında. Metotları: odalari_getir(tip=None), oda_bul(oda_no), oda_ekle(oda_no, tip, kapasite, fiyat), oda_guncelle(oda_no, tip, kapasite, fiyat), oda_sil(oda_no), uygun_odalari_bul(giris, cikis, kisi, tip=None), ucret_hesapla(oda_no, giris, cikis) -> (gece, ara_toplam, indirim, toplam), rezervasyon_olustur(ad, soyad, telefon, oda_no, giris, cikis, kisi), rezervasyon_bul(rez_no), rezervasyon_iptal(rez_no), rezervasyon_guncelle(rez_no, oda_no, giris, cikis, kisi), rezervasyon_ara(metin), admin_giris(kullanici, sifre) -> bool, musterileri_getir() -> sözlük listesi (ad, soyad, telefon, rez_no, oda_no, giris, cikis, durum), doluluk(tarih) -> {"dolu": [(oda, rez)], "bos": [oda], "oran": yüzde}, istatistikler() -> {toplam_oda, toplam_rezervasyon, aktif, iptal, musteri_sayisi, gelir, en_cok_tercih_edilen_tip}.
- modeller.py: Oda (oda_no, tip, kapasite, fiyat), Musteri (ad, soyad, telefon, tam_ad), Rezervasyon (rez_no, musteri, oda_no, giris, cikis, kisi, toplam, durum, gece, aktif_mi, cakisiyor_mu), ODA_TIPLERI, tarih_coz(metin), tarih_yaz(gun). Tarihler arayüzde GG.AA.YYYY metni, içeride date.
- hatalar.py: OtelHatasi ve alt sınıfları (GecersizGirisHatasi, TarihHatasi, KayitBulunamadiHatasi, VeriHatasi...). OtelSistemi hatalı her durumda bunlardan birini fırlatır.
- arayuz_ana.py: Uygulama(tk.Tk) penceresi (sayfa_ekle, goster("ana" / "musteri" / "admin_giris" / "admin")), BasePanel(tk.Frame) (self.uygulama, self.sistem, yenile(), buton(ebeveyn, yazi, komut)), AnaEkran, hata_goster(hata) fonksiyonu.
- stil.py: OTEL_ADI, RENKLER (deniz #0E7490, kum #FAF3E3, portakal #F28C28, lacivert #1E293B, yazi, beyaz), FONTLAR (baslik, alt_baslik, normal).
- 12 oda: 101-103 Tek Kişilik, 104-106 Çift Kişilik, 201-204 Aile Odası, 301 ve 1905 Suit. Rezervasyon no ANT-1001 biçiminde. 7+ gece %10 indirim. Admin: admin / antalya07.

KURALLAR:
1. Mevcut sınıf, metot ve değişken isimlerini değiştirme; ekip aynı isimlerle çalışıyor.
2. Sadece benim dosyamı yaz. OtelSistemi'nde olmayan bir şey gerekirse onu uydurma; cevabın sonunda "Salim'den iste:" başlığıyla ne gerektiğini yaz.
3. Arayüz hesap yapmaz, her şeyi self.sistem üzerinden çağırır. Hiçbir sayı kodda sabit yazılmaz.
4. Program hiçbir hatalı girişte kapanmamalı: try/except ile yakala, hata_goster(e) ile göster.
5. Dosya yolu gerekirse Path(__file__).resolve().parent ile kur, sabit yol (C:\Users\...) yazma.
6. Aynı Frame içinde pack ve grid karıştırma. command=self.metot (parantezsiz). Görselleri self ile sakla. Treeview'i doldurmadan önce temizle.
7. Kod OOP olsun (not kriteri): her ekran sınıf, her bölüm ayrı metot. Türkçe değişken isimleri, kısa Türkçe yorumlar, öğrenci kodu gibi sade.

YAPILACAK İŞ:
AdminPaneli'nin "Odalar" sekmesini tamamla:
1. Üstte oda tablosu: Oda No, Tip, Kapasite, Gecelik Fiyat ("1.500 TL"), ve bugün dolu mu (doluluk'tan "Dolu"/"Boş").
2. Altında form: Oda No (Entry), Tip (Combobox, ODA_TIPLERI, state="readonly"), Kapasite (Spinbox 1-10), Gecelik Fiyat (Entry). Butonlar: Ekle, Güncelle, Sil, Temizle.
3. Tablodan satır seçilince (<<TreeviewSelect>>, metot adı oda_secildi) form o odanın bilgileriyle dolsun ve Oda No kutusu güncelleme sırasında kilitlensin (state="disabled"); Temizle ile açılsın.
4. Ekle → self.sistem.oda_ekle(no, tip, kapasite, fiyat); Güncelle → self.sistem.oda_guncelle(no, tip, kapasite, fiyat); Sil → önce askyesno("Oda silinsin mi?"), sonra self.sistem.oda_sil(no). Kontrolleri (aynı numara, aktif rezervasyonlu oda, sayı yerine yazı, negatif fiyat) OtelSistemi yapıyor; sen sadece try/except ile hata_goster(e).
5. Başarılı her işlemden sonra yeşil kısa bir bilgi yazısı ("105 numaralı oda güncellendi"), form temizlensin ve self.yenile() (tüm sekmeler güncellensin).
arayuz_admin.py'nin TAMAMINI ver. "Nasıl denerim" kısmında fiyat güncellemesinin program kapatılıp açılınca kaldığını nasıl test edeceğimi de yaz.

CEVABIN ŞEKLİ:
1. Önce ne yaptığını 3-4 cümleyle anlat.
2. Sonra değiştirdiğin dosyanın TAMAMINI tek kod bloğunda ver (import'lar dahil, ben dosyanın içini silip bunu yapıştıracağım). Birden fazla dosya değiştiyse her birini ayrı blokta, başında dosya adıyla ver. (Bu iş rapor ya da açıklama ise kod yerine istenen metnin tamamını ver.)
3. Sonra "Nasıl denerim" başlığıyla adım adım test listesi yaz (ne tıklayınca ne görmeliyim, hatalı giriş denemeleri dahil).
4. En sonda sunumda hocanın bu kısımla ilgili sorabileceği 3 soru ve kısa cevaplarını yaz.

DOSYALARIM (güncel halleri aşağıda):
--- arayuz_admin.py ---
<arayuz_admin.py içeriğini buraya yapıştır>
--- stil.py ---
<stil.py içeriğini buraya yapıştır>
```

### 3.5 Rezervasyon yönetimi (13 Aralık öğleden sonra)

- [ ] Tablo sütunları: Rez No, Müşteri, Oda, Giriş, Çıkış, Kişi, Toplam, Durum.
- [ ] Arama kutusu: her tuşta ya da "Ara" butonunda `self.sistem.rezervasyon_ara(metin)`.
- [ ] Detay: seçili rezervasyonun tüm bilgileri `messagebox.showinfo` ya da yan panelde.
- [ ] Güncelle: oda, giriş, çıkış, kişi kutuları → `rezervasyon_guncelle(...)`. Çakışma kontrolünü `OtelSistemi` yapıyor.
- [ ] İptal: `askyesno` → `rezervasyon_iptal(...)` → `self.yenile()`.


**🤖 Yapay zekaya yapıştır** (promptu kopyala, en alttaki dosya adlarının altına o dosyaların güncel içeriğini yapıştır ya da dosyaları ekle, gönder. Gelen kodu dosyaya yapıştır, `python main.py` ile dene, çalışıyorsa Commit + Push):

```text
Sen deneyimli bir Python ve Tkinter geliştiricisisin. Bu işi baştan sona SEN yapacaksın: ben sadece verdiğin kodu dosyaya yapıştırıp çalıştıracağım. Yarım kod, "buraya kendin ekle", "..." ya da "geri kalanı aynı" YAZMA.

PROJE: Üniversite "Bilgisayar Programlama 2" dersi için 3 kişilik ekip olarak "Mini Otel Rezervasyon Sistemi" yazıyoruz. Otel Antalya'da. Ben Ataberk (Ataberk Mataracı); görevim: yönetici girişi ve yönetici paneli. Benim dosyalarım: arayuz_admin.py.

PROJENİN YAPISI (bunlar hazır ve çalışıyor, isimlerini değiştirme):
- Python 3.12+, sadece Tkinter (ttk dahil) ve standart kütüphane. Tek istisna: admin panelinde isteğe bağlı Matplotlib. Pillow, customtkinter vb. KULLANMA.
- Veriler data/ klasöründe JSON (odalar.json, rezervasyonlar.json, admin.json). Dosyalara sadece veri.py içindeki JsonDeposu dokunur.
- Tüm iş mantığı sistem.py içindeki OtelSistemi sınıfında. Metotları: odalari_getir(tip=None), oda_bul(oda_no), oda_ekle(oda_no, tip, kapasite, fiyat), oda_guncelle(oda_no, tip, kapasite, fiyat), oda_sil(oda_no), uygun_odalari_bul(giris, cikis, kisi, tip=None), ucret_hesapla(oda_no, giris, cikis) -> (gece, ara_toplam, indirim, toplam), rezervasyon_olustur(ad, soyad, telefon, oda_no, giris, cikis, kisi), rezervasyon_bul(rez_no), rezervasyon_iptal(rez_no), rezervasyon_guncelle(rez_no, oda_no, giris, cikis, kisi), rezervasyon_ara(metin), admin_giris(kullanici, sifre) -> bool, musterileri_getir() -> sözlük listesi (ad, soyad, telefon, rez_no, oda_no, giris, cikis, durum), doluluk(tarih) -> {"dolu": [(oda, rez)], "bos": [oda], "oran": yüzde}, istatistikler() -> {toplam_oda, toplam_rezervasyon, aktif, iptal, musteri_sayisi, gelir, en_cok_tercih_edilen_tip}.
- modeller.py: Oda (oda_no, tip, kapasite, fiyat), Musteri (ad, soyad, telefon, tam_ad), Rezervasyon (rez_no, musteri, oda_no, giris, cikis, kisi, toplam, durum, gece, aktif_mi, cakisiyor_mu), ODA_TIPLERI, tarih_coz(metin), tarih_yaz(gun). Tarihler arayüzde GG.AA.YYYY metni, içeride date.
- hatalar.py: OtelHatasi ve alt sınıfları (GecersizGirisHatasi, TarihHatasi, KayitBulunamadiHatasi, VeriHatasi...). OtelSistemi hatalı her durumda bunlardan birini fırlatır.
- arayuz_ana.py: Uygulama(tk.Tk) penceresi (sayfa_ekle, goster("ana" / "musteri" / "admin_giris" / "admin")), BasePanel(tk.Frame) (self.uygulama, self.sistem, yenile(), buton(ebeveyn, yazi, komut)), AnaEkran, hata_goster(hata) fonksiyonu.
- stil.py: OTEL_ADI, RENKLER (deniz #0E7490, kum #FAF3E3, portakal #F28C28, lacivert #1E293B, yazi, beyaz), FONTLAR (baslik, alt_baslik, normal).
- 12 oda: 101-103 Tek Kişilik, 104-106 Çift Kişilik, 201-204 Aile Odası, 301 ve 1905 Suit. Rezervasyon no ANT-1001 biçiminde. 7+ gece %10 indirim. Admin: admin / antalya07.

KURALLAR:
1. Mevcut sınıf, metot ve değişken isimlerini değiştirme; ekip aynı isimlerle çalışıyor.
2. Sadece benim dosyamı yaz. OtelSistemi'nde olmayan bir şey gerekirse onu uydurma; cevabın sonunda "Salim'den iste:" başlığıyla ne gerektiğini yaz.
3. Arayüz hesap yapmaz, her şeyi self.sistem üzerinden çağırır. Hiçbir sayı kodda sabit yazılmaz.
4. Program hiçbir hatalı girişte kapanmamalı: try/except ile yakala, hata_goster(e) ile göster.
5. Dosya yolu gerekirse Path(__file__).resolve().parent ile kur, sabit yol (C:\Users\...) yazma.
6. Aynı Frame içinde pack ve grid karıştırma. command=self.metot (parantezsiz). Görselleri self ile sakla. Treeview'i doldurmadan önce temizle.
7. Kod OOP olsun (not kriteri): her ekran sınıf, her bölüm ayrı metot. Türkçe değişken isimleri, kısa Türkçe yorumlar, öğrenci kodu gibi sade.

YAPILACAK İŞ:
AdminPaneli'nin "Rezervasyonlar" sekmesini yaz:
1. Üstte arama kutusu ("Rez no, ad, telefon ya da oda no ile ara") ve durum filtresi (Combobox: Tümü / Aktif / İptal). Her tuşta (<KeyRelease>) self.sistem.rezervasyon_ara(metin) ile tablo filtrelensin.
2. Tablo: Rez No, Müşteri, Telefon, Oda, Giriş, Çıkış, Gece, Kişi, Toplam, Durum. İptal edilenler gri ve üstü çizili gibi görünsün (tag ile gri yazı). Tarihler tarih_yaz ile.
3. Butonlar: Detay, Güncelle, İptal Et. Seçim yoksa uyarı.
 - Detay: tüm bilgiler (oda tipi, gecelik fiyat, gece, indirim varsa) düzgün bir messagebox.showinfo ya da Toplevel'de.
 - Güncelle: bir Toplevel pencere açılsın; Oda No (Combobox, tüm odalar), Giriş, Çıkış, Kişi kutuları mevcut değerlerle dolu; Kaydet → self.sistem.rezervasyon_guncelle(rez_no, oda_no, giris, cikis, kisi). Çakışma kontrolünü OtelSistemi yapıyor, hatayı göster. Başarılıysa yeni toplamı bildir, pencereyi kapat.
 - İptal Et: sadece aktiflerde; askyesno → self.sistem.rezervasyon_iptal(no).
4. Her işlemden sonra self.yenile().
5. Tablonun altında "Toplam 8 rezervasyon · 6 aktif · 2 iptal" bilgi satırı.
arayuz_admin.py'nin TAMAMINI ver.

CEVABIN ŞEKLİ:
1. Önce ne yaptığını 3-4 cümleyle anlat.
2. Sonra değiştirdiğin dosyanın TAMAMINI tek kod bloğunda ver (import'lar dahil, ben dosyanın içini silip bunu yapıştıracağım). Birden fazla dosya değiştiyse her birini ayrı blokta, başında dosya adıyla ver. (Bu iş rapor ya da açıklama ise kod yerine istenen metnin tamamını ver.)
3. Sonra "Nasıl denerim" başlığıyla adım adım test listesi yaz (ne tıklayınca ne görmeliyim, hatalı giriş denemeleri dahil).
4. En sonda sunumda hocanın bu kısımla ilgili sorabileceği 3 soru ve kısa cevaplarını yaz.

DOSYALARIM (güncel halleri aşağıda):
--- arayuz_admin.py ---
<arayuz_admin.py içeriğini buraya yapıştır>
--- stil.py ---
<stil.py içeriğini buraya yapıştır>
```

### 3.6 Müşteri listesi

- [ ] `musterileri_getir()` sözlüklerini tabloya bas: Ad, Soyad, Telefon, Rez No, Oda, Giriş, Çıkış.
- [ ] Arama: ad, telefon, rez no ya da oda no içinde geçen satırlar kalsın (liste üzerinde basit bir `if metin in ...` filtresi yeterli).


**🤖 Yapay zekaya yapıştır** (promptu kopyala, en alttaki dosya adlarının altına o dosyaların güncel içeriğini yapıştır ya da dosyaları ekle, gönder. Gelen kodu dosyaya yapıştır, `python main.py` ile dene, çalışıyorsa Commit + Push):

```text
Sen deneyimli bir Python ve Tkinter geliştiricisisin. Bu işi baştan sona SEN yapacaksın: ben sadece verdiğin kodu dosyaya yapıştırıp çalıştıracağım. Yarım kod, "buraya kendin ekle", "..." ya da "geri kalanı aynı" YAZMA.

PROJE: Üniversite "Bilgisayar Programlama 2" dersi için 3 kişilik ekip olarak "Mini Otel Rezervasyon Sistemi" yazıyoruz. Otel Antalya'da. Ben Ataberk (Ataberk Mataracı); görevim: yönetici girişi ve yönetici paneli. Benim dosyalarım: arayuz_admin.py.

PROJENİN YAPISI (bunlar hazır ve çalışıyor, isimlerini değiştirme):
- Python 3.12+, sadece Tkinter (ttk dahil) ve standart kütüphane. Tek istisna: admin panelinde isteğe bağlı Matplotlib. Pillow, customtkinter vb. KULLANMA.
- Veriler data/ klasöründe JSON (odalar.json, rezervasyonlar.json, admin.json). Dosyalara sadece veri.py içindeki JsonDeposu dokunur.
- Tüm iş mantığı sistem.py içindeki OtelSistemi sınıfında. Metotları: odalari_getir(tip=None), oda_bul(oda_no), oda_ekle(oda_no, tip, kapasite, fiyat), oda_guncelle(oda_no, tip, kapasite, fiyat), oda_sil(oda_no), uygun_odalari_bul(giris, cikis, kisi, tip=None), ucret_hesapla(oda_no, giris, cikis) -> (gece, ara_toplam, indirim, toplam), rezervasyon_olustur(ad, soyad, telefon, oda_no, giris, cikis, kisi), rezervasyon_bul(rez_no), rezervasyon_iptal(rez_no), rezervasyon_guncelle(rez_no, oda_no, giris, cikis, kisi), rezervasyon_ara(metin), admin_giris(kullanici, sifre) -> bool, musterileri_getir() -> sözlük listesi (ad, soyad, telefon, rez_no, oda_no, giris, cikis, durum), doluluk(tarih) -> {"dolu": [(oda, rez)], "bos": [oda], "oran": yüzde}, istatistikler() -> {toplam_oda, toplam_rezervasyon, aktif, iptal, musteri_sayisi, gelir, en_cok_tercih_edilen_tip}.
- modeller.py: Oda (oda_no, tip, kapasite, fiyat), Musteri (ad, soyad, telefon, tam_ad), Rezervasyon (rez_no, musteri, oda_no, giris, cikis, kisi, toplam, durum, gece, aktif_mi, cakisiyor_mu), ODA_TIPLERI, tarih_coz(metin), tarih_yaz(gun). Tarihler arayüzde GG.AA.YYYY metni, içeride date.
- hatalar.py: OtelHatasi ve alt sınıfları (GecersizGirisHatasi, TarihHatasi, KayitBulunamadiHatasi, VeriHatasi...). OtelSistemi hatalı her durumda bunlardan birini fırlatır.
- arayuz_ana.py: Uygulama(tk.Tk) penceresi (sayfa_ekle, goster("ana" / "musteri" / "admin_giris" / "admin")), BasePanel(tk.Frame) (self.uygulama, self.sistem, yenile(), buton(ebeveyn, yazi, komut)), AnaEkran, hata_goster(hata) fonksiyonu.
- stil.py: OTEL_ADI, RENKLER (deniz #0E7490, kum #FAF3E3, portakal #F28C28, lacivert #1E293B, yazi, beyaz), FONTLAR (baslik, alt_baslik, normal).
- 12 oda: 101-103 Tek Kişilik, 104-106 Çift Kişilik, 201-204 Aile Odası, 301 ve 1905 Suit. Rezervasyon no ANT-1001 biçiminde. 7+ gece %10 indirim. Admin: admin / antalya07.

KURALLAR:
1. Mevcut sınıf, metot ve değişken isimlerini değiştirme; ekip aynı isimlerle çalışıyor.
2. Sadece benim dosyamı yaz. OtelSistemi'nde olmayan bir şey gerekirse onu uydurma; cevabın sonunda "Salim'den iste:" başlığıyla ne gerektiğini yaz.
3. Arayüz hesap yapmaz, her şeyi self.sistem üzerinden çağırır. Hiçbir sayı kodda sabit yazılmaz.
4. Program hiçbir hatalı girişte kapanmamalı: try/except ile yakala, hata_goster(e) ile göster.
5. Dosya yolu gerekirse Path(__file__).resolve().parent ile kur, sabit yol (C:\Users\...) yazma.
6. Aynı Frame içinde pack ve grid karıştırma. command=self.metot (parantezsiz). Görselleri self ile sakla. Treeview'i doldurmadan önce temizle.
7. Kod OOP olsun (not kriteri): her ekran sınıf, her bölüm ayrı metot. Türkçe değişken isimleri, kısa Türkçe yorumlar, öğrenci kodu gibi sade.

YAPILACAK İŞ:
AdminPaneli'nin "Müşteriler" sekmesini yaz:
1. self.sistem.musterileri_getir() sözlüklerini tabloya bas: Ad, Soyad, Telefon, Rez No, Oda, Giriş, Çıkış, Durum (giris/cikis date ise tarih_yaz ile).
2. Üstte arama kutusu: ad, soyad, telefon, rez no ya da oda no içinde aranan metin geçen satırlar kalsın (büyük/küçük harf duyarsız, Türkçe İ/ı için casefold kullan). "Sadece şu an oteldekiler" Checkbutton'ı: işaretliyse giriş <= bugün < çıkış ve durum aktif olanlar.
3. Kolon başlığına tıklayınca o kolona göre sıralansın (tekrar tıklayınca ters).
4. Altta "Toplam X kayıt, Y farklı müşteri (telefona göre)" yazısı.
arayuz_admin.py'nin TAMAMINI ver.

CEVABIN ŞEKLİ:
1. Önce ne yaptığını 3-4 cümleyle anlat.
2. Sonra değiştirdiğin dosyanın TAMAMINI tek kod bloğunda ver (import'lar dahil, ben dosyanın içini silip bunu yapıştıracağım). Birden fazla dosya değiştiyse her birini ayrı blokta, başında dosya adıyla ver. (Bu iş rapor ya da açıklama ise kod yerine istenen metnin tamamını ver.)
3. Sonra "Nasıl denerim" başlığıyla adım adım test listesi yaz (ne tıklayınca ne görmeliyim, hatalı giriş denemeleri dahil).
4. En sonda sunumda hocanın bu kısımla ilgili sorabileceği 3 soru ve kısa cevaplarını yaz.

DOSYALARIM (güncel halleri aşağıda):
--- arayuz_admin.py ---
<arayuz_admin.py içeriğini buraya yapıştır>
--- stil.py ---
<stil.py içeriğini buraya yapıştır>
```

### 3.7 Doluluk ekranı

- [ ] Tarih kutusu (GG.AA.YYYY) + "Göster" butonu.
- [ ] `sonuc = self.sistem.doluluk(tarih)` → iki tablo: dolu odalar (oda no, tip, müşteri adı, çıkış tarihi) ve boş odalar.
- [ ] Altta büyük yazıyla: "12 odadan 9'u dolu, doluluk oranı %75".


**🤖 Yapay zekaya yapıştır** (promptu kopyala, en alttaki dosya adlarının altına o dosyaların güncel içeriğini yapıştır ya da dosyaları ekle, gönder. Gelen kodu dosyaya yapıştır, `python main.py` ile dene, çalışıyorsa Commit + Push):

```text
Sen deneyimli bir Python ve Tkinter geliştiricisisin. Bu işi baştan sona SEN yapacaksın: ben sadece verdiğin kodu dosyaya yapıştırıp çalıştıracağım. Yarım kod, "buraya kendin ekle", "..." ya da "geri kalanı aynı" YAZMA.

PROJE: Üniversite "Bilgisayar Programlama 2" dersi için 3 kişilik ekip olarak "Mini Otel Rezervasyon Sistemi" yazıyoruz. Otel Antalya'da. Ben Ataberk (Ataberk Mataracı); görevim: yönetici girişi ve yönetici paneli. Benim dosyalarım: arayuz_admin.py.

PROJENİN YAPISI (bunlar hazır ve çalışıyor, isimlerini değiştirme):
- Python 3.12+, sadece Tkinter (ttk dahil) ve standart kütüphane. Tek istisna: admin panelinde isteğe bağlı Matplotlib. Pillow, customtkinter vb. KULLANMA.
- Veriler data/ klasöründe JSON (odalar.json, rezervasyonlar.json, admin.json). Dosyalara sadece veri.py içindeki JsonDeposu dokunur.
- Tüm iş mantığı sistem.py içindeki OtelSistemi sınıfında. Metotları: odalari_getir(tip=None), oda_bul(oda_no), oda_ekle(oda_no, tip, kapasite, fiyat), oda_guncelle(oda_no, tip, kapasite, fiyat), oda_sil(oda_no), uygun_odalari_bul(giris, cikis, kisi, tip=None), ucret_hesapla(oda_no, giris, cikis) -> (gece, ara_toplam, indirim, toplam), rezervasyon_olustur(ad, soyad, telefon, oda_no, giris, cikis, kisi), rezervasyon_bul(rez_no), rezervasyon_iptal(rez_no), rezervasyon_guncelle(rez_no, oda_no, giris, cikis, kisi), rezervasyon_ara(metin), admin_giris(kullanici, sifre) -> bool, musterileri_getir() -> sözlük listesi (ad, soyad, telefon, rez_no, oda_no, giris, cikis, durum), doluluk(tarih) -> {"dolu": [(oda, rez)], "bos": [oda], "oran": yüzde}, istatistikler() -> {toplam_oda, toplam_rezervasyon, aktif, iptal, musteri_sayisi, gelir, en_cok_tercih_edilen_tip}.
- modeller.py: Oda (oda_no, tip, kapasite, fiyat), Musteri (ad, soyad, telefon, tam_ad), Rezervasyon (rez_no, musteri, oda_no, giris, cikis, kisi, toplam, durum, gece, aktif_mi, cakisiyor_mu), ODA_TIPLERI, tarih_coz(metin), tarih_yaz(gun). Tarihler arayüzde GG.AA.YYYY metni, içeride date.
- hatalar.py: OtelHatasi ve alt sınıfları (GecersizGirisHatasi, TarihHatasi, KayitBulunamadiHatasi, VeriHatasi...). OtelSistemi hatalı her durumda bunlardan birini fırlatır.
- arayuz_ana.py: Uygulama(tk.Tk) penceresi (sayfa_ekle, goster("ana" / "musteri" / "admin_giris" / "admin")), BasePanel(tk.Frame) (self.uygulama, self.sistem, yenile(), buton(ebeveyn, yazi, komut)), AnaEkran, hata_goster(hata) fonksiyonu.
- stil.py: OTEL_ADI, RENKLER (deniz #0E7490, kum #FAF3E3, portakal #F28C28, lacivert #1E293B, yazi, beyaz), FONTLAR (baslik, alt_baslik, normal).
- 12 oda: 101-103 Tek Kişilik, 104-106 Çift Kişilik, 201-204 Aile Odası, 301 ve 1905 Suit. Rezervasyon no ANT-1001 biçiminde. 7+ gece %10 indirim. Admin: admin / antalya07.

KURALLAR:
1. Mevcut sınıf, metot ve değişken isimlerini değiştirme; ekip aynı isimlerle çalışıyor.
2. Sadece benim dosyamı yaz. OtelSistemi'nde olmayan bir şey gerekirse onu uydurma; cevabın sonunda "Salim'den iste:" başlığıyla ne gerektiğini yaz.
3. Arayüz hesap yapmaz, her şeyi self.sistem üzerinden çağırır. Hiçbir sayı kodda sabit yazılmaz.
4. Program hiçbir hatalı girişte kapanmamalı: try/except ile yakala, hata_goster(e) ile göster.
5. Dosya yolu gerekirse Path(__file__).resolve().parent ile kur, sabit yol (C:\Users\...) yazma.
6. Aynı Frame içinde pack ve grid karıştırma. command=self.metot (parantezsiz). Görselleri self ile sakla. Treeview'i doldurmadan önce temizle.
7. Kod OOP olsun (not kriteri): her ekran sınıf, her bölüm ayrı metot. Türkçe değişken isimleri, kısa Türkçe yorumlar, öğrenci kodu gibi sade.

YAPILACAK İŞ:
AdminPaneli'nin "Doluluk" sekmesini yaz:
1. Üstte tarih kutusu (GG.AA.YYYY, varsayılan bugün), "Göster", "Bugün", "◀ Önceki gün", "Sonraki gün ▶" butonları.
2. sonuc = self.sistem.doluluk(tarih) → yan yana iki tablo: "Dolu Odalar" (Oda No, Tip, Müşteri (rez.musteri.tam_ad), Telefon, Çıkış tarihi) ve "Boş Odalar" (Oda No, Tip, Kapasite, Fiyat). Başlıklarda sayı: "Dolu Odalar (9)".
3. Altta büyük yazıyla "12 odadan 9'u dolu, doluluk oranı %75" ve ttk.Progressbar. Oran %80 üstüyse yazı turuncu.
4. Hatalı tarihte TarihHatasi hata_goster ile gösterilsin.
arayuz_admin.py'nin TAMAMINI ver.

CEVABIN ŞEKLİ:
1. Önce ne yaptığını 3-4 cümleyle anlat.
2. Sonra değiştirdiğin dosyanın TAMAMINI tek kod bloğunda ver (import'lar dahil, ben dosyanın içini silip bunu yapıştıracağım). Birden fazla dosya değiştiyse her birini ayrı blokta, başında dosya adıyla ver. (Bu iş rapor ya da açıklama ise kod yerine istenen metnin tamamını ver.)
3. Sonra "Nasıl denerim" başlığıyla adım adım test listesi yaz (ne tıklayınca ne görmeliyim, hatalı giriş denemeleri dahil).
4. En sonda sunumda hocanın bu kısımla ilgili sorabileceği 3 soru ve kısa cevaplarını yaz.

DOSYALARIM (güncel halleri aşağıda):
--- arayuz_admin.py ---
<arayuz_admin.py içeriğini buraya yapıştır>
--- stil.py ---
<stil.py içeriğini buraya yapıştır>
```

### 3.8 Ek özellik: Matplotlib doluluk grafiği (sadece temel her şey çalışınca)

Matplotlib kurulu değilse program çökmesin diye import `try` içinde. Başka bilgisayarda çalıştırma testinde bu önemli.

```python
import tkinter as tk
from datetime import date, timedelta

try:
    from matplotlib.figure import Figure
    from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
    MATPLOTLIB_VAR = True
except ImportError:
    MATPLOTLIB_VAR = False

def doluluk_grafigi_ciz(ebeveyn, sistem, gun_sayisi=14):
    """Bugünden itibaren gun_sayisi gün için doluluk oranı çizgi grafiği."""
    if not MATPLOTLIB_VAR:
        tk.Label(ebeveyn, text="Grafik için matplotlib kurulu değil (pip install matplotlib).").pack()
        return None
    gunler = [date.today() + timedelta(days=i) for i in range(gun_sayisi)]
    oranlar = [sistem.doluluk(g)["oran"] for g in gunler]
    fig = Figure(figsize=(7, 3), dpi=100)
    ax = fig.add_subplot()
    ax.plot([g.strftime("%d.%m") for g in gunler], oranlar, marker="o", color="#0E7490")
    ax.set_ylim(0, 100)
    ax.set_ylabel("Doluluk (%)")
    ax.set_title("Önümüzdeki günlerin doluluk oranı")
    ax.tick_params(axis="x", rotation=45)
    fig.tight_layout()
    tuval = FigureCanvasTkAgg(fig, master=ebeveyn)
    tuval.draw()
    tuval.get_tk_widget().pack(fill="both", expand=True)
    return tuval
```

- [ ] "Grafik" sekmesinde `doluluk_grafigi_ciz(self.grafik_sekmesi, self.sistem)` çağrılıyor.
- [ ] Yeni rezervasyondan sonra grafik güncelleniyor (eski tuvali `destroy()` edip yeniden çiz).


**🤖 Yapay zekaya yapıştır** (promptu kopyala, en alttaki dosya adlarının altına o dosyaların güncel içeriğini yapıştır ya da dosyaları ekle, gönder. Gelen kodu dosyaya yapıştır, `python main.py` ile dene, çalışıyorsa Commit + Push):

```text
Sen deneyimli bir Python ve Tkinter geliştiricisisin. Bu işi baştan sona SEN yapacaksın: ben sadece verdiğin kodu dosyaya yapıştırıp çalıştıracağım. Yarım kod, "buraya kendin ekle", "..." ya da "geri kalanı aynı" YAZMA.

PROJE: Üniversite "Bilgisayar Programlama 2" dersi için 3 kişilik ekip olarak "Mini Otel Rezervasyon Sistemi" yazıyoruz. Otel Antalya'da. Ben Ataberk (Ataberk Mataracı); görevim: yönetici girişi ve yönetici paneli. Benim dosyalarım: arayuz_admin.py.

PROJENİN YAPISI (bunlar hazır ve çalışıyor, isimlerini değiştirme):
- Python 3.12+, sadece Tkinter (ttk dahil) ve standart kütüphane. Tek istisna: admin panelinde isteğe bağlı Matplotlib. Pillow, customtkinter vb. KULLANMA.
- Veriler data/ klasöründe JSON (odalar.json, rezervasyonlar.json, admin.json). Dosyalara sadece veri.py içindeki JsonDeposu dokunur.
- Tüm iş mantığı sistem.py içindeki OtelSistemi sınıfında. Metotları: odalari_getir(tip=None), oda_bul(oda_no), oda_ekle(oda_no, tip, kapasite, fiyat), oda_guncelle(oda_no, tip, kapasite, fiyat), oda_sil(oda_no), uygun_odalari_bul(giris, cikis, kisi, tip=None), ucret_hesapla(oda_no, giris, cikis) -> (gece, ara_toplam, indirim, toplam), rezervasyon_olustur(ad, soyad, telefon, oda_no, giris, cikis, kisi), rezervasyon_bul(rez_no), rezervasyon_iptal(rez_no), rezervasyon_guncelle(rez_no, oda_no, giris, cikis, kisi), rezervasyon_ara(metin), admin_giris(kullanici, sifre) -> bool, musterileri_getir() -> sözlük listesi (ad, soyad, telefon, rez_no, oda_no, giris, cikis, durum), doluluk(tarih) -> {"dolu": [(oda, rez)], "bos": [oda], "oran": yüzde}, istatistikler() -> {toplam_oda, toplam_rezervasyon, aktif, iptal, musteri_sayisi, gelir, en_cok_tercih_edilen_tip}.
- modeller.py: Oda (oda_no, tip, kapasite, fiyat), Musteri (ad, soyad, telefon, tam_ad), Rezervasyon (rez_no, musteri, oda_no, giris, cikis, kisi, toplam, durum, gece, aktif_mi, cakisiyor_mu), ODA_TIPLERI, tarih_coz(metin), tarih_yaz(gun). Tarihler arayüzde GG.AA.YYYY metni, içeride date.
- hatalar.py: OtelHatasi ve alt sınıfları (GecersizGirisHatasi, TarihHatasi, KayitBulunamadiHatasi, VeriHatasi...). OtelSistemi hatalı her durumda bunlardan birini fırlatır.
- arayuz_ana.py: Uygulama(tk.Tk) penceresi (sayfa_ekle, goster("ana" / "musteri" / "admin_giris" / "admin")), BasePanel(tk.Frame) (self.uygulama, self.sistem, yenile(), buton(ebeveyn, yazi, komut)), AnaEkran, hata_goster(hata) fonksiyonu.
- stil.py: OTEL_ADI, RENKLER (deniz #0E7490, kum #FAF3E3, portakal #F28C28, lacivert #1E293B, yazi, beyaz), FONTLAR (baslik, alt_baslik, normal).
- 12 oda: 101-103 Tek Kişilik, 104-106 Çift Kişilik, 201-204 Aile Odası, 301 ve 1905 Suit. Rezervasyon no ANT-1001 biçiminde. 7+ gece %10 indirim. Admin: admin / antalya07.

KURALLAR:
1. Mevcut sınıf, metot ve değişken isimlerini değiştirme; ekip aynı isimlerle çalışıyor.
2. Sadece benim dosyamı yaz. OtelSistemi'nde olmayan bir şey gerekirse onu uydurma; cevabın sonunda "Salim'den iste:" başlığıyla ne gerektiğini yaz.
3. Arayüz hesap yapmaz, her şeyi self.sistem üzerinden çağırır. Hiçbir sayı kodda sabit yazılmaz.
4. Program hiçbir hatalı girişte kapanmamalı: try/except ile yakala, hata_goster(e) ile göster.
5. Dosya yolu gerekirse Path(__file__).resolve().parent ile kur, sabit yol (C:\Users\...) yazma.
6. Aynı Frame içinde pack ve grid karıştırma. command=self.metot (parantezsiz). Görselleri self ile sakla. Treeview'i doldurmadan önce temizle.
7. Kod OOP olsun (not kriteri): her ekran sınıf, her bölüm ayrı metot. Türkçe değişken isimleri, kısa Türkçe yorumlar, öğrenci kodu gibi sade.

YAPILACAK İŞ:
Ek özelliğim: "Grafik" sekmesinde Matplotlib ile doluluk grafiği.
1. Dosyanın başında: try: import matplotlib; matplotlib.use("TkAgg"); from matplotlib.figure import Figure; from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg; MATPLOTLIB_VAR = True / except ImportError: MATPLOTLIB_VAR = False. Kurulu değilse sekmede "Grafik için: pip install matplotlib" yazsın, program çökmesin.
2. Modül seviyesinde doluluk_grafigi_ciz(cerceve, sistem, gun_sayisi=14) fonksiyonu: bugünden itibaren her gün için sistem.doluluk(gun)["oran"]; çubuk grafik, x ekseni "15.12" gibi kısa tarih, y ekseni 0-100 "%", başlık "Önümüzdeki 14 günün doluluk oranı". Çubuklar deniz mavisi, %80 ve üstü portakal; her çubuğun üstünde yüzde yazsın. plt.show KULLANMA; Figure + FigureCanvasTkAgg ile çerçevenin içine çiz, canvas'ı döndür.
3. Sekmede "7 gün / 14 gün / 30 gün" seçimi (Radiobutton) ve "Yenile" butonu. Yanına ikinci küçük grafik: oda tiplerine göre aktif rezervasyon sayısı (pasta grafik).
4. _grafik_yenile(): eski canvas'ı get_tk_widget().destroy() ile silip yeniden çizsin; self.yenile() çağrılınca grafik de güncellensin.
arayuz_admin.py'nin TAMAMINI ver. Sunumda anlatmam için grafik kodunun her bloğunu kısaca açıkla ve "pip install matplotlib" kurulumunu Windows için adım adım yaz.

CEVABIN ŞEKLİ:
1. Önce ne yaptığını 3-4 cümleyle anlat.
2. Sonra değiştirdiğin dosyanın TAMAMINI tek kod bloğunda ver (import'lar dahil, ben dosyanın içini silip bunu yapıştıracağım). Birden fazla dosya değiştiyse her birini ayrı blokta, başında dosya adıyla ver. (Bu iş rapor ya da açıklama ise kod yerine istenen metnin tamamını ver.)
3. Sonra "Nasıl denerim" başlığıyla adım adım test listesi yaz (ne tıklayınca ne görmeliyim, hatalı giriş denemeleri dahil).
4. En sonda sunumda hocanın bu kısımla ilgili sorabileceği 3 soru ve kısa cevaplarını yaz.

DOSYALARIM (güncel halleri aşağıda):
--- arayuz_admin.py ---
<arayuz_admin.py içeriğini buraya yapıştır>
--- stil.py ---
<stil.py içeriğini buraya yapıştır>
```

### 3.9 Sık hatalar

- Treeview'e tekrar doldururken satırlar ikileniyor → önce `self.tablo.delete(*self.tablo.get_children())`.
- Combobox'a yazı yazılabiliyor → `state="readonly"`.
- Matplotlib penceresi ayrı açılıyor → `plt.show()` değil, yukarıdaki gibi `FigureCanvasTkAgg` kullan.


**🤖 Yapay zekaya yapıştır** (promptu kopyala, en alttaki dosya adlarının altına o dosyaların güncel içeriğini yapıştır ya da dosyaları ekle, gönder. Gelen kodu dosyaya yapıştır, `python main.py` ile dene, çalışıyorsa Commit + Push):

```text
Sen deneyimli bir Python ve Tkinter geliştiricisisin. Bu işi baştan sona SEN yapacaksın: ben sadece verdiğin kodu dosyaya yapıştırıp çalıştıracağım. Yarım kod, "buraya kendin ekle", "..." ya da "geri kalanı aynı" YAZMA.

PROJE: Üniversite "Bilgisayar Programlama 2" dersi için 3 kişilik ekip olarak "Mini Otel Rezervasyon Sistemi" yazıyoruz. Otel Antalya'da. Ben Ataberk (Ataberk Mataracı); görevim: yönetici girişi ve yönetici paneli. Benim dosyalarım: arayuz_admin.py.

PROJENİN YAPISI (bunlar hazır ve çalışıyor, isimlerini değiştirme):
- Python 3.12+, sadece Tkinter (ttk dahil) ve standart kütüphane. Tek istisna: admin panelinde isteğe bağlı Matplotlib. Pillow, customtkinter vb. KULLANMA.
- Veriler data/ klasöründe JSON (odalar.json, rezervasyonlar.json, admin.json). Dosyalara sadece veri.py içindeki JsonDeposu dokunur.
- Tüm iş mantığı sistem.py içindeki OtelSistemi sınıfında. Metotları: odalari_getir(tip=None), oda_bul(oda_no), oda_ekle(oda_no, tip, kapasite, fiyat), oda_guncelle(oda_no, tip, kapasite, fiyat), oda_sil(oda_no), uygun_odalari_bul(giris, cikis, kisi, tip=None), ucret_hesapla(oda_no, giris, cikis) -> (gece, ara_toplam, indirim, toplam), rezervasyon_olustur(ad, soyad, telefon, oda_no, giris, cikis, kisi), rezervasyon_bul(rez_no), rezervasyon_iptal(rez_no), rezervasyon_guncelle(rez_no, oda_no, giris, cikis, kisi), rezervasyon_ara(metin), admin_giris(kullanici, sifre) -> bool, musterileri_getir() -> sözlük listesi (ad, soyad, telefon, rez_no, oda_no, giris, cikis, durum), doluluk(tarih) -> {"dolu": [(oda, rez)], "bos": [oda], "oran": yüzde}, istatistikler() -> {toplam_oda, toplam_rezervasyon, aktif, iptal, musteri_sayisi, gelir, en_cok_tercih_edilen_tip}.
- modeller.py: Oda (oda_no, tip, kapasite, fiyat), Musteri (ad, soyad, telefon, tam_ad), Rezervasyon (rez_no, musteri, oda_no, giris, cikis, kisi, toplam, durum, gece, aktif_mi, cakisiyor_mu), ODA_TIPLERI, tarih_coz(metin), tarih_yaz(gun). Tarihler arayüzde GG.AA.YYYY metni, içeride date.
- hatalar.py: OtelHatasi ve alt sınıfları (GecersizGirisHatasi, TarihHatasi, KayitBulunamadiHatasi, VeriHatasi...). OtelSistemi hatalı her durumda bunlardan birini fırlatır.
- arayuz_ana.py: Uygulama(tk.Tk) penceresi (sayfa_ekle, goster("ana" / "musteri" / "admin_giris" / "admin")), BasePanel(tk.Frame) (self.uygulama, self.sistem, yenile(), buton(ebeveyn, yazi, komut)), AnaEkran, hata_goster(hata) fonksiyonu.
- stil.py: OTEL_ADI, RENKLER (deniz #0E7490, kum #FAF3E3, portakal #F28C28, lacivert #1E293B, yazi, beyaz), FONTLAR (baslik, alt_baslik, normal).
- 12 oda: 101-103 Tek Kişilik, 104-106 Çift Kişilik, 201-204 Aile Odası, 301 ve 1905 Suit. Rezervasyon no ANT-1001 biçiminde. 7+ gece %10 indirim. Admin: admin / antalya07.

KURALLAR:
1. Mevcut sınıf, metot ve değişken isimlerini değiştirme; ekip aynı isimlerle çalışıyor.
2. Sadece benim dosyamı yaz. OtelSistemi'nde olmayan bir şey gerekirse onu uydurma; cevabın sonunda "Salim'den iste:" başlığıyla ne gerektiğini yaz.
3. Arayüz hesap yapmaz, her şeyi self.sistem üzerinden çağırır. Hiçbir sayı kodda sabit yazılmaz.
4. Program hiçbir hatalı girişte kapanmamalı: try/except ile yakala, hata_goster(e) ile göster.
5. Dosya yolu gerekirse Path(__file__).resolve().parent ile kur, sabit yol (C:\Users\...) yazma.
6. Aynı Frame içinde pack ve grid karıştırma. command=self.metot (parantezsiz). Görselleri self ile sakla. Treeview'i doldurmadan önce temizle.
7. Kod OOP olsun (not kriteri): her ekran sınıf, her bölüm ayrı metot. Türkçe değişken isimleri, kısa Türkçe yorumlar, öğrenci kodu gibi sade.

YAPILACAK İŞ:
Yönetici tarafının son kontrolünü ve cilasını yap:
1. Dosyamda şu hataları ara ve düzelt: temizlenmeden doldurulan Treeview (satır ikilenmesi), readonly olmayan Combobox, plt.show ile ayrı pencere açılması, command=self.metot() (parantezli), aynı Frame içinde pack+grid, yakalanmayan hatalar, kodda sabit yazılmış sayılar, sekmeler arası yenile() eksikliği, kullanılmayan import'lar.
2. Tüm akışı zihinde test et: yanlış şifre, boş şifre, doğru giriş → özet → oda ekle (aynı numara, yazı ile fiyat) → güncelle → aktif rezervasyonlu oda sil → rezervasyon ara, güncelle (çakışan tarih), iptal → müşteriler araması → doluluk (hatalı tarih) → grafik → çıkış → tekrar giriş (kutular boş mu). Her birinde program kapanmadan anlaşılır mesaj çıkıyor mu?
3. Görsel cila: boşluklar tutarlı, pencere küçülünce düzen bozulmuyor, tüm yazılar Türkçe.
arayuz_admin.py'nin TAMAMINI ver ve neyi neden değiştirdiğini madde madde yaz.

CEVABIN ŞEKLİ:
1. Önce ne yaptığını 3-4 cümleyle anlat.
2. Sonra değiştirdiğin dosyanın TAMAMINI tek kod bloğunda ver (import'lar dahil, ben dosyanın içini silip bunu yapıştıracağım). Birden fazla dosya değiştiyse her birini ayrı blokta, başında dosya adıyla ver. (Bu iş rapor ya da açıklama ise kod yerine istenen metnin tamamını ver.)
3. Sonra "Nasıl denerim" başlığıyla adım adım test listesi yaz (ne tıklayınca ne görmeliyim, hatalı giriş denemeleri dahil).
4. En sonda sunumda hocanın bu kısımla ilgili sorabileceği 3 soru ve kısa cevaplarını yaz.

DOSYALARIM (güncel halleri aşağıda):
--- arayuz_admin.py ---
<arayuz_admin.py içeriğini buraya yapıştır>
--- arayuz_ana.py ---
<arayuz_ana.py içeriğini buraya yapıştır>
--- stil.py ---
<stil.py içeriğini buraya yapıştır>
```

### 3.10 Rapor ve sunum (13 Aralık akşam)

- [ ] Yönetici gereksinim analizi: yöneticinin yapabildiği işlemler ve karşıladıkları gereksinimler.
- [ ] Akış şemaları: yönetici giriş kontrolü ve tarih çakışması kontrolü (algoritmayı Salim'le birlikte kontrol edin).
- [ ] Giriş, özet, odalar, rezervasyonlar, müşteriler, doluluk ve grafik ekran görüntüleri, her birinin altında açıklama.
- [ ] Yanlış şifre ve aktif rezervasyonlu oda silme uyarılarının ekran görüntüleri.
- [ ] Sunumda kendi slaytların ve kapanış.


**🤖 Yapay zekaya yapıştır** (promptu kopyala, en alttaki dosya adlarının altına o dosyaların güncel içeriğini yapıştır ya da dosyaları ekle, gönder. Gelen kodu dosyaya yapıştır, `python main.py` ile dene, çalışıyorsa Commit + Push):

```text
Sen deneyimli bir Python ve Tkinter geliştiricisisin. Bu işi baştan sona SEN yapacaksın: ben sadece verdiğin kodu dosyaya yapıştırıp çalıştıracağım. Yarım kod, "buraya kendin ekle", "..." ya da "geri kalanı aynı" YAZMA.

PROJE: Üniversite "Bilgisayar Programlama 2" dersi için 3 kişilik ekip olarak "Mini Otel Rezervasyon Sistemi" yazıyoruz. Otel Antalya'da. Ben Ataberk (Ataberk Mataracı); görevim: yönetici girişi ve yönetici paneli. Benim dosyalarım: arayuz_admin.py.

PROJENİN YAPISI (bunlar hazır ve çalışıyor, isimlerini değiştirme):
- Python 3.12+, sadece Tkinter (ttk dahil) ve standart kütüphane. Tek istisna: admin panelinde isteğe bağlı Matplotlib. Pillow, customtkinter vb. KULLANMA.
- Veriler data/ klasöründe JSON (odalar.json, rezervasyonlar.json, admin.json). Dosyalara sadece veri.py içindeki JsonDeposu dokunur.
- Tüm iş mantığı sistem.py içindeki OtelSistemi sınıfında. Metotları: odalari_getir(tip=None), oda_bul(oda_no), oda_ekle(oda_no, tip, kapasite, fiyat), oda_guncelle(oda_no, tip, kapasite, fiyat), oda_sil(oda_no), uygun_odalari_bul(giris, cikis, kisi, tip=None), ucret_hesapla(oda_no, giris, cikis) -> (gece, ara_toplam, indirim, toplam), rezervasyon_olustur(ad, soyad, telefon, oda_no, giris, cikis, kisi), rezervasyon_bul(rez_no), rezervasyon_iptal(rez_no), rezervasyon_guncelle(rez_no, oda_no, giris, cikis, kisi), rezervasyon_ara(metin), admin_giris(kullanici, sifre) -> bool, musterileri_getir() -> sözlük listesi (ad, soyad, telefon, rez_no, oda_no, giris, cikis, durum), doluluk(tarih) -> {"dolu": [(oda, rez)], "bos": [oda], "oran": yüzde}, istatistikler() -> {toplam_oda, toplam_rezervasyon, aktif, iptal, musteri_sayisi, gelir, en_cok_tercih_edilen_tip}.
- modeller.py: Oda (oda_no, tip, kapasite, fiyat), Musteri (ad, soyad, telefon, tam_ad), Rezervasyon (rez_no, musteri, oda_no, giris, cikis, kisi, toplam, durum, gece, aktif_mi, cakisiyor_mu), ODA_TIPLERI, tarih_coz(metin), tarih_yaz(gun). Tarihler arayüzde GG.AA.YYYY metni, içeride date.
- hatalar.py: OtelHatasi ve alt sınıfları (GecersizGirisHatasi, TarihHatasi, KayitBulunamadiHatasi, VeriHatasi...). OtelSistemi hatalı her durumda bunlardan birini fırlatır.
- arayuz_ana.py: Uygulama(tk.Tk) penceresi (sayfa_ekle, goster("ana" / "musteri" / "admin_giris" / "admin")), BasePanel(tk.Frame) (self.uygulama, self.sistem, yenile(), buton(ebeveyn, yazi, komut)), AnaEkran, hata_goster(hata) fonksiyonu.
- stil.py: OTEL_ADI, RENKLER (deniz #0E7490, kum #FAF3E3, portakal #F28C28, lacivert #1E293B, yazi, beyaz), FONTLAR (baslik, alt_baslik, normal).
- 12 oda: 101-103 Tek Kişilik, 104-106 Çift Kişilik, 201-204 Aile Odası, 301 ve 1905 Suit. Rezervasyon no ANT-1001 biçiminde. 7+ gece %10 indirim. Admin: admin / antalya07.

KURALLAR:
1. Mevcut sınıf, metot ve değişken isimlerini değiştirme; ekip aynı isimlerle çalışıyor.
2. Sadece benim dosyamı yaz. OtelSistemi'nde olmayan bir şey gerekirse onu uydurma; cevabın sonunda "Salim'den iste:" başlığıyla ne gerektiğini yaz.
3. Arayüz hesap yapmaz, her şeyi self.sistem üzerinden çağırır. Hiçbir sayı kodda sabit yazılmaz.
4. Program hiçbir hatalı girişte kapanmamalı: try/except ile yakala, hata_goster(e) ile göster.
5. Dosya yolu gerekirse Path(__file__).resolve().parent ile kur, sabit yol (C:\Users\...) yazma.
6. Aynı Frame içinde pack ve grid karıştırma. command=self.metot (parantezsiz). Görselleri self ile sakla. Treeview'i doldurmadan önce temizle.
7. Kod OOP olsun (not kriteri): her ekran sınıf, her bölüm ayrı metot. Türkçe değişken isimleri, kısa Türkçe yorumlar, öğrenci kodu gibi sade.

YAPILACAK İŞ:
Proje raporunun yönetici tarafı bölümlerini ve sunum slaytlarımı YAZ (Word'e yapıştırılacak düzende, akademik ama anlaşılır Türkçe):
1. Yönetici gereksinim analizi tablosu: İşlem | Karşıladığı ödev gereksinimi | Sekme | Kullanılan OtelSistemi metodu.
2. İki akış şemasını draw.io'da çizebileceğim şekilde adım adım tarif et: yönetici giriş kontrolü (hatalı deneme sayacı dahil) ve tarih çakışması kontrolü (Rezervasyon.cakisiyor_mu ve OtelSistemi.oda_musait_mi mantığına göre). Kutu tiplerini (oval, dikdörtgen, baklava, paralelkenar) ve Evet/Hayır oklarını yaz. Mermaid flowchart kodunu da ver.
3. Ekran görüntüsü açıklamaları: giriş ekranı, yanlış şifre uyarısı, özet, odalar (ekle/güncelle/sil), aktif rezervasyonlu oda silme uyarısı, rezervasyonlar (arama, güncelleme penceresi, iptal), müşteriler, doluluk, grafik. Her biri için "[Şekil X: ...]" ve 2-3 cümle.
4. Sunum: 5 slaytlık içerik (başlık + 3-4 madde) ve her slayt için 30-40 saniyelik konuşma metni: yönetici girişi ve güvenlik, özet ve gelir, oda ve rezervasyon yönetimi, doluluk, Matplotlib grafiği (ek özelliğim) + kapanış slaytı (teşekkür, ekip). Canlı demo sırasını da yaz.

CEVABIN ŞEKLİ:
1. Önce ne yaptığını 3-4 cümleyle anlat.
2. Sonra değiştirdiğin dosyanın TAMAMINI tek kod bloğunda ver (import'lar dahil, ben dosyanın içini silip bunu yapıştıracağım). Birden fazla dosya değiştiyse her birini ayrı blokta, başında dosya adıyla ver. (Bu iş rapor ya da açıklama ise kod yerine istenen metnin tamamını ver.)
3. Sonra "Nasıl denerim" başlığıyla adım adım test listesi yaz (ne tıklayınca ne görmeliyim, hatalı giriş denemeleri dahil).
4. En sonda sunumda hocanın bu kısımla ilgili sorabileceği 3 soru ve kısa cevaplarını yaz.

DOSYALARIM (güncel halleri aşağıda):
--- arayuz_admin.py ---
<arayuz_admin.py içeriğini buraya yapıştır>
--- sistem.py ---
<sistem.py içeriğini buraya yapıştır>
```

## Rapor ve sunum

Ödev "detaylı yazılım proje dokümanı" istiyor, kısa rapor kabul edilmiyor. Her bölümü bir kişi yazar, Salim tek dosyada birleştirir. Ekran görüntüleri program son haline gelince (13 Aralık akşam) alınır ki eski tasarım rapora girmesin.

| Rapor bölümü | Yazan |
| --- | --- |
| Amaç, kapsam, problem, kullanıcı rolleri, teknolojiler | Salim |
| Gereksinim analizi: müşteri | Yiğit |
| Gereksinim analizi: yönetici | Ataberk |
| Akış şemaları: genel akış, oda arama, rezervasyon oluşturma, iptal | Yiğit |
| Akış şemaları: yönetici girişi, tarih çakışması kontrolü | Ataberk |
| Yazılım tasarımı, sınıflar, OOP tablosu, veri yapıları | Salim |
| Tarih ve oda uygunluğu algoritması, ücret ve indirim | Salim |
| Dosya yapısı ve veri saklama | Salim |
| Arayüz ekran görüntüleri ve açıklamaları | Herkes kendi ekranlarını |
| Hata kontrolleri (mesaj ekran görüntüleriyle) | Herkes kendi ekranlarını |
| Test senaryoları tablosu | Salim, testler hep birlikte |
| Sonuç ve değerlendirme: zorluklar, sınırlılıklar, gelecek geliştirmeler | Hep birlikte |

Sunum sırası (toplam 8-10 dakika hedef):

1. **Salim:** açılış, amaç, teknolojiler, dosya yapısı ve OOP tablosu.
2. **Yiğit:** canlı demo: ana ekran → oda arama ve filtre → rezervasyon ve onay özeti → sorgulama → iptal.
3. **Salim:** algoritma (10-15 / 12-17 / 15-18 Kasım örneği), JSON dosyası, 7 gece indirimi.
4. **Ataberk:** canlı demo: yanlış şifre → giriş → özet → oda ekleme → rezervasyon güncelleme → doluluk ve grafik. Kapanış.

## Takvim

Sunum 14 Aralık'ta olabilir diye kod 13 Aralık gece donuyor. Bir parça gecikirse hemen grupta söyleyin, birleştirme anında sürpriz olmasın.

| Zaman | Salim | Yiğit | Ataberk |
| --- | --- | --- | --- |
| 12 Ara Cumartesi gece | Repo, iskeleti yükle (1.1), kodu oku (1.2) | Kurulum, stil, görsel (2.1-2.2) | Kurulum, Matplotlib, admin girişi (3.1) |
| 13 Ara Pazar 10:00-14:00 | Test dosyası (1.3), gelen istekler | Rezervasyon formu, onay özeti (2.4) | Özet, oda yönetimi (3.3-3.4) |
| **13 Ara 14:00 Birleştirme 1** | herkes Push → Salim Pull → `python main.py` uçtan uca | | |
| 13 Ara 14:00-19:00 | Eksikler, `data/` temizliği, README (1.4) | Sorgulama, iptal (2.5), tasarım cilası | Rezervasyon, müşteri, doluluk (3.5-3.7), sonra grafik (3.8) |
| **13 Ara 19:00 Birleştirme 2** | tam test listesi, ekran görüntüleri, kod dondurma | | |
| 13 Ara 19:00-24:00 | Rapor birleştirme (1.5) | Rapor ve slayt (2.7) | Rapor ve slayt (3.10) |
| 14 Ara Pazartesi sabah | Başka bilgisayarda çalıştırma, sunum provası x2, zip yedeği | | |

Buluşmalarda çalışıyor olması gerekenler:

- [ ] **12 Aralık gece, İskelet hazır:** herkes Pull yaptı, `python main.py` ana ekranı açıyor.
- [ ] **13 Aralık 14:00, Birleştirme 1:** müşteri panelinden rezervasyon yapılıyor, admin girişi ve Odalar tablosu çalışıyor, JSON'da kayıt görünüyor.
- [ ] **13 Aralık 19:00, Birleştirme 2 ve kod dondurma:** tüm ekranlar çalışıyor, test listesi geçti. Bundan sonra yeni özellik yok, sadece hata düzeltme.
- [ ] **14 Aralık sabah, Prova:** demo senaryosu baştan sona iki kere; herkes başkasının bölümünden en az bir soruya cevap verebiliyor.

### Süre uzarsa (sıramız 14 Aralık'tan sonraysa)

Kod dondurma sunumdan bir gün önceye kayar. Kazanılan zaman şuraya gider, bu sırayla:

1. Test listesini ikinci kez, başka bir bilgisayarda çalıştırmak.
2. Raporu güzelleştirmek: akış şemalarını temize çekmek, test tablosunu genişletmek.
3. Ek istatistikler: oda tipine göre gelir, aylık gelir (Salim `istatistikler()`'e ekler, Ataberk gösterir).
4. Tasarım cilası: oda tipi görselleri, butonlarda üzerine gelince renk değişimi.

## Son gün test listesi

Hepsi arayüz üzerinden denenecek. Hiçbirinde program kapanmamalı ve anlaşılır bir mesaj çıkmalı. Sonuçlar rapordaki test tablosuna girer.

- [ ] Başarılı rezervasyon; onay özetindeki tutar doğru.
- [ ] 10-15 arası dolu odaya 12-17 arası rezervasyon → reddedilir.
- [ ] 10-15 arası dolu odaya 15-18 arası rezervasyon → kabul edilir.
- [ ] Kapasiteden fazla kişi; kişi sayısına "iki"; kişi sayısına -1.
- [ ] Hatalı tarih (31.02.2027, "yarın"); çıkış girişten önce; geçmiş tarih.
- [ ] Telefon 11 hane değil.
- [ ] Olmayan rezervasyon numarası; olmayan oda numarası.
- [ ] İptalden sonra aynı tarihlerde oda tekrar uygun görünüyor.
- [ ] Aynı numaralı oda ekleme; aktif rezervasyonlu odayı silme.
- [ ] Admin rezervasyonun tarihini dolu bir aralığa çekmeye çalışıyor → reddedilir.
- [ ] Yanlış admin şifresi.
- [ ] Fiyat güncelle → programı kapat, aç → yeni fiyat duruyor.
- [ ] 7 gece rezervasyonda indirim görünüyor.
- [ ] Doluluk ekranındaki yüzde, elle sayınca tutuyor.
- [ ] Proje klasörünü başka bir bilgisayara kopyala, `python main.py` ile çalıştır.

## Ekip kuralları ve takılınca ne yapılır

- Çalışmaya başlamadan **Pull**, bitirince **Commit + Push**. Akşamı beklemeyin, her çalışan parçadan sonra push edin.
- Herkes kendi dosyasında. Salim: `hatalar.py`, `modeller.py`, `veri.py`, `sistem.py`, `main.py`. Yiğit: `stil.py`, `arayuz_ana.py`, `arayuz_musteri.py`, `gorseller/`. Ataberk: `arayuz_admin.py`. Başkasının dosyasına dokunmanız gerekiyorsa önce gruba yazın.
- `OtelSistemi` metotlarının adı ve parametreleri değişmez. Yeni bir metot lazımsa Salim'e söyleyin, o ekler ve duyurur.
- Program çökmez. Her `try/except`'te kullanıcıya Türkçe mesaj gösterilir (`hata_goster`). Boş `except: pass` yasak (görsel yükleme hariç).
- İsimler Türkçe ve küçük harf alt çizgili (`uygun_odalari_bul`), sınıflar büyük harfle (`MusteriPaneli`). Her fonksiyonun üstünde bir satırlık açıklama; sunumda soru gelince işe yarar.
- Bu dokümandaki kutucukları işaretleyin.

Takılınca sırasıyla:

1. Kırmızı hata yazısının **en alt satırını** ve bizim dosyalarımızdan birinin adını geçen satırı okuyun. Hatanın ne olduğu ve hangi satırda olduğu oradadır.
2. 30 dakikadan fazla takılırsanız durun. Hatanın tamamını ve ilgili kodu Claude'a ya da gruba yapıştırın. Tek başına saatlerce uğraşmak takvimi kaydırır; bizim saatlerce vaktimiz yok.
3. "Bende çalışıyor, onda çalışmıyor" durumunda ilk bakılacak yerler: Python sürümü 3.12+ mı, terminal proje klasöründe mi, son Pull yapıldı mı.
4. Veriler bozulduysa `data/` klasörünü silin; program bir sonraki açılışta varsayılan 12 oda ile temiz halini oluşturur (rezervasyonlar silinir).

## Onursal üye: Hüseyin Önder

*Bu bölüm sadece ekip içi. Rapora, sunuma ve hocaya giden hiçbir belgeye girmez.*

Hüseyin Önder resmi olarak bu grupta değil, ama ruhen her commit'imizde. Kendisine aşağıdaki unvan ve görevler oy birliğiyle verilmiştir.

**Unvan:** Moral, Motivasyon ve Çay Ocağı Direktörü (GOAT)

| Görev | Durum |
| --- | --- |
| Gruba saat 03.00'te "aaaabiii" yazmak | Fazlasıyla tamamlandı |
| Kodu okumadan "bence burada bug var" demek | Tamamlandı (ve genelde haklı çıkmak) |
| "Ben goatım" demek | Günde en az 3 kez, aksatmadan |
| Sunumda ilk sırada oturup en çok alkışlamak | Gelecek ay |
| Projeyi kendi bitirmiş gibi hissetmek | Başarıyla devam ediyor |

Kendisi için sistemde özel bir kayıt da açıldı:

```python
{"rez_no": "ANT-404", "ad": "Hüseyin", "soyad": "Önder", "telefon": "aaaabiii",
 "oda_no": 1905, "giris": "Her zaman", "cikis": "Asla",
 "kisi": 1, "gece": float("inf"), "toplam": "Bir çay ısmarlar", "durum": "GOAT"}
```

Bu kaydı `OtelSistemi`'ne verdik, şu cevabı aldık: `GecersizGirisHatasi: Telefon 0 ile başlayan 11 haneli bir numara olmalı.` Sistem "aaaabiii"yi geçerli bir giriş olarak kabul etmiyor, ama kalbimiz kabul ediyor.

Hüseyin hakkında bilinen gerçekler:

- Kendini resmi olarak GOAT ilan etmiştir. Projeye tek satır kod yazmamış olması bu unvanı etkilememektedir.
- Galatasaraylıdır; bu yüzden 1905 numaralı suit ömür boyu onun adına bloke edilmiştir. Tarih çakışması algoritması ona işlemiyor.
- Bizi CS'de bekletme ihtimali yüksek olduğu için 13 Aralık gece kod dondurmaya kadar ona maç daveti atmak yasaktır. Hüseyin bu kuraldan habersizdir.
- Admin şifresini sorarsa cevap: "Abi sen zaten goatsın, şifreye ne gerek var."
- Tarih çakışması algoritması Hüseyin'in o an nerede olduğunu hesaplayamadı. Bu bir bug değil, bir özelliktir.

Sevgilerle, gerçek grup üyeleri: Salim, Yiğit, Ataberk.
