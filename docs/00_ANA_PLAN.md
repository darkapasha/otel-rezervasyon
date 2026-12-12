# Mini Otel Rezervasyon Sistemi: Ana Plan (herkes önce bunu okusun)

12 Aralık 2026 · Ahmed Salim Otlu, Mustafa Yiğit Koçer, Ataberk Mataracı

## Genel bakış

Python ve Tkinter ile Antalya'da bir otelin rezervasyon sistemini yazıyoruz. Müşteri oda arayıp rezervasyon yapacak, sorgulayıp iptal edecek. Yönetici şifreyle girip odaları, rezervasyonları, müşterileri, doluluğu ve geliri yönetecek. Tüm veriler JSON dosyalarında saklanacak, program kapanıp açılınca kaybolmayacak.

Sunumlar 14 Aralık 2026 ile 1 Ocak 2027 arasındaki lab saatlerinde. Sıramızı bilmediğimiz için plan en kötü ihtimale, yani **14 Aralık Pazartesi**'ye göre yapıldı. Sıramız daha geç çıkarsa takvimdeki "Süre uzarsa" bölümüne geçiyoruz.

| Kişi | Görev | Dosyalar |
| --- | --- | --- |
| Ahmed Salim Otlu | Çekirdek mantık: sınıflar, JSON, tarih çakışması algoritması, ücret, istatistik. Rapor ve sunumu birleştirme | `hatalar.py`, `modeller.py`, `veri.py`, `sistem.py`, `main.py` |
| Mustafa Yiğit Koçer | Ana pencere, sayfa geçişi, tasarım ve müşteri paneli | `stil.py`, `arayuz_ana.py`, `arayuz_musteri.py`, `gorseller/` |
| Ataberk Mataracı | Yönetici girişi ve yönetici paneli (dashboard, oda, rezervasyon, müşteri, doluluk, grafik) | `arayuz_admin.py` |

Plan dört dosyadan oluşuyor:

| Dosya | Kim okur | İçinde ne var |
| --- | --- | --- |
| **Bu dosya (ana plan)** | Herkes, önce bu | Proje kimliği, kurulum, klasör yapısı, ortak mimari, not kriterleri, yapay zeka ile çalışma, rapor, takvim, kurallar |
| [01_Salim_Gorevler.md](01_Salim_Gorevler.md) | Salim | Çekirdek mantık, veri, test, birleştirme, rapor; her görev için yapay zeka promptu |
| [02_Yigit_Gorevler.md](02_Yigit_Gorevler.md) | Yiğit | Ana ekran, tasarım, müşteri paneli; her görev için yapay zeka promptu |
| [03_Ataberk_Gorevler.md](03_Ataberk_Gorevler.md) | Ataberk | Yönetici girişi ve paneli, grafik; her görev için yapay zeka promptu |

Sıra şöyle: önce bu dosyada "Ortak kurulum"u yapın, "Ortak mimari"deki sınıf ve metot isimlerine göz atın, sonra kendi görev dosyanıza geçin. Yapılacaklar GitHub'da da **Issues** sekmesinde herkese atanmış olarak ve [Yapılacaklar panosunda](https://github.com/users/darkapasha/projects/1) duruyor; bir görevi bitirince hem dosyadaki kutucuğu işaretleyin hem issue'yu kapatın.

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

Kodu yapay zeka asistanınız (Claude, ChatGPT, Copilot) yazacak. Herkesin görev dosyasında, her görevin altında **🤖 Yapay zekaya yapıştır** kutusu var. Her kutu tek başına yeterli, uzun ve eksiksiz bir prompt: projeyi, kuralları, kullanılacak metotları ve yapılacak işi anlatıyor.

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
- Kendi görev dosyanızdaki kutucukları işaretleyin ve biten görevin GitHub issue'sunu kapatın.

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
