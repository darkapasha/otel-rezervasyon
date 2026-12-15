# Ana pencere, yönlü kaymalı sayfa geçişleri, ortak panel sınıfı (BasePanel)
# ve tam ekran web sitesi düzeninde tasarlanmış AnaEkran bu dosyadadır.
from pathlib import Path          # Dosya yollarını işletim sisteminden bağımsız (sabit yol yazmadan) kurmak için
import re                         # otel.png, otel2.png ... otel7.png dosyalarını doğal sıraya dizmek için
import tkinter as tk              # Standart Tkinter arayüz bileşenleri
from tkinter import messagebox, ttk  # Genel uyarı penceresi ve modern kaydırma çubuğu için

from hatalar import OtelHatasi    # Kendi tanımladığımız özel otel hatalarını ayırt etmek için
from modeller import ODA_TIPLERI  # 4 oda tipini dinamik vitrin kartlarında listelemek için
from stil import (                # Merkezi pastel tema, dalga üst çubuk ve görsel yol yardımcıları
    FONTLAR,
    OTEL_ADI,
    RENKLER,
    DalgaUstBar,
    dalga_gorsel_yolu,
    oda_gorsel_yolu,
    stil_uygula,
)

# Bu Python dosyasının bulunduğu klasörün içindeki 'gorseller' klasörünü dinamik olarak buluyoruz.
GORSEL_KLASORU = Path(__file__).resolve().parent / "gorseller"
# Ana ekrandaki slayt penceresinin sabit genişlik ve yüksekliği (piksel)
GORSEL_GENISLIK = 800
GORSEL_YUKSEKLIK = 300


def _hex_to_rgb(renk_hex):
    """'#5B9BD5' biçimindeki hex renk kodunu (91, 155, 213) RGB üçlüsüne çevirir."""
    temiz = renk_hex.lstrip("#")
    return tuple(int(temiz[i:i + 2], 16) for i in (0, 2, 4))


def _rgb_to_hex(rgb):
    """(r, g, b) sayı üçlüsünü Tkinter'ın kullandığı '#RRGGBB' metnine çevirir."""
    r, g, b = (max(0, min(255, int(round(kanal)))) for kanal in rgb)
    return f"#{r:02x}{g:02x}{b:02x}"


def _renk_koyulastir(rgb, carpan=0.82):
    """Çerçevenin ince dış kenar çizgisi için verilen RGB rengini hafifçe koyulaştırır."""
    return tuple(max(0, int(kanal * carpan)) for kanal in rgb)


def _dogal_sira_anahtari(yol):
    """otel.png, otel2.png, ..., otel7.png dosyalarını sayısal olarak doğru sıraya sokar."""
    ad = yol.stem.lower()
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

    adim_x = max(1, genislik // 18)
    adim_y = max(1, yukseklik // 10)
    toplam_r = toplam_g = toplam_b = toplam_agirlik = 0.0

    for y in range(adim_y // 2, yukseklik, adim_y):
        for x in range(adim_x // 2, genislik, adim_x):
            piksel = gorsel.get(x, y)
            if isinstance(piksel, str):
                r, g, b = (int(parca) for parca in piksel.split()[:3])
            else:
                r, g, b = int(piksel[0]), int(piksel[1]), int(piksel[2])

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

    # Baskın rengi %24 oranında açık buz mavisiyle yumuşatıyoruz ki göz yormayan pastel tonda kalsın.
    buz_r, buz_g, buz_b = _hex_to_rgb(RENKLER["gri_acik"])
    return (
        ort_r * 0.76 + buz_r * 0.24,
        ort_g * 0.76 + buz_g * 0.24,
        ort_b * 0.76 + buz_b * 0.24,
    )


def hata_goster(hata):
    """Genel/beklenmeyen hataları kullanıcıya anlaşılır pencereyle gösterir; programın kapanmasını önler."""
    if isinstance(hata, OtelHatasi):
        messagebox.showwarning("Uyarı", str(hata))
    else:
        messagebox.showerror("Beklenmeyen hata", f"Bir şeyler ters gitti:\n{hata}")


class BasePanel(tk.Frame):
    """Tüm ekranların (AnaEkran, MusteriPaneli, AdminPaneli) miras aldığı temel panel sınıfı."""

    def __init__(self, uygulama, sistem):
        super().__init__(uygulama, bg=RENKLER["kum"])
        self.uygulama = uygulama  # Sayfalar arası geçiş yapmak için ana pencere referansı
        self.sistem = sistem      # Tüm iş mantığı çağrıları (oda, rezervasyon) bu nesne üzerinden yapılır

    def yenile(self):
        """Sayfa ekrana her geldiğinde çalışır; her alt sınıf kendi yenileme davranışını yazar."""
        raise NotImplementedError

    def buton(self, ebeveyn, yazi, komut, renk=None, hover_renk=None):
        """Modern pastel buton üretir; fare üstüne gelince birkaç ton koyulaşarak yumuşak geçiş yapar."""
        normal_renk = renk or RENKLER["portakal"]
        aktif_renk = hover_renk or (
            RENKLER["deniz_koyu"] if normal_renk == RENKLER["deniz"]
            else RENKLER["kirmizi_koyu"] if normal_renk == RENKLER["kirmizi"]
            else RENKLER["deniz"] if normal_renk == RENKLER["lacivert"]
            else RENKLER["portakal_koyu"]
        )

        btn = tk.Button(
            ebeveyn,
            text=yazi,
            command=komut,                    # Fonksiyon adı parantezsiz verilir ki sadece tıklanınca çalışsın
            bg=normal_renk,
            fg=RENKLER["beyaz"],
            activebackground=aktif_renk,
            activeforeground=RENKLER["beyaz"],
            disabledforeground=RENKLER["soluk_yazi"],
            font=FONTLAR["kalin"],
            relief="flat",
            bd=0,
            padx=18,
            pady=8,
            cursor="hand2",
        )

        # Fare üstüne gelip ayrılınca 5 adımda yumuşak ton değişimi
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
            adim_sayisi = 5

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

    def ust_bar(self, yazi, renk=None, alt_yazi=""):
        """Düz dikdörtgen yerine organik kıvrımlı dalga başlık çubuğu (DalgaUstBar) ekler."""
        bar = DalgaUstBar(
            self,
            baslik=yazi,
            alt_yazi=alt_yazi,
            renk=renk or RENKLER["deniz"],
            sag_buton_olustur=lambda ebeveyn: self.buton(
                ebeveyn,
                "ANA SAYFA",
                lambda: self.uygulama.goster("ana", yon="sag"),
                renk=RENKLER["portakal"],
                hover_renk=RENKLER["portakal_koyu"],
            ),
        )
        bar.pack(fill="x")
        return bar


class AnaEkran(BasePanel):
    """Tam ekran büyütüldüğünde de dolu ve modern görünen, gerçek otel web sitesi düzeninde ana sayfa."""

    def __init__(self, uygulama, sistem):
        super().__init__(uygulama, sistem)

        # Slayt, oda vitrini ve pürüzsüz dalga görselleri çöp toplayıcı silmesin diye self üzerinde saklanır.
        self.gorsel = None
        self.gorsel_kayitlari = []
        self._oda_gorselleri = {}
        self._oda_kart_bilgileri = {}
        self._hero_sol_img = self._dalga_yukle("dalga_hero_sol.png")
        self._hero_sag_img = self._dalga_yukle("dalga_hero_sag.png")
        self._alt_dalga_img = self._dalga_yukle("dalga_alt.png")
        self._yuklu_dosyalar = ()
        self.aktif_gorsel_indeksi = 0
        self._mevcut_cerceve_rgb = _hex_to_rgb(RENKLER["kum_koyu"])

        # Animasyon zamanlayıcı kimlikleri
        self._slayt_zamanlayici_id = None
        self._slayt_animasyon_id = None
        self._renk_animasyon_id = None
        self._tuval_mevcut_id = None
        self._nokta_etiketleri = []

        # 1. Üstte sabit modern web sitesi gezinme menüsü (Navbar)
        self._web_navbar_kur()

        # 2. Altta kaydırılabilir, tam ekranda kenarları boş bırakmayan modern web gövdesi
        self._kaydirilabilir_govde_kur()
        self._hero_ve_slayt_alani()
        self._odalarimiz_vitrini()
        self._otel_imkanlari_bolumu()
        self._otel_bilgi_bolumu()
        self._dalga_alt_bilgi()

    # =========================================================================
    # WEB SİTESİ ÜST MENÜSÜ (NAVBAR)
    # =========================================================================
    def _web_navbar_kur(self):
        """Gerçek otel web sitelerindeki gibi solda marka, sağda menü linkleri ve yönetici girişi."""
        navbar = tk.Frame(self, bg=RENKLER["beyaz"], padx=28, pady=12)
        navbar.pack(fill="x")

        # Sol taraf: Otel adı ve Antalya etiketi
        marka = tk.Frame(navbar, bg=RENKLER["beyaz"])
        marka.pack(side="left")

        tk.Label(
            marka,
            text=OTEL_ADI.upper(),
            font=FONTLAR["alt_baslik"],
            bg=RENKLER["beyaz"],
            fg=RENKLER["yazi"],
        ).pack(side="left")

        tk.Label(
            marka,
            text="  ·  ANTALYA",
            font=FONTLAR["kalin"],
            bg=RENKLER["beyaz"],
            fg=RENKLER["portakal"],
        ).pack(side="left")

        # Sağ taraf: temiz web menü bağlantıları ve Yönetici Girişi butonu
        menu = tk.Frame(navbar, bg=RENKLER["beyaz"])
        menu.pack(side="right")

        linkler = (
            ("Odalar", lambda: self._musteriye_git(sekme=0)),
            ("İmkanlar", self._imkanlara_kaydir),
            ("Rezervasyon Yap", lambda: self._musteriye_git(sekme=1)),
            ("Rezervasyonum", lambda: self._musteriye_git(sekme=2)),
            ("Görüş ve Öneri", lambda: self._musteriye_git(sekme=3)),
        )
        for metin, komut in linkler:
            lbl = tk.Label(
                menu,
                text=metin,
                font=FONTLAR["kalin"],
                bg=RENKLER["beyaz"],
                fg=RENKLER["soluk_yazi"],
                padx=14,
                pady=6,
                cursor="hand2",
            )
            lbl.pack(side="left")
            lbl.bind("<Button-1>", lambda _e, k=komut: k())
            lbl.bind("<Enter>", lambda _e, l=lbl: l.configure(fg=RENKLER["deniz"]))
            lbl.bind("<Leave>", lambda _e, l=lbl: l.configure(fg=RENKLER["soluk_yazi"]))

        # Sağ uçta şık siyah-antrasit Yönetici Girişi butonu
        admin_btn = self.buton(
            menu,
            "YÖNETİCİ GİRİŞİ",
            lambda: self.uygulama.goster("admin_giris", yon="sag"),
            renk=RENKLER["lacivert"],
            hover_renk=RENKLER["deniz"],
        )
        admin_btn.configure(padx=16, pady=7)
        admin_btn.pack(side="left", padx=(12, 0))

        # İnce yumuşak alt çizgi
        tk.Frame(self, bg=RENKLER["gri_kenar"], height=1).pack(fill="x")

    def _musteriye_git(self, sekme=0, oda_tipi=None):
        """Ana ekrandaki menü veya oda kartlarından Müşteri Paneli'nin ilgili sekmesine doğrudan geçer."""
        self.uygulama.goster("musteri", yon="sol")
        musteri = self.uygulama.sayfalar.get("musteri")
        if musteri is None:
            return
        if hasattr(musteri, "_sekme_sec"):
            musteri._sekme_sec(sekme)
        if oda_tipi and hasattr(musteri, "oda_tipi_ile_filtrele"):
            musteri.oda_tipi_ile_filtrele(oda_tipi)

    # =========================================================================
    # KAYDIRILABİLİR WEB GÖVDESİ (Tam ekranda ve normal boyutta dengeli)
    # =========================================================================
    def _kaydirilabilir_govde_kur(self):
        """Ana sayfa içeriğini fare tekerleğiyle kaydırılabilen, pencere genişliğine uyumlu alana alır."""
        kapsayici = tk.Frame(self, bg=RENKLER["kum"])
        kapsayici.pack(fill="both", expand=True)

        self.ana_tuval = tk.Canvas(kapsayici, bg=RENKLER["kum"], highlightthickness=0, bd=0)
        kaydirma = ttk.Scrollbar(kapsayici, orient="vertical", command=self.ana_tuval.yview)
        self.ana_tuval.configure(yscrollcommand=kaydirma.set)

        self.ana_tuval.pack(side="left", fill="both", expand=True)
        kaydirma.pack(side="right", fill="y")

        self.icerik = tk.Frame(self.ana_tuval, bg=RENKLER["kum"])
        self._icerik_pencere_id = self.ana_tuval.create_window((0, 0), window=self.icerik, anchor="nw")

        # İçerik yüksekliği değiştikçe kaydırma sınırlarını, pencere genişledikçe içerik genişliğini eşliyoruz.
        self.icerik.bind(
            "<Configure>",
            lambda _e: self.ana_tuval.configure(scrollregion=self.ana_tuval.bbox("all")),
        )
        self.ana_tuval.bind(
            "<Configure>",
            lambda e: self.ana_tuval.itemconfigure(self._icerik_pencere_id, width=e.width),
        )
        # Fare tekerleği ana sayfa üzerindeyken akıcı kaydırma sağlar.
        self.ana_tuval.bind("<Enter>", lambda _e: self.ana_tuval.bind_all("<MouseWheel>", self._tekerlek_kaydir))
        self.ana_tuval.bind("<Leave>", lambda _e: self.ana_tuval.unbind_all("<MouseWheel>"))

    def _tekerlek_kaydir(self, olay):
        """Fare tekerleğiyle ana sayfanın yukarı-aşağı yumuşak kaymasını sağlar."""
        if self.uygulama.aktif_sayfa_adi == "ana":
            self.ana_tuval.yview_scroll(int(-1 * (olay.delta / 120)), "units")

    # =========================================================================
    # BÖLÜM 1: ORGANİK EĞRİLİ HERO ALANI VE OTEL SLAYT PENCERESİ
    # =========================================================================
    def _hero_ve_slayt_alani(self):
        """Arkada yumuşak pastel mavi organik eğriler, ortada başlık ve slayt penceresi."""
        # Arka planda büyük ekranlarda boşluğu zarifçe dolduran organik dalga süslü Hero çerçevesi
        hero_wrap = tk.Frame(self.icerik, bg=RENKLER["kum"])
        hero_wrap.pack(fill="x")

        self.hero_arka = tk.Canvas(hero_wrap, bg=RENKLER["kum"], highlightthickness=0, bd=0)
        self.hero_arka.place(relx=0, rely=0, relwidth=1, relheight=1)
        hero_wrap.bind("<Configure>", self._hero_egrilerini_ciz)

        # Hero içeriğini ortalayan şeffaf-uyumlu iç sütun
        hero_icerik = tk.Frame(hero_wrap, bg=RENKLER["kum"])
        hero_icerik.pack(pady=(22, 18))

        # Üst küçük mavi etiket + büyük başlık + kısa slogan
        tk.Label(
            hero_icerik,
            text="AKDENİZ'İN KALBİNDE BUTİK KONAKLAMA",
            font=FONTLAR["kucuk"],
            bg=RENKLER["kum"],
            fg=RENKLER["portakal"],
        ).pack()

        tk.Label(
            hero_icerik,
            text=OTEL_ADI.upper(),
            font=FONTLAR["buyuk_sayi"],
            bg=RENKLER["kum"],
            fg=RENKLER["yazi"],
        ).pack(pady=(4, 2))

        tk.Label(
            hero_icerik,
            text="Antalya sahilinde ferah odalar, anında online rezervasyon ve 7+ gece %10 indirim ayrıcalığı",
            font=FONTLAR["normal"],
            bg=RENKLER["kum"],
            fg=RENKLER["soluk_yazi"],
        ).pack(pady=(0, 14))

        # Gradual (kademeli) renk değiştiren fotoğraf çerçevesi
        self.gorsel_cerceve = tk.Frame(
            hero_icerik,
            bg=_rgb_to_hex(self._mevcut_cerceve_rgb),
            highlightbackground=_rgb_to_hex(_renk_koyulastir(self._mevcut_cerceve_rgb)),
            highlightthickness=2,
            padx=10,
            pady=10,
        )
        self.gorsel_cerceve.pack()

        # Slayt penceresi (800x300 Canvas)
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

        self.gorsel_tuval.bind("<Button-1>", self._tuval_tiklandi)
        self.gorsel_tuval.bind("<Motion>", self._tuval_fare_hareket)
        self.gorsel_tuval.bind("<Leave>", self._tuval_fare_cikti)

        # Altta slayt noktaları
        self.nokta_cubugu = tk.Frame(hero_icerik, bg=RENKLER["kum"])
        self.nokta_cubugu.pack(pady=(6, 12))

        # Ana aksiyon butonları (Müşteri Paneli + Rezervasyon Sorgula)
        buton_satiri = tk.Frame(hero_icerik, bg=RENKLER["kum"])
        buton_satiri.pack()

        ana_cta = self.buton(
            buton_satiri,
            "MÜŞTERİ PANELİ  ·  ODA ARA",
            lambda: self._musteriye_git(sekme=0),
            renk=RENKLER["portakal"],
            hover_renk=RENKLER["portakal_koyu"],
        )
        ana_cta.configure(font=FONTLAR["alt_baslik"], padx=30, pady=12)
        ana_cta.pack(side="left", padx=8)

        sorgu_cta = self.buton(
            buton_satiri,
            "REZERVASYONUMU SORGULA",
            lambda: self._musteriye_git(sekme=2),
            renk=RENKLER["deniz"],
            hover_renk=RENKLER["deniz_koyu"],
        )
        sorgu_cta.configure(font=FONTLAR["alt_baslik"], padx=24, pady=12)
        sorgu_cta.pack(side="left", padx=8)

        self._gorselleri_yukle()

    def _dalga_yukle(self, dosya_adi):
        """gorseller/ altındaki anti-alias dalga PNG görselini güvenle yükler."""
        yol = dalga_gorsel_yolu(dosya_adi)
        if not yol.exists():
            return None
        try:
            return tk.PhotoImage(file=str(yol))
        except tk.TclError:
            return None

    def _hero_egrilerini_ciz(self, olay):
        """Pencere genişledikçe sağ ve sol kenarlara pikselsiz anti-alias pastel mavi eğriler yerleştirir."""
        w, h = olay.width, olay.height
        self.hero_arka.delete("all")
        if w < 100 or h < 100:
            return

        if self._hero_sol_img is not None:
            self.hero_arka.create_image(0, 0, anchor="nw", image=self._hero_sol_img)
        if self._hero_sag_img is not None:
            self.hero_arka.create_image(w, 0, anchor="ne", image=self._hero_sag_img)

    # =========================================================================
    # BÖLÜM 2: ODALARIMIZ VİTRİNİ (4 Oda Tipi + Oda Fotoğrafları)
    # =========================================================================
    def _odalarimiz_vitrini(self):
        """Ana ekranda 4 oda tipini fotoğrafları ve güncel gecelik fiyatlarıyla sergiler."""
        bolum = tk.Frame(self.icerik, bg=RENKLER["kart"], pady=26, padx=24)
        bolum.pack(fill="x", pady=(6, 0))

        # Bölüm başlığı
        tk.Label(
            bolum,
            text="ODALARIMIZ",
            font=FONTLAR["baslik"],
            bg=RENKLER["kart"],
            fg=RENKLER["yazi"],
        ).pack()
        tk.Label(
            bolum,
            text="İlgilendiğiniz oda tipine tıklayarak müsait odaları hemen filtreleyebilirsiniz",
            font=FONTLAR["normal"],
            bg=RENKLER["kart"],
            fg=RENKLER["soluk_yazi"],
        ).pack(pady=(3, 18))

        # 4 oda kartını eşit ve ortalı dizen yatay ızgara
        izgara = tk.Frame(bolum, bg=RENKLER["kart"])
        izgara.pack()

        for sutun, tip in enumerate(ODA_TIPLERI):
            kart = tk.Frame(
                izgara,
                bg=RENKLER["beyaz"],
                highlightbackground=RENKLER["gri_kenar"],
                highlightthickness=1,
                cursor="hand2",
            )
            kart.grid(row=0, column=sutun, padx=10, pady=4, sticky="n")

            # Oda fotoğrafını yükleyip kartın üstüne koyuyoruz.
            gorsel_etiketi = tk.Label(kart, bg=RENKLER["deniz_acik"], bd=0, cursor="hand2")
            gorsel_etiketi.pack()

            metin_kutu = tk.Frame(kart, bg=RENKLER["beyaz"], padx=14, pady=12)
            metin_kutu.pack(fill="x")

            baslik_lbl = tk.Label(
                metin_kutu,
                text=tip,
                font=FONTLAR["alt_baslik"],
                bg=RENKLER["beyaz"],
                fg=RENKLER["yazi"],
                anchor="w",
                cursor="hand2",
            )
            baslik_lbl.pack(fill="x")

            fiyat_lbl = tk.Label(
                metin_kutu,
                text="",
                font=FONTLAR["normal"],
                bg=RENKLER["beyaz"],
                fg=RENKLER["deniz"],
                anchor="w",
                cursor="hand2",
            )
            fiyat_lbl.pack(fill="x", pady=(3, 6))

            link_lbl = tk.Label(
                metin_kutu,
                text="Odayı İncele  →",
                font=FONTLAR["kalin"],
                bg=RENKLER["beyaz"],
                fg=RENKLER["portakal"],
                anchor="w",
                cursor="hand2",
            )
            link_lbl.pack(fill="x")

            # Karttaki herhangi bir yere tıklanınca o oda tipine filtrelenmiş müşteri ekranına gider.
            tum_parcalar = (kart, gorsel_etiketi, metin_kutu, baslik_lbl, fiyat_lbl, link_lbl)
            for parca in tum_parcalar:
                parca.bind("<Button-1>", lambda _e, t=tip: self._musteriye_git(sekme=0, oda_tipi=t))
                parca.bind(
                    "<Enter>",
                    lambda _e, k=kart, l=link_lbl: (
                        k.configure(highlightbackground=RENKLER["portakal"], highlightthickness=2),
                        l.configure(fg=RENKLER["deniz"]),
                    ),
                )
                parca.bind(
                    "<Leave>",
                    lambda _e, k=kart, l=link_lbl: (
                        k.configure(highlightbackground=RENKLER["gri_kenar"], highlightthickness=1),
                        l.configure(fg=RENKLER["portakal"]),
                    ),
                )

            self._oda_kart_bilgileri[tip] = (gorsel_etiketi, fiyat_lbl)

        self._oda_vitrinini_guncelle()

    def _oda_vitrinini_guncelle(self):
        """Oda vitrini fotoğraflarını ve sistemdeki güncel fiyat/kapasite bilgilerini doldurur."""
        for tip, (gorsel_lbl, fiyat_lbl) in self._oda_kart_bilgileri.items():
            # Oda tipine ait PNG fotoğrafı yükle ve self._oda_gorselleri içinde sakla
            yol = oda_gorsel_yolu(tip)
            if yol and yol.exists():
                try:
                    img = tk.PhotoImage(file=str(yol))
                    # Vitrin kartına şık sığması için gerekirse orantılı küçültürüz.
                    if img.width() > 260:
                        carpan = max(1, round(img.width() / 225))
                        img = img.subsample(carpan, carpan)
                    self._oda_gorselleri[tip] = img
                    gorsel_lbl.configure(image=img, text="", width=0, height=0)
                except tk.TclError:
                    gorsel_lbl.configure(text=tip, width=28, height=7, fg=RENKLER["deniz"], font=FONTLAR["kalin"])
            else:
                gorsel_lbl.configure(text=tip, width=28, height=7, fg=RENKLER["deniz"], font=FONTLAR["kalin"])

            # Fiyat ve kapasiteyi sabit yazmadan doğrudan OtelSistemi'nden okuyoruz (Kural 3).
            odalar = self.sistem.odalari_getir(tip)
            if odalar:
                en_dusuk = min(o.fiyat for o in odalar)
                max_kap = max(o.kapasite for o in odalar)
                fiyat_str = f"{en_dusuk:,.0f} TL".replace(",", ".")
                fiyat_lbl.configure(text=f"{max_kap} Kişiye kadar  ·  {fiyat_str} / gece")
            else:
                fiyat_lbl.configure(text="Mevcut oda bilgisi yok")

    # =========================================================================
    # BÖLÜM 3: OTEL İMKANLARI (havuz, plaj, restoran, spa ...)
    # =========================================================================
    def _otel_imkanlari_bolumu(self):
        """Otelin imkanlarını 4 sütunlu kart ızgarasında gösterir. Liste sistem.imkanlari_getir()'den gelir."""
        self.imkan_bolumu = tk.Frame(self.icerik, bg=RENKLER["kum"], pady=26, padx=24)
        self.imkan_bolumu.pack(fill="x")

        tk.Label(self.imkan_bolumu, text="OTEL İMKANLARI", font=FONTLAR["baslik"],
                 bg=RENKLER["kum"], fg=RENKLER["yazi"]).pack()
        tk.Label(self.imkan_bolumu, text="Konaklamanız boyunca yararlanabileceğiniz olanaklar",
                 font=FONTLAR["normal"], bg=RENKLER["kum"], fg=RENKLER["soluk_yazi"]).pack(pady=(3, 18))

        izgara = tk.Frame(self.imkan_bolumu, bg=RENKLER["kum"])
        izgara.pack()
        for sira, imkan in enumerate(self.sistem.imkanlari_getir()):
            kart = self._imkan_karti(izgara)
            kart.grid(row=sira // 4, column=sira % 4, padx=8, pady=8)
            self._imkan_kartini_doldur(kart, imkan)

    def _imkan_karti(self, ebeveyn):
        """Sabit boyutlu beyaz kart: tüm kartlar aynı büyüklükte dursun diye pack_propagate kapalı."""
        kart = tk.Frame(ebeveyn, bg=RENKLER["beyaz"], width=250, height=132,
                        highlightbackground=RENKLER["gri_kenar"], highlightthickness=1)
        kart.pack_propagate(False)
        return kart

    def _imkan_kartini_doldur(self, kart, imkan):
        ust = tk.Frame(kart, bg=RENKLER["beyaz"])
        ust.pack(fill="x", padx=14, pady=(12, 6))

        # Simge: yuvarlak pastel mavi daire içinde iki harflik kısaltma (emoji her bilgisayarda görünmeyebilir)
        simge = tk.Canvas(ust, width=40, height=40, bg=RENKLER["beyaz"], highlightthickness=0, bd=0)
        simge.create_oval(1, 1, 39, 39, fill=RENKLER["deniz_acik"], outline=RENKLER["gri_kenar"])
        simge.create_text(20, 20, text=imkan["kisaltma"], font=FONTLAR["kalin"], fill=RENKLER["deniz"])
        simge.pack(side="left")

        yazilar = tk.Frame(ust, bg=RENKLER["beyaz"])
        yazilar.pack(side="left", fill="x", expand=True, padx=(10, 0))
        tk.Label(yazilar, text=imkan["ad"], font=FONTLAR["kalin"], bg=RENKLER["beyaz"],
                 fg=RENKLER["yazi"], anchor="w").pack(fill="x")
        tk.Label(yazilar, text=imkan["saat"], font=FONTLAR["kucuk"], bg=RENKLER["beyaz"],
                 fg=RENKLER["soluk_yazi"], anchor="w").pack(fill="x")

        tk.Label(kart, text=imkan["aciklama"], font=FONTLAR["kucuk"], bg=RENKLER["beyaz"],
                 fg=RENKLER["soluk_yazi"], anchor="w", justify="left", wraplength=222).pack(fill="x", padx=14)

        ucretsiz = imkan["ucretsiz"]
        tk.Label(kart, text="ÜCRETSİZ" if ucretsiz else "ÜCRETLİ", font=FONTLAR["kucuk"],
                 bg=RENKLER["yesil_acik"] if ucretsiz else RENKLER["deniz_acik"],
                 fg=RENKLER["yesil"] if ucretsiz else RENKLER["deniz"], padx=8, pady=1
                 ).pack(side="bottom", anchor="w", padx=14, pady=(0, 10))

    def _imkanlara_kaydir(self):
        """Navbar'daki 'İmkanlar' bağlantısı: ana sayfayı imkanlar bölümüne kaydırır."""
        self.update_idletasks()
        toplam = max(self.icerik.winfo_height(), 1)
        self.ana_tuval.yview_moveto(self.imkan_bolumu.winfo_y() / toplam)

    # =========================================================================
    # BÖLÜM 4: OTEL HAKKINDA VE AVANTAJLAR ŞERİDİ
    # =========================================================================
    def _otel_bilgi_bolumu(self):
        """Ana sayfanın alt kısmını gerçek otel bilgileriyle dolduran sade 3 sütunlu alan."""
        bolum = tk.Frame(self.icerik, bg=RENKLER["kum"], pady=26, padx=32)
        bolum.pack(fill="x")

        sutunlar = tk.Frame(bolum, bg=RENKLER["kum"])
        sutunlar.pack()

        bilgiler = (
            (
                "ANTALYA SAHİL KONUMU",
                "Akdeniz esintili ferah mimari, 4 farklı oda kategorisinde toplam 12 özenle hazırlanmış butik oda.",
            ),
            (
                "7+ GECE %10 İNDİRİM",
                "Uzun tatil planlarınızda sistem tarafından otomatik hesaplanan özel konaklama indirimi.",
            ),
            (
                "KOLAY SORGULAMA VE İPTAL",
                "Rezervasyon numaranızla (ANT-100X) dilediğiniz an durum kontrolü ve tek tıkla güvenli iptal.",
            ),
        )

        for i, (baslik, aciklama) in enumerate(bilgiler):
            if i > 0:
                tk.Frame(sutunlar, bg=RENKLER["gri_kenar"], width=1).pack(side="left", fill="y", padx=18, pady=6)
            kutu = tk.Frame(sutunlar, bg=RENKLER["kum"], width=275)
            kutu.pack(side="left", anchor="n", padx=8)
            tk.Label(
                kutu,
                text=baslik,
                font=FONTLAR["kalin"],
                bg=RENKLER["kum"],
                fg=RENKLER["deniz"],
                anchor="w",
            ).pack(fill="x", pady=(0, 5))
            tk.Label(
                kutu,
                text=aciklama,
                font=FONTLAR["kucuk"],
                bg=RENKLER["kum"],
                fg=RENKLER["soluk_yazi"],
                anchor="w",
                justify="left",
                wraplength=265,
            ).pack(fill="x")

    # =========================================================================
    # BÖLÜM 5: KIVRIMLI DALGA ALT BİLGİ (FOOTER)
    # =========================================================================
    def _dalga_alt_bilgi(self):
        """Sayfanın en altında pikselsiz anti-alias pastel mavi dalga alt bilgi şeridi."""
        self.alt_dalga = tk.Canvas(self.icerik, height=74, bg=RENKLER["kum"], highlightthickness=0, bd=0)
        self.alt_dalga.pack(fill="x", pady=(8, 0))
        self.alt_dalga.bind("<Configure>", self._alt_dalgayi_ciz)

    def _alt_dalgayi_ciz(self, olay):
        w, h = olay.width, olay.height
        self.alt_dalga.delete("all")
        if self._alt_dalga_img is not None:
            self.alt_dalga.create_image(0, 0, anchor="nw", image=self._alt_dalga_img)
        else:
            self.alt_dalga.create_rectangle(0, 20, w, h, fill=RENKLER["kum_koyu"], outline="")
        self.alt_dalga.create_text(
            w // 2,
            h - 22,
            text=f"{OTEL_ADI}  ·  Antalya, Türkiye  ·  Bilgisayar Programlama 2 Projesi",
            font=FONTLAR["kucuk"],
            fill=RENKLER["deniz"],
        )

    # =========================================================================
    # SLAYT GÖSTERİSİ, SAYDAM -> OPAK OKLAR VE GRADUAL ÇERÇEVE RENGİ
    # =========================================================================
    def _gorsel_dosyalarini_bul(self):
        """gorseller/ klasöründeki otel slayt görsellerini bulur (oda_* ve dalga_* görselleri hariç)."""
        if not GORSEL_KLASORU.exists():
            return []
        dosyalar = [
            yol for yol in GORSEL_KLASORU.iterdir()
            if yol.is_file()
            and yol.suffix.lower() in (".png", ".gif")
            and not yol.stem.lower().startswith(("oda_", "dalga_"))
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
        """Yuvarlaksız, tek parça, normalde saydam (gray50), üstüne gelince tamamen opak olan sade oklar."""
        self.gorsel_tuval.delete("ok_katmani")
        if len(self.gorsel_kayitlari) < 2:
            return

        y = GORSEL_YUKSEKLIK // 2
        # Sol ok (<) poligonu: kalınlığı sabit, titreme yapmaz; sadece saydamlık değişir.
        self.gorsel_tuval.create_polygon(
            36, y - 18, 40, y - 14, 26, y, 40, y + 14, 36, y + 18, 18, y,
            fill="#FFFFFF",
            stipple="gray50",
            outline="",
            tags=("ok_katmani", "sol_ok"),
        )
        # Sağ ok (>) poligonu: sol okla birebir simetrik, normalde yarı saydam.
        rx = GORSEL_GENISLIK
        self.gorsel_tuval.create_polygon(
            rx - 36, y - 18, rx - 40, y - 14, rx - 26, y, rx - 40, y + 14, rx - 36, y + 18, rx - 18, y,
            fill="#FFFFFF",
            stipple="gray50",
            outline="",
            tags=("ok_katmani", "sag_ok"),
        )
        self.gorsel_tuval.tag_raise("ok_katmani")

    def _tuval_fare_hareket(self, olay):
        """Fare hangi yarıdaysa sadece o ok saydamlıktan tam opak hale geçer (şekli/boyutu değişmez)."""
        if len(self.gorsel_kayitlari) < 2:
            return
        if olay.x < GORSEL_GENISLIK / 2:
            self.gorsel_tuval.itemconfigure("sol_ok", stipple="")
            self.gorsel_tuval.itemconfigure("sag_ok", stipple="gray50")
        else:
            self.gorsel_tuval.itemconfigure("sag_ok", stipple="")
            self.gorsel_tuval.itemconfigure("sol_ok", stipple="gray50")

    def _tuval_fare_cikti(self, _olay=None):
        """Fare fotoğraf alanından çıkınca iki ok da tekrar yarı saydam haline döner."""
        if len(self.gorsel_kayitlari) < 2:
            return
        self.gorsel_tuval.itemconfigure("sol_ok", stipple="gray50")
        self.gorsel_tuval.itemconfigure("sag_ok", stipple="gray50")

    def _tuval_tiklandi(self, olay):
        """Fotoğraf ortadan ikiye bölünür: sol yarı önceki resme, sağ yarı sonraki resme geçer."""
        if len(self.gorsel_kayitlari) < 2:
            return
        toplam = len(self.gorsel_kayitlari)
        if olay.x < GORSEL_GENISLIK / 2:
            hedef = (self.aktif_gorsel_indeksi - 1) % toplam
            self._fotografa_gec(hedef, kayma_yonu=-1)
        else:
            hedef = (self.aktif_gorsel_indeksi + 1) % toplam
            self._fotografa_gec(hedef, kayma_yonu=1)

    def _gorselleri_yukle(self):
        """gorseller/ klasöründeki otel fotoğraflarını okur, baskın renklerini çıkarır ve slaytı başlatır."""
        dosyalar = self._gorsel_dosyalarini_bul()
        dosya_imzasi = tuple((y.name, y.stat().st_mtime_ns) for y in dosyalar)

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
                continue

        self.gorsel_tuval.delete("all")
        self._tuval_mevcut_id = None

        if not self.gorsel_kayitlari:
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

        ilk_img, ilk_rgb, _ = self.gorsel_kayitlari[0]
        self.gorsel = ilk_img
        self._tuval_mevcut_id = self.gorsel_tuval.create_image(
            GORSEL_GENISLIK // 2,
            GORSEL_YUKSEKLIK // 2,
            image=ilk_img,
        )
        self._ok_katmanini_ciz()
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
        for indeks, nokta in enumerate(self._nokta_etiketleri):
            renk = RENKLER["deniz"] if indeks == self.aktif_gorsel_indeksi else RENKLER["gri_kenar"]
            nokta.configure(fg=renk)

    def _slayt_animasyonlarini_durdur(self):
        for attr in ("_slayt_zamanlayici_id", "_slayt_animasyon_id", "_renk_animasyon_id"):
            zaman_id = getattr(self, attr, None)
            if zaman_id is not None:
                try:
                    self.after_cancel(zaman_id)
                except tk.TclError:
                    pass
                setattr(self, attr, None)

    def _slayt_zamanlayiciyi_baslat(self):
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
            return

        if self._slayt_zamanlayici_id is not None:
            try:
                self.after_cancel(self._slayt_zamanlayici_id)
            except tk.TclError:
                pass
            self._slayt_zamanlayici_id = None

        yeni_img, yeni_rgb, _ = self.gorsel_kayitlari[hedef_indeks]
        yon = (1 if hedef_indeks > self.aktif_gorsel_indeksi else -1) if kayma_yonu is None else kayma_yonu

        merkez_x = GORSEL_GENISLIK // 2
        merkez_y = GORSEL_YUKSEKLIK // 2
        eski_id = self._tuval_mevcut_id
        yeni_id = self.gorsel_tuval.create_image(merkez_x + yon * GORSEL_GENISLIK, merkez_y, image=yeni_img)

        self.gorsel_tuval.tag_raise("ok_katmani")
        self._cerceve_rengini_yumusak_gecir(yeni_rgb)

        toplam_adim = 30

        def adim_at(adim):
            oran = adim / toplam_adim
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
        toplam_adim = 42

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

    def yenile(self):
        """Ana ekrana her dönüldüğünde görselleri ve güncel oda fiyatlarını tazeler."""
        self._gorselleri_yukle()
        self._oda_vitrinini_guncelle()
        self._slayt_zamanlayiciyi_baslat()


class Uygulama(tk.Tk):
    """Tüm ekranları tek pencerede yöneten ve yönlü, yumuşak kaymalı sayfa değiştiren ana sınıf."""

    def __init__(self, sistem):
        super().__init__()
        stil_uygula(self)
        self.title(OTEL_ADI)
        self.minsize(950, 620)
        self._pencereyi_ortala(1120, 720)
        self.configure(bg=RENKLER["kum"])
        self.sistem = sistem
        self.sayfalar = {}
        self.aktif_sayfa_adi = None
        self.yonetici_oturumu = False       # yönetici girişi yapılınca True, çıkışta/zaman aşımında False
        self._gecis_animasyon_id = None

    def _pencereyi_ortala(self, genislik, yukseklik):
        ekran_g = self.winfo_screenwidth()
        ekran_y = self.winfo_screenheight()
        x = max(0, (ekran_g - genislik) // 2)
        y = max(0, (ekran_y - yukseklik) // 2)
        self.geometry(f"{genislik}x{yukseklik}+{x}+{y}")

    def sayfa_ekle(self, ad, sinif):
        sayfa = sinif(self, self.sistem)
        sayfa.place(relx=0, rely=0, relwidth=1, relheight=1)
        self.sayfalar[ad] = sayfa

    def _kayma_animasyonunu_bitir(self):
        if self._gecis_animasyon_id is not None:
            try:
                self.after_cancel(self._gecis_animasyon_id)
            except tk.TclError:
                pass
            self._gecis_animasyon_id = None
        for sayfa in self.sayfalar.values():
            sayfa.place(relx=0, rely=0, relwidth=1, relheight=1)

    def goster(self, ad, yon=None):
        """Sayfayı yeniler ve buton yönüne göre yumuşak, akıcı bir kayma animasyonuyla açar."""
        self._kayma_animasyonunu_bitir()

        yeni_sayfa = self.sayfalar[ad]
        eski_ad = self.aktif_sayfa_adi
        eski_sayfa = self.sayfalar.get(eski_ad) if eski_ad else None
        self.aktif_sayfa_adi = ad

        try:
            yeni_sayfa.yenile()
        except Exception as e:
            hata_goster(e)

        if eski_sayfa is None or eski_sayfa is yeni_sayfa:
            yeni_sayfa.place(relx=0, rely=0, relwidth=1, relheight=1)
            yeni_sayfa.tkraise()
            return

        if yon is None:
            yon = "sag" if ad in ("ana", "admin_giris") else "sol"

        isaret = 1 if yon == "sag" else -1
        mesafe_yeni = 0.28
        mesafe_eski = 0.14
        toplam_adim = 24

        yeni_sayfa.place(relx=isaret * mesafe_yeni, rely=0, relwidth=1, relheight=1)
        yeni_sayfa.tkraise()

        def kaydir(adim):
            oran = adim / toplam_adim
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
