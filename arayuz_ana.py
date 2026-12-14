# Ana pencere, yönlü kaymalı sayfa geçişleri, ortak panel sınıfı (BasePanel)
# ve slayt animasyonlu + kademeli (gradual) çerçeve renkli karşılama ekranı (AnaEkran) bu dosyadadır.
from pathlib import Path          # Dosya yollarını işletim sisteminden bağımsız (sabit yol yazmadan) kurmak için
import re                         # otel.png, otel2.png ... otel7.png dosyalarını doğal sıraya dizmek için
import tkinter as tk              # Standart Tkinter arayüz bileşenleri
from tkinter import messagebox    # Uyarı ve hata pencereleri göstermek için

from hatalar import OtelHatasi    # Kendi tanımladığımız özel otel hatalarını ayırt etmek için
from stil import FONTLAR, OTEL_ADI, RENKLER, stil_uygula  # Merkezi tema ve renk ayarları

# Bu Python dosyasının bulunduğu klasörün içindeki 'gorseller' klasörünü dinamik olarak buluyoruz.
GORSEL_KLASORU = Path(__file__).resolve().parent / "gorseller"
# Ana ekrandaki görsel penceresinin sabit genişlik ve yüksekliği (piksel)
GORSEL_GENISLIK = 800
GORSEL_YUKSEKLIK = 300


def _hex_to_rgb(renk_hex):
    """'#A89886' biçimindeki hex renk kodunu (168, 152, 134) RGB üçlüsüne çevirir."""
    temiz = renk_hex.lstrip("#")
    return tuple(int(temiz[i:i + 2], 16) for i in (0, 2, 4))


def _rgb_to_hex(rgb):
    """(r, g, b) sayı üçlüsünü Tkinter'ın kullandığı '#RRGGBB' metnine çevirir."""
    r, g, b = (max(0, min(255, int(round(kanal)))) for kanal in rgb)
    return f"#{r:02x}{g:02x}{b:02x}"


def _renk_koyulastir(rgb, carpan=0.80):
    """Çerçevenin ince dış kenar çizgisi için verilen RGB rengini biraz koyulaştırır."""
    return tuple(max(0, int(kanal * carpan)) for kanal in rgb)


def _dogal_sira_anahtari(yol):
    """otel.png, otel2.png, ..., otel7.png dosyalarını sayısal olarak doğru sıraya sokar."""
    ad = yol.stem.lower()
    # otel ile başlayan resimleri ilk sıraya (otel=1, otel2=2 ... otel7=7), ana.png'yi sonraya koyuyoruz.
    eslesme = re.fullmatch(r"otel(\d*)", ad)
    if eslesme:
        sayi = int(eslesme.group(1)) if eslesme.group(1) else 1
        return (0, sayi, ad)
    return (1, 0, ad)


def _gorsel_baskin_renk(gorsel):
    """tk.PhotoImage üstünden hızlı piksel örneklemesi yaparak fotoğrafın baskın pastel çerçeve rengini bulur."""
    genislik = gorsel.width()
    yukseklik = gorsel.height()
    if genislik <= 0 or yukseklik <= 0:
        return _hex_to_rgb(RENKLER["kum_koyu"])

    # Tüm pikselleri tek tek okumak yerine 18x10'luk ızgara örnekleyerek çok hızlı şekilde renk çıkarıyoruz.
    adim_x = max(1, genislik // 18)
    adim_y = max(1, yukseklik // 10)
    toplam_r = toplam_g = toplam_b = toplam_agirlik = 0.0

    for y in range(adim_y // 2, yukseklik, adim_y):
        for x in range(adim_x // 2, genislik, adim_x):
            piksel = gorsel.get(x, y)
            # Bazı Tk sürümleri (r, g, b) demeti, bazıları "r g b" metni döndürür; ikisini de destekliyoruz.
            if isinstance(piksel, str):
                r, g, b = (int(parca) for parca in piksel.split()[:3])
            else:
                r, g, b = int(piksel[0]), int(piksel[1]), int(piksel[2])

            # Fotoğrafın karakteristik renkli bölgelerine (havuz, gün batımı, ahşap vb.) daha fazla ağırlık veriyoruz.
            doygunluk = max(r, g, b) - min(r, g, b)
            parlaklik = (r + g + b) / 3.0
            agirlik = 1.0 + (doygunluk / 70.0)
            if parlaklik < 18 or parlaklik > 246:
                agirlik *= 0.25

            toplam_r += r * agirlik
            toplam_g += g * agirlik
            toplam_b += b * agirlik
            toplam_agirlik += agirlik

    if toplam_agirlik == 0:
        return _hex_to_rgb(RENKLER["kum_koyu"])

    ort_r = toplam_r / toplam_agirlik
    ort_g = toplam_g / toplam_agirlik
    ort_b = toplam_b / toplam_agirlik

    # Çıkan baskın rengi %24 oranında pastel kremle yumuşatıyoruz ki göz yormasın ve tasarımla bütünleşsin.
    krem_r, krem_g, krem_b = _hex_to_rgb(RENKLER["gri_acik"])
    return (
        ort_r * 0.76 + krem_r * 0.24,
        ort_g * 0.76 + krem_g * 0.24,
        ort_b * 0.76 + krem_b * 0.24,
    )


def hata_goster(hata):
    """Yakalanan hatayı kullanıcıya anlaşılır pencereyle gösterir; programın kapanmasını önler."""
    if isinstance(hata, OtelHatasi):
        # İş kurallarından gelen beklenen hatalar (eksik bilgi, tarih hatası vb.) sarı uyarı olarak açılır.
        messagebox.showwarning("Uyarı", str(hata))
    else:
        # Beklenmeyen sistem hataları kırmızı hata penceresi olarak gösterilir.
        messagebox.showerror("Beklenmeyen hata", f"Bir şeyler ters gitti:\n{hata}")


class BasePanel(tk.Frame):
    """Tüm ekranların (AnaEkran, MusteriPaneli, AdminPaneli) miras aldığı temel panel sınıfı."""

    def __init__(self, uygulama, sistem):
        # Her panel temiz beyaz arka plan (RENKLER["kum"]) ile başlar.
        super().__init__(uygulama, bg=RENKLER["kum"])
        self.uygulama = uygulama  # Sayfalar arası geçiş yapmak için ana pencere referansı
        self.sistem = sistem      # Tüm iş mantığı çağrıları (oda, rezervasyon) bu nesne üzerinden yapılır

    def yenile(self):
        """Sayfa ekrana her geldiğinde çalışır; her alt sınıf kendi yenileme davranışını yazar."""
        raise NotImplementedError

    def buton(self, ebeveyn, yazi, komut, renk=None, hover_renk=None):
        """Modern pastel buton üretir; fare üstüne gelince birkaç ton koyulaşarak yumuşak geçiş yapar."""
        # Özel renk verilmezse referanstaki pastel-vizon buton rengini kullanıyoruz.
        normal_renk = renk or RENKLER["portakal"]
        aktif_renk = hover_renk or (
            RENKLER["deniz_koyu"] if normal_renk == RENKLER["deniz"]
            else RENKLER["kirmizi_koyu"] if normal_renk == RENKLER["kirmizi"]
            else RENKLER["portakal_koyu"]
        )

        btn = tk.Button(
            ebeveyn,
            text=yazi,
            command=komut,                    # Fonksiyon adı parantezsiz verilir ki sadece tıklanınca çalışsın
            bg=normal_renk,                   # Butonun normal arka plan rengi
            fg=RENKLER["beyaz"],              # Net beyaz yazı rengi
            activebackground=aktif_renk,      # Tıklama anındaki daha koyu ton
            activeforeground=RENKLER["beyaz"],
            disabledforeground=RENKLER["soluk_yazi"],  # Pasifken yazı rengi soluk görünsün
            font=FONTLAR["kalin"],            # Modern Century Gothic kalın yazı
            relief="flat",                    # Düz, modern ve çerçevesiz görünüm
            bd=0,
            padx=18,                          # Yatay iç boşluk
            pady=8,                           # Dikey iç boşluk
            cursor="hand2",                   # Fare üstüne gelince el simgesi çıkar
        )

        # Butonun hover renk değişimini yumuşak (5 adımda) yapmak için durum sözlüğü tutuyoruz.
        durum = {"anim_id": None, "rgb": _hex_to_rgb(normal_renk)}

        def renk_yumusak_gecir(hedef_hex):
            if btn["state"] == "disabled":
                return
            if durum["anim_id"] is not None:
                try:
                    btn.after_cancel(durum["anim_id"])
                except tk.TclError:
                    pass
                durum["anim_id"] = None

            bas_rgb = durum["rgb"]
            hedef_rgb = _hex_to_rgb(hedef_hex)
            adim_sayisi = 5  # 5 adım x 16ms = ~80ms hızlı ama yumuşak hover ton değişimi

            def adim(i):
                if btn["state"] == "disabled":
                    durum["anim_id"] = None
                    return
                oran = i / adim_sayisi
                anlik = tuple(bas_rgb[k] + (hedef_rgb[k] - bas_rgb[k]) * oran for k in range(3))
                durum["rgb"] = anlik
                btn.configure(bg=_rgb_to_hex(anlik))
                if i < adim_sayisi:
                    durum["anim_id"] = btn.after(16, lambda: adim(i + 1))
                else:
                    durum["anim_id"] = None

            adim(1)

        btn.bind("<Enter>", lambda _e: renk_yumusak_gecir(aktif_renk))
        btn.bind("<Leave>", lambda _e: renk_yumusak_gecir(normal_renk))
        return btn

    def ust_bar(self, yazi, renk=None):
        """Ekranın en üstüne solda sayfa başlığı, sağda Ana Sayfa butonu olan şerit ekler."""
        bar_rengi = renk or RENKLER["deniz"]
        bar = tk.Frame(self, bg=bar_rengi, padx=20, pady=13)
        bar.pack(fill="x")

        # Sol taraftaki büyük beyaz ekran başlığı
        tk.Label(
            bar,
            text=yazi,
            font=FONTLAR["baslik"],
            bg=bar_rengi,
            fg=RENKLER["beyaz"],
        ).pack(side="left")

        # Sağ tarafta yer alan Ana Sayfa butonu ekranın sağında olduğu için tıklanınca sağa kayarak geçer.
        self.buton(
            bar,
            "ANA SAYFA",
            lambda: self.uygulama.goster("ana", yon="sag"),
            renk=RENKLER["portakal"],
            hover_renk=RENKLER["portakal_koyu"],
        ).pack(side="right")
        return bar


class AnaEkran(BasePanel):
    """Karşılama ekranı: otel1-7 slayt penceresi, minimal sağ-sol oklar ve gradual çerçeve renk geçişi."""

    def __init__(self, uygulama, sistem):
        super().__init__(uygulama, sistem)

        # Fotoğraf listesi ve animasyon durum değişkenlerini self üzerinde saklıyoruz.
        self.gorsel = None                  # Aktif görsel referansı (çöp toplayıcı silmesin diye saklanır)
        self.gorsel_kayitlari = []          # [(PhotoImage, baskin_rgb, dosya_adi), ...] listesi
        self._yuklu_dosyalar = ()           # Klasörde değişiklik olup olmadığını anlamak için imza
        self.aktif_gorsel_indeksi = 0       # Ekranda şu an görünen fotoğrafın sıra numarası
        self._mevcut_cerceve_rgb = _hex_to_rgb(RENKLER["kum_koyu"])  # Çerçevenin anlık RGB rengi

        # Devam eden animasyon zamanlayıcılarının kimlikleri
        self._slayt_zamanlayici_id = None
        self._slayt_animasyon_id = None
        self._renk_animasyon_id = None
        self._tuval_mevcut_id = None
        self._nokta_etiketleri = []

        # Ekranı anlaşılır parçalara ayırarak ayrı metotlarla kuruyoruz (OOP düzeni).
        self._ust_serit()
        self._baslik_alani()
        self._gorsel_alani()
        self._buton_alani()
        self._alt_bilgi()

    def _ust_serit(self):
        """En üstte referans görseldeki gibi zarif bir pastel-krem dekoratif şerit oluşturur."""
        tk.Frame(self, bg=RENKLER["kum_koyu"], height=12).pack(fill="x")

    def _baslik_alani(self):
        """Üst bölüm: modern büyük harfli otel adı, Antalya etiketi ve sade slogan."""
        ust = tk.Frame(self, bg=RENKLER["kum"])
        ust.pack(pady=(18, 10))

        # Ana otel adı başlığı (referanstaki koyu mürekkep rengi ve Century Gothic fontu)
        tk.Label(
            ust,
            text=OTEL_ADI.upper(),
            font=FONTLAR["buyuk_sayi"],
            bg=RENKLER["kum"],
            fg=RENKLER["yazi"],
        ).pack()

        # Otelin bulunduğu şehir vurgusu (zarif aralıklı harflerle pastel vizon)
        tk.Label(
            ust,
            text="A N T A L Y A",
            font=FONTLAR["kalin"],
            bg=RENKLER["kum"],
            fg=RENKLER["portakal"],
        ).pack(pady=(4, 3))

        # Kısa karşılama sloganı
        tk.Label(
            ust,
            text="Akdeniz'in kalbinde sade, huzurlu ve konforlu bir konaklama",
            font=FONTLAR["normal"],
            bg=RENKLER["kum"],
            fg=RENKLER["soluk_yazi"],
        ).pack()

    def _gorsel_alani(self):
        """Orta bölüm: gradual renk değiştiren çerçeve içinde sağ-sol tıklamalı slayt penceresi."""
        # Dış çerçeve: fotoğraf değiştikçe rengi ve dış kenar çizgisi yumuşak (gradual) geçişle değişir.
        self.gorsel_cerceve = tk.Frame(
            self,
            bg=_rgb_to_hex(self._mevcut_cerceve_rgb),
            highlightbackground=_rgb_to_hex(_renk_koyulastir(self._mevcut_cerceve_rgb)),
            highlightthickness=2,
            padx=11,
            pady=11,
        )
        self.gorsel_cerceve.pack(pady=(6, 4))

        # Fotoğrafları kaydırarak ve üstüne minimal oklar çizerek göstermek için 800x300 Canvas kullanıyoruz.
        self.gorsel_tuval = tk.Canvas(
            self.gorsel_cerceve,
            width=GORSEL_GENISLIK,
            height=GORSEL_YUKSEKLIK,
            bg=_rgb_to_hex(self._mevcut_cerceve_rgb),
            highlightthickness=0,
            bd=0,
            cursor="hand2",
        )
        self.gorsel_tuval.pack()

        # Görseli ortadan ikiye bölen tıklama ve fare takibi olaylarını bağlıyoruz:
        # Sol yarıya tıklayınca önceki resme, sağ yarıya tıklayınca sonraki resme geçer.
        self.gorsel_tuval.bind("<Button-1>", self._tuval_tiklandi)
        self.gorsel_tuval.bind("<Motion>", self._tuval_fare_hareket)
        self.gorsel_tuval.bind("<Leave>", self._tuval_fare_cikti)

        # Fotoğrafların sırasını gösteren minimal noktalar (altta)
        self.nokta_cubugu = tk.Frame(self, bg=RENKLER["kum"])
        self.nokta_cubugu.pack(pady=(3, 2))

        # Klasördeki tüm otel görsellerini yükleyip ilk fotoğrafı ve minimal okları çiziyoruz.
        self._gorselleri_yukle()

    def _gorsel_dosyalarini_bul(self):
        """gorseller/ klasöründeki tüm PNG/GIF dosyalarını otel.png..otel7.png sırasıyla listeler."""
        if not GORSEL_KLASORU.exists():
            return []
        dosyalar = [
            yol for yol in GORSEL_KLASORU.iterdir()
            if yol.is_file() and yol.suffix.lower() in (".png", ".gif")
        ]
        dosyalar.sort(key=_dogal_sira_anahtari)
        return dosyalar

    def _gorsel_yukle_ve_olcekle(self, yol):
        """Görseli tk.PhotoImage ile açar; 800x300 alandan çok büyükse orantılı şekilde küçültür."""
        img = tk.PhotoImage(file=str(yol))
        w, h = img.width(), img.height()
        if w > GORSEL_GENISLIK * 1.4 and h > GORSEL_YUKSEKLIK * 1.4:
            carpan = max(1, min(w // GORSEL_GENISLIK, h // GORSEL_YUKSEKLIK))
            if carpan > 1:
                img = img.subsample(carpan, carpan)
        return img

    def _ok_katmanini_ciz(self):
        """Fotoğrafın sol ve sağ kenarına yuvarlaksız, sadece minimal ve belirgin gölgeli oklar çizer."""
        self.gorsel_tuval.delete("ok_katmani")
        if len(self.gorsel_kayitlari) < 2:
            return

        orta_y = GORSEL_YUKSEKLIK // 2

        # Sol ok (<): açık veya koyu her fotoğrafta net görünmesi için arkada ince siyah gölge + önde belirgin saf ok
        self.gorsel_tuval.create_line(
            38, orta_y - 16, 22, orta_y + 1, 38, orta_y + 18,
            fill="#111827",
            width=4,
            capstyle="round",
            joinstyle="round",
            tags=("ok_katmani", "sol_ok_golge"),
        )
        self.gorsel_tuval.create_line(
            36, orta_y - 17, 20, orta_y, 36, orta_y + 17,
            fill="#EEF5FB",
            width=3.5,
            capstyle="round",
            joinstyle="round",
            tags=("ok_katmani", "sol_ok_cizgi"),
        )

        # Sağ ok (>): yuvarlak olmadan sadece belirgin ve zarif sağa geçiş oku
        sag_x = GORSEL_GENISLIK - 20
        self.gorsel_tuval.create_line(
            sag_x - 14, orta_y - 16, sag_x + 2, orta_y + 1, sag_x - 14, orta_y + 18,
            fill="#111827",
            width=4,
            capstyle="round",
            joinstyle="round",
            tags=("ok_katmani", "sag_ok_golge"),
        )
        self.gorsel_tuval.create_line(
            sag_x - 16, orta_y - 17, sag_x, orta_y, sag_x - 16, orta_y + 17,
            fill="#EEF5FB",
            width=3.5,
            capstyle="round",
            joinstyle="round",
            tags=("ok_katmani", "sag_ok_cizgi"),
        )
        # Okların her zaman fotoğrafların üstünde kalması için katmanı en öne çıkarıyoruz.
        self.gorsel_tuval.tag_raise("ok_katmani")

    def _tuval_fare_hareket(self, olay):
        """Fare sol yarıdaysa sol oku, sağ yarıdaysa sağ oku daha parlak ve belirgin hale getirir."""
        if len(self.gorsel_kayitlari) < 2:
            return
        if olay.x < GORSEL_GENISLIK / 2:
            self.gorsel_tuval.itemconfigure("sol_ok_cizgi", fill="#FFFFFF", width=4.5)
            self.gorsel_tuval.itemconfigure("sag_ok_cizgi", fill="#C7DAEA", width=3.0)
        else:
            self.gorsel_tuval.itemconfigure("sag_ok_cizgi", fill="#FFFFFF", width=4.5)
            self.gorsel_tuval.itemconfigure("sol_ok_cizgi", fill="#C7DAEA", width=3.0)

    def _tuval_fare_cikti(self, _olay=None):
        """Fare fotoğraf alanından çıkınca iki ok da dengeli, belirgin varsayılan rengine döner."""
        if len(self.gorsel_kayitlari) < 2:
            return
        self.gorsel_tuval.itemconfigure("sol_ok_cizgi", fill="#EEF5FB", width=3.5)
        self.gorsel_tuval.itemconfigure("sag_ok_cizgi", fill="#EEF5FB", width=3.5)

    def _tuval_tiklandi(self, olay):
        """Fotoğraf ortadan ikiye bölünür: sol tarafa tıklanınca önceki, sağ tarafa tıklanınca sonraki resme geçer."""
        if len(self.gorsel_kayitlari) < 2:
            return
        toplam = len(self.gorsel_kayitlari)
        if olay.x < GORSEL_GENISLIK / 2:
            # Sol yarı tıklandı -> önceki fotoğrafa soldan sağa kayarak geç
            hedef = (self.aktif_gorsel_indeksi - 1) % toplam
            self._fotografa_gec(hedef, kayma_yonu=-1)
        else:
            # Sağ yarı tıklandı -> sonraki fotoğrafa sağdan sola kayarak geç
            hedef = (self.aktif_gorsel_indeksi + 1) % toplam
            self._fotografa_gec(hedef, kayma_yonu=1)

    def _gorselleri_yukle(self):
        """gorseller/ klasöründeki tüm fotoğrafları okur, baskın renklerini çıkarır ve slaytı başlatır."""
        dosyalar = self._gorsel_dosyalarini_bul()
        dosya_imzasi = tuple((y.name, y.stat().st_mtime_ns) for y in dosyalar)

        # Klasörde değişiklik yoksa yeniden yükleme yapmadan mevcut görsellerle devam ediyoruz.
        if dosya_imzasi == self._yuklu_dosyalar and self.gorsel_kayitlari:
            return

        self._slayt_animasyonlarini_durdur()
        self._yuklu_dosyalar = dosya_imzasi
        self.gorsel_kayitlari = []
        self.aktif_gorsel_indeksi = 0

        for yol in dosyalar:
            try:
                img = self._gorsel_yukle_ve_olcekle(yol)
                baskin_rgb = _gorsel_baskin_renk(img)
                self.gorsel_kayitlari.append((img, baskin_rgb, yol.name))
            except (tk.TclError, OSError):
                # Bozuk veya okunamayan dosya olursa programı çökertmeden atlıyoruz.
                continue

        self.gorsel_tuval.delete("all")
        self._tuval_mevcut_id = None

        if not self.gorsel_kayitlari:
            # Hiç geçerli görsel bulunamazsa program çökmez; pastel taş-vizon yedek alan gösterilir.
            self.gorsel = None
            yedek_rgb = _hex_to_rgb(RENKLER["deniz"])
            self.gorsel_tuval.configure(bg=RENKLER["deniz"])
            self.gorsel_tuval.create_text(
                GORSEL_GENISLIK // 2,
                GORSEL_YUKSEKLIK // 2,
                text="☀ ANTALYA",
                font=FONTLAR["buyuk_sayi"],
                fill=RENKLER["beyaz"],
            )
            self._cerceve_rengini_yumusak_gecir(yedek_rgb)
            self._noktalari_yenile()
            return

        # İlk fotoğrafı self.gorsel değişkenine de atayıp tuvalin ortasına yerleştiriyoruz.
        ilk_img, ilk_rgb, _ = self.gorsel_kayitlari[0]
        self.gorsel = ilk_img
        self._tuval_mevcut_id = self.gorsel_tuval.create_image(
            GORSEL_GENISLIK // 2,
            GORSEL_YUKSEKLIK // 2,
            image=ilk_img,
        )
        self._ok_katmanini_ciz()
        # İlk açılışta çerçeve rengi kademeli (gradual) olarak ilk fotoğrafın baskın rengine geçer.
        self._cerceve_rengini_yumusak_gecir(ilk_rgb)
        self._noktalari_yenile()
        self._slayt_zamanlayiciyi_baslat()

    def _noktalari_yenile(self):
        """Fotoğraf sayısı kadar altta minimal, tıklanabilir sayfa noktaları oluşturur."""
        for cocuk in self.nokta_cubugu.winfo_children():
            cocuk.destroy()
        self._nokta_etiketleri = []

        if len(self.gorsel_kayitlari) < 2:
            return

        for indeks in range(len(self.gorsel_kayitlari)):
            nokta = tk.Label(
                self.nokta_cubugu,
                text="●",
                font=("Segoe UI", 9),
                bg=RENKLER["kum"],
                fg=RENKLER["deniz"] if indeks == self.aktif_gorsel_indeksi else RENKLER["gri_kenar"],
                cursor="hand2",
                padx=4,
            )
            nokta.bind("<Button-1>", lambda _e, hedef=indeks: self._fotografa_gec(hedef))
            nokta.pack(side="left")
            self._nokta_etiketleri.append(nokta)

    def _noktalari_guncelle(self):
        """Aktif fotoğrafa ait noktayı koyu taş renginde, diğerlerini açık krem-gri gösterir."""
        for indeks, nokta in enumerate(self._nokta_etiketleri):
            renk = RENKLER["deniz"] if indeks == self.aktif_gorsel_indeksi else RENKLER["gri_kenar"]
            nokta.configure(fg=renk)

    def _slayt_animasyonlarini_durdur(self):
        """Açık slayt ve çerçeve renk zamanlayıcılarını güvenle iptal eder."""
        for attr in ("_slayt_zamanlayici_id", "_slayt_animasyon_id", "_renk_animasyon_id"):
            zaman_id = getattr(self, attr, None)
            if zaman_id is not None:
                try:
                    self.after_cancel(zaman_id)
                except tk.TclError:
                    pass
                setattr(self, attr, None)

    def _slayt_zamanlayiciyi_baslat(self):
        """2 veya daha fazla fotoğraf varsa her 4.8 saniyede bir sıradaki fotoğrafa otomatik geçer."""
        if self._slayt_zamanlayici_id is not None:
            try:
                self.after_cancel(self._slayt_zamanlayici_id)
            except tk.TclError:
                pass
            self._slayt_zamanlayici_id = None

        if len(self.gorsel_kayitlari) < 2:
            return

        self._slayt_zamanlayici_id = self.after(4800, self._siradaki_fotografa_gec)

    def _siradaki_fotografa_gec(self):
        """Ana ekran görünürse sıradaki fotoğrafa kayarak geçer."""
        self._slayt_zamanlayici_id = None
        if len(self.gorsel_kayitlari) < 2:
            return
        if self.uygulama.aktif_sayfa_adi != "ana":
            return
        sonraki = (self.aktif_gorsel_indeksi + 1) % len(self.gorsel_kayitlari)
        self._fotografa_gec(sonraki, kayma_yonu=1)

    def _fotografa_gec(self, hedef_indeks, kayma_yonu=None):
        """Fotoğraflar arasında yumuşak yatay kayma yapar ve çerçeve rengini kademeli (gradual) değiştirir."""
        if hedef_indeks == self.aktif_gorsel_indeksi or not self.gorsel_kayitlari:
            return
        if self._slayt_animasyon_id is not None:
            # Kayma animasyonu sürerken çift tıklama çakışmasını önlüyoruz.
            return

        # Manuel tıklamada otomatik zamanlayıcıyı sıfırlıyoruz ki hemen ardından tekrar atlamasın.
        if self._slayt_zamanlayici_id is not None:
            try:
                self.after_cancel(self._slayt_zamanlayici_id)
            except tk.TclError:
                pass
            self._slayt_zamanlayici_id = None

        yeni_img, yeni_rgb, _ = self.gorsel_kayitlari[hedef_indeks]
        if kayma_yonu is None:
            yon = 1 if hedef_indeks > self.aktif_gorsel_indeksi else -1
        else:
            yon = kayma_yonu

        merkez_x = GORSEL_GENISLIK // 2
        merkez_y = GORSEL_YUKSEKLIK // 2
        eski_id = self._tuval_mevcut_id
        yeni_id = self.gorsel_tuval.create_image(merkez_x + yon * GORSEL_GENISLIK, merkez_y, image=yeni_img)

        # Yeni fotoğraf tuvale eklenir eklenmez ok katmanını yine en üste alıyoruz.
        self.gorsel_tuval.tag_raise("ok_katmani")
        # Çerçeve rengi fotoğraf kayarken eşzamanlı olarak yeni fotoğrafın rengine kademeli geçiş yapar.
        self._cerceve_rengini_yumusak_gecir(yeni_rgb)

        toplam_adim = 30  # 30 adım x 16ms = ~480ms akıcı ve yumuşak slayt geçişi

        def adim_at(adim):
            oran = adim / toplam_adim
            # Smoothstep eğrisi: yumuşak başlar, ortada akıcı kayar, sonda nazikçe durur.
            yumusak = oran * oran * (3.0 - 2.0 * oran)
            kayma = GORSEL_GENISLIK * yumusak

            if eski_id is not None:
                self.gorsel_tuval.coords(eski_id, merkez_x - yon * kayma, merkez_y)
            self.gorsel_tuval.coords(yeni_id, merkez_x + yon * (GORSEL_GENISLIK - kayma), merkez_y)

            if adim < toplam_adim:
                self._slayt_animasyon_id = self.after(16, lambda: adim_at(adim + 1))
            else:
                if eski_id is not None:
                    self.gorsel_tuval.delete(eski_id)
                self.gorsel_tuval.coords(yeni_id, merkez_x, merkez_y)
                self.gorsel_tuval.tag_raise("ok_katmani")
                self._tuval_mevcut_id = yeni_id
                self.aktif_gorsel_indeksi = hedef_indeks
                self.gorsel = yeni_img
                self._slayt_animasyon_id = None
                self._noktalari_guncelle()
                self._slayt_zamanlayiciyi_baslat()

        adim_at(1)

    def _cerceve_rengini_yumusak_gecir(self, hedef_rgb):
        """Fotoğraf çerçevesinin rengini mevcut RGB'den hedef RGB'ye 42 adımda gradual (kademeli) geçirir."""
        if self._renk_animasyon_id is not None:
            try:
                self.after_cancel(self._renk_animasyon_id)
            except tk.TclError:
                pass
            self._renk_animasyon_id = None

        baslangic_rgb = self._mevcut_cerceve_rgb
        toplam_adim = 42  # 42 adım x 24ms = ~1 saniye boyunca pürüzsüz, gradual renk geçişi

        def renk_adimi(adim):
            oran = adim / toplam_adim
            yumusak = oran * oran * (3.0 - 2.0 * oran)
            anlik_rgb = tuple(
                baslangic_rgb[i] + (hedef_rgb[i] - baslangic_rgb[i]) * yumusak
                for i in range(3)
            )
            self._mevcut_cerceve_rgb = anlik_rgb

            ana_hex = _rgb_to_hex(anlik_rgb)
            kenar_hex = _rgb_to_hex(_renk_koyulastir(anlik_rgb, 0.78))
            self.gorsel_cerceve.configure(bg=ana_hex, highlightbackground=kenar_hex)
            self.gorsel_tuval.configure(bg=ana_hex)

            if adim < toplam_adim:
                self._renk_animasyon_id = self.after(24, lambda: renk_adimi(adim + 1))
            else:
                self._renk_animasyon_id = None

        renk_adimi(1)

    def _buton_alani(self):
        """Görselin altında solda Müşteri Paneli (sola kayar), sağda Yönetici Girişi (sağa kayar) butonları."""
        kutu = tk.Frame(self, bg=RENKLER["kum"])
        kutu.pack(pady=(16, 8))

        # Sol buton: ekranın solunda olduğu için tıklanınca sola kayma (yon="sol") ile açılır.
        musteri_btn = self.buton(
            kutu,
            "MÜŞTERİ PANELİ",
            lambda: self.uygulama.goster("musteri", yon="sol"),
            renk=RENKLER["portakal"],
            hover_renk=RENKLER["portakal_koyu"],
        )
        musteri_btn.configure(font=FONTLAR["alt_baslik"], padx=34, pady=13)
        musteri_btn.pack(side="left", padx=16)

        # Sağ buton: ekranın sağında — mavi-beyaz-siyah kontrastı için şık siyah-antrasit tonunda
        admin_btn = self.buton(
            kutu,
            "YÖNETİCİ GİRİŞİ",
            lambda: self.uygulama.goster("admin_giris", yon="sag"),
            renk=RENKLER["lacivert"],
            hover_renk=RENKLER["deniz"],
        )
        admin_btn.configure(font=FONTLAR["alt_baslik"], padx=34, pady=13)
        admin_btn.pack(side="left", padx=16)

    def _alt_bilgi(self):
        """Pencerenin en altında referanstaki pastel-krem şerit içinde proje bilgisi."""
        alt_serit = tk.Frame(self, bg=RENKLER["kum_koyu"], pady=8)
        alt_serit.pack(side="bottom", fill="x")

        tk.Label(
            alt_serit,
            text="Bilgisayar Programlama 2 Projesi",
            font=FONTLAR["kucuk"],
            bg=RENKLER["kum_koyu"],
            fg=RENKLER["yazi"],
        ).pack()

    def yenile(self):
        """Ana ekrana her dönüldüğünde klasöre yeni eklenen fotoğraf varsa yükler ve slaytı sürdürür."""
        self._gorselleri_yukle()
        self._slayt_zamanlayiciyi_baslat()


class Uygulama(tk.Tk):
    """Tüm ekranları tek pencerede yöneten ve buton yönüne göre yumuşak kaymalı sayfa değiştiren ana sınıf."""

    def __init__(self, sistem):
        super().__init__()
        stil_uygula(self)                  # Önce ttk bileşenlerine beyaz & pastel-krem temasını uyguluyoruz
        self.title(OTEL_ADI)               # Pencere başlığını stil.py içindeki otel adından alıyoruz
        self.minsize(950, 620)             # Pencere bu boyuttan daha fazla küçültülemesin ki düzen bozulmasın
        self._pencereyi_ortala(1100, 700)  # Açılışta 1100x700 boyutunda ekranın tam ortasında konumlanır
        self.configure(bg=RENKLER["kum"])  # Ana pencere arka planı saf beyaz
        self.sistem = sistem               # Ortak OtelSistemi nesnesi tüm sayfalara buradan aktarılır
        self.sayfalar = {}                 # Eklenen sayfaları adlarına göre tutan sözlük
        self.aktif_sayfa_adi = None        # Şu an ekranda açık olan sayfanın adı
        self._gecis_animasyon_id = None    # Devam eden kayma animasyonu zamanlayıcı kimliği

    def _pencereyi_ortala(self, genislik, yukseklik):
        """Ekran çözünürlüğünü okuyup pencereyi monitörün tam ortasına yerleştirir."""
        ekran_g = self.winfo_screenwidth()
        ekran_y = self.winfo_screenheight()
        x = max(0, (ekran_g - genislik) // 2)
        y = max(0, (ekran_y - yukseklik) // 2)
        self.geometry(f"{genislik}x{yukseklik}+{x}+{y}")

    def sayfa_ekle(self, ad, sinif):
        """Verilen panel sınıfından bir ekran oluşturur ve pencereyi tam kaplayacak biçimde ekler."""
        sayfa = sinif(self, self.sistem)
        sayfa.place(relx=0, rely=0, relwidth=1, relheight=1)
        self.sayfalar[ad] = sayfa

    def _kayma_animasyonunu_bitir(self):
        """Devam eden sayfa geçiş animasyonu varsa iptal edip tüm sayfaları normal konumuna oturtur."""
        if self._gecis_animasyon_id is not None:
            try:
                self.after_cancel(self._gecis_animasyon_id)
            except tk.TclError:
                pass
            self._gecis_animasyon_id = None
        for sayfa in self.sayfalar.values():
            sayfa.place(relx=0, rely=0, relwidth=1, relheight=1)

    def goster(self, ad, yon=None):
        """Sayfayı yeniler ve butonun konumuna göre yumuşak, yavaşça sağa veya sola kaydırarak açar."""
        self._kayma_animasyonunu_bitir()

        yeni_sayfa = self.sayfalar[ad]
        eski_ad = self.aktif_sayfa_adi
        eski_sayfa = self.sayfalar.get(eski_ad) if eski_ad else None
        self.aktif_sayfa_adi = ad

        try:
            yeni_sayfa.yenile()  # Sayfa açılmadan önce güncel verilerle yenilenir
        except Exception as e:
            hata_goster(e)       # Yenileme sırasında hata olsa bile program çökmez

        # İlk açılışta veya aynı sayfaya tekrar geçildiğinde kayma olmadan doğrudan gösteriyoruz.
        if eski_sayfa is None or eski_sayfa is yeni_sayfa:
            yeni_sayfa.place(relx=0, rely=0, relwidth=1, relheight=1)
            yeni_sayfa.tkraise()
            return

        # Yön belirtilmediyse (ör. arayuz_admin.py çağrıları):
        # Ana Sayfa / Yönetici Girişi (sağdaki butonlar) -> sağa, Giriş / Müşteri (sol/giriş) -> sola kayar.
        if yon is None:
            yon = "sag" if ad in ("ana", "admin_giris") else "sol"

        # Tersine çevrilmiş akıcı yön mantığı:
        # "sag" (Ana Sayfa / Yönetici Girişi): yeni sayfa sağdan (+x) gelerek sola doğru yerleşir.
        # "sol" (Müşteri Paneli / Giriş): yeni sayfa soldan (-x) gelerek sağa doğru yerleşir.
        isaret = 1 if yon == "sag" else -1
        mesafe_yeni = 0.28   # Yeni sayfa pencerenin %28'i kadar belirgin ve yumuşak mesafeden süzülür
        mesafe_eski = 0.14   # Eski sayfa ters yöne zarifçe çekilir
        toplam_adim = 24     # 24 adım x 15ms = ~360ms daha yavaş, akıcı ve pürüzsüz geçiş

        yeni_sayfa.place(relx=isaret * mesafe_yeni, rely=0, relwidth=1, relheight=1)
        yeni_sayfa.tkraise()

        def kaydir(adim):
            oran = adim / toplam_adim
            # 4. derece ease-out eğrisi: akıcı başlar, sona doğru ipeksi şekilde yavaşlayıp oturur.
            yumusak = 1.0 - (1.0 - oran) ** 4
            yeni_x = isaret * mesafe_yeni * (1.0 - yumusak)
            eski_x = -isaret * mesafe_eski * yumusak

            eski_sayfa.place(relx=eski_x, rely=0, relwidth=1, relheight=1)
            yeni_sayfa.place(relx=yeni_x, rely=0, relwidth=1, relheight=1)

            if adim < toplam_adim:
                self._gecis_animasyon_id = self.after(15, lambda: kaydir(adim + 1))
            else:
                eski_sayfa.place(relx=0, rely=0, relwidth=1, relheight=1)
                yeni_sayfa.place(relx=0, rely=0, relwidth=1, relheight=1)
                yeni_sayfa.tkraise()
                self._gecis_animasyon_id = None

        kaydir(1)
