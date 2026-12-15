# Müşterilerin odaları incelediği, uygun oda aradığı, rezervasyon yaptığı,
# rezervasyonunu sorguladığı ve iptal ettiği pürüzsüz dalga panelli modern ekran (MusteriPaneli).
import calendar                        # Doluluk takviminde ayın gün sayısı ve ilk günü için
from datetime import date, timedelta   # Varsayılan giriş (yarın) ve çıkış (+3 gün) tarihlerini üretmek için
import tkinter as tk                   # Standart Tkinter arayüz bileşenleri
from tkinter import filedialog, messagebox, ttk  # Fiş kaydetme, onay/iptal pencereleri, tablo + kaydırma

from arayuz_ana import BasePanel       # Ortak panel sınıfı
from hatalar import OtelHatasi         # Yorum formunda sadece kendi hatalarımızı yakalamak için
from modeller import ODA_TIPLERI, YORUM_EN_UZUN, YORUM_TURLERI, Rezervasyon, tarih_yaz
from sistem import BIRIM_YAZILARI, EKSTRA_HIZMETLER, EN_ILERI_GUN, SEZON_ZAMMI  # Ekstra hizmet listesi ve sezon zammı
from stil import (                     # Merkezi pastel tema, satır içi hata kartı ve modern bileşenler
    FONTLAR,
    OTEL_ADI,
    RENKLER,
    InlineHataKarti,
    ModernGiris,
    ModernSayac,
    ModernSecici,
    dalga_gorsel_yolu,
    oda_gorsel_yolu,
)

# Her oda tipi için sağdaki kıvrımlı önizleme alanında gösterilecek kısa otel tanıtım metinleri
ODA_ACIKLAMALARI = {
    "Tek Kişilik": "Yalnız seyahat eden misafirler için ferah, aydınlık ve huzurlu Akdeniz odası.",
    "Çift Kişilik": "Geniş çift kişilik yatak ve balkonlu modern tasarım ile konforlu konaklama.",
    "Aile Odası": "Aileler için geniş yaşam alanı, rahat oturma köşesi ve yüksek kapasite.",
    "Suit": "Panoramik deniz manzaralı teras, lüks salon ve üst düzey otel deneyimi.",
}


AY_ADLARI = ("Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran", "Temmuz", "Ağustos", "Eylül", "Ekim",
             "Kasım", "Aralık")
GUN_KISALTMALARI = ("Pzt", "Sal", "Çar", "Per", "Cum", "Cmt", "Paz")


class TakvimPenceresi(tk.Toplevel):
    """Seçilen odanın aylık doluluk takvimi. Dolu geceler kırmızı görünür. Takvimden giriş ve çıkış
    günü seçilirse tarihler rezervasyon formuna aktarılır."""

    def __init__(self, panel, oda):
        super().__init__(panel)
        self.panel = panel                  # MusteriPaneli: sistem ve form alanları için
        self.oda = oda
        bugun = date.today()
        self.yil, self.ay = bugun.year, bugun.month
        self.secim_giris = None
        self.secim_cikis = None

        self.title(f"Oda {oda.oda_no} - Doluluk Takvimi")
        self.configure(bg=RENKLER["beyaz"])
        self.resizable(False, False)
        self.transient(panel.uygulama)
        self.grab_set()

        govde = tk.Frame(self, bg=RENKLER["beyaz"], padx=22, pady=16)
        govde.pack()
        tk.Label(govde, text=f"Oda {oda.oda_no}  ·  {oda.tip}", font=FONTLAR["alt_baslik"],
                 bg=RENKLER["beyaz"], fg=RENKLER["yazi"]).pack(anchor="w")
        tk.Label(govde, text="Kırmızı günler dolu. Giriş gününe, sonra çıkış gününe tıklayın.",
                 font=FONTLAR["kucuk"], bg=RENKLER["beyaz"], fg=RENKLER["soluk_yazi"]).pack(anchor="w", pady=(0, 8))

        gezinme = tk.Frame(govde, bg=RENKLER["beyaz"])
        gezinme.pack(fill="x", pady=(0, 6))
        self.geri_btn = panel.buton(gezinme, "‹", lambda: self.ay_degistir(-1), renk=RENKLER["deniz"])
        self.geri_btn.pack(side="left")
        panel.buton(gezinme, "›", lambda: self.ay_degistir(1), renk=RENKLER["deniz"]).pack(side="right")
        self.ay_etiketi = tk.Label(gezinme, text="", font=FONTLAR["alt_baslik"], bg=RENKLER["beyaz"],
                                   fg=RENKLER["deniz"])
        self.ay_etiketi.pack(side="left", expand=True)

        self.izgara = tk.Frame(govde, bg=RENKLER["beyaz"])
        self.izgara.pack()

        aciklama = tk.Frame(govde, bg=RENKLER["beyaz"])
        aciklama.pack(fill="x", pady=(10, 0))
        for yazi, arka, on in (("Boş", RENKLER["beyaz"], RENKLER["yazi"]),
                               ("Dolu", RENKLER["kirmizi_acik"], RENKLER["kirmizi"]),
                               ("Seçim", RENKLER["portakal"], RENKLER["beyaz"]),
                               ("Geçmiş", RENKLER["gri_acik"], RENKLER["soluk_yazi"])):
            tk.Label(aciklama, text=f" {yazi} ", font=FONTLAR["kucuk"], bg=arka, fg=on, padx=6,
                     highlightthickness=1, highlightbackground=RENKLER["gri_kenar"]).pack(side="left", padx=(0, 8))

        self.secim_etiketi = tk.Label(govde, text="", font=FONTLAR["kalin"], bg=RENKLER["beyaz"],
                                      fg=RENKLER["yazi"], anchor="w", justify="left")
        self.secim_etiketi.pack(fill="x", pady=(10, 4))
        alt = tk.Frame(govde, bg=RENKLER["beyaz"])
        alt.pack(fill="x")
        self.aktar_btn = panel.buton(alt, "BU TARİHLERLE DEVAM ET  →", self.tarihleri_aktar)
        self.aktar_btn.pack(side="right")
        panel.buton(alt, "KAPAT", self.destroy, renk=RENKLER["soluk_yazi"],
                    hover_renk=RENKLER["yazi"]).pack(side="right", padx=8)
        self.ciz()
        self.update_idletasks()                 # ana pencerenin ortasında açılsın
        ana = panel.uygulama
        self.geometry(f"+{ana.winfo_rootx() + max(0, (ana.winfo_width() - self.winfo_width()) // 2)}"
                      f"+{ana.winfo_rooty() + max(0, (ana.winfo_height() - self.winfo_height()) // 2)}")

    def ay_degistir(self, fark):
        ay = self.ay + fark
        yil = self.yil + (ay - 1) // 12
        ay = (ay - 1) % 12 + 1
        bugun = date.today()
        son = bugun + timedelta(days=EN_ILERI_GUN)
        if (yil, ay) < (bugun.year, bugun.month) or (yil, ay) > (son.year, son.month):
            return                                      # geçmiş aylara ve 1 yıldan ileriye gidilmez
        self.yil, self.ay = yil, ay
        self.ciz()

    def ciz(self):
        """Ayın günlerini 7 sütunlu ızgaraya dizer; her günün rengi OtelSistemi.oda_takvimi'nden gelir."""
        for parca in self.izgara.winfo_children():
            parca.destroy()
        self.ay_etiketi.configure(text=f"{AY_ADLARI[self.ay - 1]} {self.yil}")
        bugun = date.today()
        self.geri_btn.configure(state="disabled" if (self.yil, self.ay) == (bugun.year, bugun.month) else "normal")
        for sutun, ad in enumerate(GUN_KISALTMALARI):
            tk.Label(self.izgara, text=ad, font=FONTLAR["kalin"], bg=RENKLER["beyaz"], fg=RENKLER["soluk_yazi"],
                     width=5).grid(row=0, column=sutun, pady=(0, 4))
        takvim = self.panel.sistem.oda_takvimi(self.oda.oda_no, self.yil, self.ay)
        ilk_gun_sutunu = calendar.monthrange(self.yil, self.ay)[0]       # 0 = Pazartesi
        for gun, durum in takvim.items():
            tarih = date(self.yil, self.ay, gun)
            secili = self.secim_giris and (tarih == self.secim_giris or
                                           (self.secim_cikis and self.secim_giris <= tarih <= self.secim_cikis))
            if secili:
                arka, on = RENKLER["portakal"], RENKLER["beyaz"]
            elif durum == "dolu":
                arka, on = RENKLER["kirmizi_acik"], RENKLER["kirmizi"]
            elif durum == "gecmis":
                arka, on = RENKLER["gri_acik"], RENKLER["soluk_yazi"]
            else:
                arka, on = RENKLER["beyaz"], RENKLER["yazi"]
            hucre = tk.Label(self.izgara, text=str(gun), width=5, height=2, bg=arka, fg=on,
                             font=FONTLAR["kalin"] if tarih == bugun else FONTLAR["normal"],
                             highlightthickness=2 if tarih == bugun else 1,
                             highlightbackground=RENKLER["deniz"] if tarih == bugun else RENKLER["gri_kenar"],
                             cursor="arrow" if durum == "gecmis" else "hand2")
            sira = (ilk_gun_sutunu + gun - 1) // 7 + 1
            hucre.grid(row=sira, column=(ilk_gun_sutunu + gun - 1) % 7, padx=1, pady=1)
            if durum != "gecmis":
                hucre.bind("<Button-1>", lambda _e, t=tarih, d=durum: self.gun_tiklandi(t, d))
        self._secim_yazisini_guncelle()

    def gun_tiklandi(self, tarih, durum):
        """İlk tık giriş günü (boş olmalı), ikinci tık çıkış günü. Aradaki geceler boş olmalı."""
        if self.secim_giris is None or self.secim_cikis is not None or tarih <= self.secim_giris:
            if durum == "dolu":
                self._secim_yazisini_guncelle("Bu gece dolu, giriş günü olarak seçilemez.")
                return
            self.secim_giris, self.secim_cikis = tarih, None
        elif not self.panel.sistem.oda_musait_mi(self.oda.oda_no, self.secim_giris, tarih):
            self._secim_yazisini_guncelle("Seçtiğiniz aralıkta dolu gece var. Başka bir çıkış günü seçin.")
            return
        else:
            self.secim_cikis = tarih
        self.ciz()

    def _secim_yazisini_guncelle(self, hata=""):
        if hata:
            self.secim_etiketi.configure(text=hata, fg=RENKLER["kirmizi"])
        elif self.secim_giris and self.secim_cikis:
            gece = (self.secim_cikis - self.secim_giris).days
            self.secim_etiketi.configure(text=f"Giriş {tarih_yaz(self.secim_giris)}  ·  Çıkış "
                                              f"{tarih_yaz(self.secim_cikis)}  ·  {gece} gece", fg=RENKLER["yesil"])
        elif self.secim_giris:
            self.secim_etiketi.configure(text=f"Giriş {tarih_yaz(self.secim_giris)}  ·  şimdi çıkış gününe tıklayın",
                                         fg=RENKLER["yazi"])
        else:
            self.secim_etiketi.configure(text="Henüz tarih seçilmedi.", fg=RENKLER["soluk_yazi"])
        self.aktar_btn.configure(state="normal" if self.secim_giris and self.secim_cikis else "disabled")

    def tarihleri_aktar(self):
        if not (self.secim_giris and self.secim_cikis):
            return
        giris, cikis = tarih_yaz(self.secim_giris), tarih_yaz(self.secim_cikis)
        for kutu, deger in ((self.panel.giris, giris), (self.panel.cikis, cikis),
                            (self.panel.rez_giris, giris), (self.panel.rez_cikis, cikis)):
            kutu.delete(0, "end")
            kutu.insert(0, deger)
        self.destroy()
        self.panel._sekme_sec(1)
        self.panel._ucret_onizleme_guncelle()


class MusteriPaneli(BasePanel):
    """Pürüzsüz dalga başlıklı, belirgin büyük sekmeli ve kıvrımlı mavi vitrin panelli müşteri arayüzü."""

    SORGU_IPUCU = "ANT-1001"

    def __init__(self, uygulama, sistem):
        super().__init__(uygulama, sistem)

        self.secili_oda_no = None
        self.sorgulanan_rez_no = None
        self._sekme_butonlari = []
        self._sekme_cizgileri = []
        self._sekme_cerceveleri = []
        self._aktif_sekme = 0
        # Oda ve dalga PNG görsellerini Python bellekten silmesin diye self üzerinde saklıyoruz.
        self._oda_foto_onbellegi = {}
        self._yan_dalga_sol = self._dalga_yukle("dalga_yan_kart.png")
        self._yan_dalga_sag = self._dalga_yukle("dalga_sag_kart.png")

        # Üstte pikselsiz anti-alias dalga PNG'li modern başlık çubuğu
        self.ust_bar("MÜŞTERİ PANELİ", alt_yazi="Oda arama, anında rezervasyon ve kolay sorgulama")

        # Büyük ve belirgin sekme çubuğu (ODALAR VE ARAMA | REZERVASYON YAP | REZERVASYONUM | GÖRÜŞ VE ÖNERİ)
        self._sekme_cubugu_kur()

        # Sekme sayfalarını tutan ferah beyaz içerik alanı (yan dalgalar ekran kenarına tam yaslansın diye padx=0)
        self.sekme_icerik_alani = tk.Frame(self, bg=RENKLER["kum"])
        self.sekme_icerik_alani.pack(fill="both", expand=True, padx=0, pady=(6, 0))

        self._odalar_sekmesi()
        self._rezervasyon_sekmesi()
        self._sorgu_sekmesi()
        self._gorus_sekmesi()

        self._sekme_sec(0)

    def _dalga_yukle(self, dosya_adi):
        yol = dalga_gorsel_yolu(dosya_adi)
        if not yol.exists():
            return None
        try:
            return tk.PhotoImage(file=str(yol))
        except tk.TclError:
            return None

    def _oda_fotografi_getir(self, oda_tipi):
        """İstenen oda tipine ait PNG fotoğrafını önbellekten döndürür (yoksa None)."""
        if oda_tipi in self._oda_foto_onbellegi:
            return self._oda_foto_onbellegi[oda_tipi]
        yol = oda_gorsel_yolu(oda_tipi)
        if not yol or not yol.exists():
            return None
        try:
            img = tk.PhotoImage(file=str(yol))
            self._oda_foto_onbellegi[oda_tipi] = img
            return img
        except tk.TclError:
            return None

    # =========================================================================
    # BÜYÜK VE BELİRGİN MODERN SEKME ÇUBUĞU
    # =========================================================================
    def _sekme_cubugu_kur(self):
        """Sayfa adlarını büyük, belirgin ve aktif vurgulu şekilde gösteren sekme menüsünü kurar."""
        bar_kapsayici = tk.Frame(self, bg=RENKLER["kum"])
        bar_kapsayici.pack(fill="x", padx=22, pady=(2, 0))

        sekme_satiri = tk.Frame(bar_kapsayici, bg=RENKLER["kum"])
        sekme_satiri.pack(fill="x")

        sekme_adlari = ("ODALAR VE ARAMA", "REZERVASYON YAP", "REZERVASYONUM", "GÖRÜŞ VE ÖNERİ")
        for indeks, baslik in enumerate(sekme_adlari):
            kutu = tk.Frame(sekme_satiri, bg=RENKLER["kum"], cursor="hand2")
            kutu.pack(side="left", padx=(0, 10))

            etiket = tk.Label(
                kutu,
                text=baslik,
                font=FONTLAR["sekme"],  # 12 pt kalın Century Gothic: büyük ve net okunur
                bg=RENKLER["kum"],
                fg=RENKLER["deniz"],
                padx=24,
                pady=11,
                cursor="hand2",
            )
            etiket.pack()

            # Aktif sekmenin altında 4 piksel kalınlığında belirgin deniz mavisi vurgu çizgisi
            alt_cizgi = tk.Frame(kutu, bg=RENKLER["kum"], height=4)
            alt_cizgi.pack(fill="x")

            for parca in (kutu, etiket):
                parca.bind("<Button-1>", lambda _e, i=indeks: self._sekme_sec(i))
                parca.bind("<Enter>", lambda _e, i=indeks: self._sekme_hover(i, True))
                parca.bind("<Leave>", lambda _e, i=indeks: self._sekme_hover(i, False))

            self._sekme_butonlari.append((kutu, etiket))
            self._sekme_cizgileri.append(alt_cizgi)

        tk.Frame(bar_kapsayici, bg=RENKLER["gri_kenar"], height=1).pack(fill="x")

    def _sekme_hover(self, indeks, uzerinde_mi):
        if indeks == self._aktif_sekme:
            return
        kutu, etiket = self._sekme_butonlari[indeks]
        arka = RENKLER["gri_acik"] if uzerinde_mi else RENKLER["kum"]
        yazi = RENKLER["yazi"] if uzerinde_mi else RENKLER["deniz"]
        kutu.configure(bg=arka)
        etiket.configure(bg=arka, fg=yazi)

    def _sekme_sec(self, indeks):
        """Aktif sekmeyi belirgin pastel-mavi arka plan, siyah yazı ve kalın alt çizgiyle vurgular."""
        self._aktif_sekme = indeks
        for i, ((kutu, etiket), cizgi) in enumerate(zip(self._sekme_butonlari, self._sekme_cizgileri)):
            if i == indeks:
                kutu.configure(bg="#E3F0FC")
                etiket.configure(bg="#E3F0FC", fg=RENKLER["yazi"])
                cizgi.configure(bg=RENKLER["deniz"])
            else:
                kutu.configure(bg=RENKLER["kum"])
                etiket.configure(bg=RENKLER["kum"], fg=RENKLER["deniz"])
                cizgi.configure(bg=RENKLER["kum"])

        if 0 <= indeks < len(self._sekme_cerceveleri):
            self._sekme_cerceveleri[indeks].tkraise()

    def _yeni_sekme_cercevesi(self):
        cerceve = tk.Frame(self.sekme_icerik_alani, bg=RENKLER["kum"])
        cerceve.place(relx=0, rely=0, relwidth=1, relheight=1)
        self._sekme_cerceveleri.append(cerceve)
        return cerceve

    # =========================================================================
    # SEKME 1: ODALAR VE ARAMA (Solda Tablo + Sağda Kıvrımlı Mavi Oda Vitrini)
    # =========================================================================
    def _odalar_sekmesi(self):
        """İlk sekme: ferah arama şeridi, satır içi hata kartı, tablo ve sağda kıvrımlı oda önizleme paneli."""
        sekme = self._yeni_sekme_cercevesi()

        arama_seridi = tk.Frame(sekme, bg=RENKLER["kart"], padx=16, pady=12)
        arama_seridi.pack(fill="x", padx=22, pady=(4, 6))

        form = tk.Frame(arama_seridi, bg=RENKLER["kart"])
        form.pack(fill="x")

        self.giris = self.etiketli_kutu(form, "Giriş (GG.AA.YYYY)", 0)
        self.cikis = self.etiketli_kutu(form, "Çıkış (GG.AA.YYYY)", 1)
        self._varsayilan_tarihleri_yaz()

        self.giris.bind("<Return>", lambda _e: self.ara())
        self.cikis.bind("<Return>", lambda _e: self.ara())

        tk.Label(form, text="Kişi Sayısı", bg=RENKLER["kart"], fg=RENKLER["yazi"], font=FONTLAR["kalin"]).grid(
            row=0, column=2, padx=10, sticky="w"
        )
        self.kisi = ModernSayac(form, min_deger=1, max_deger=6, baslangic=2)
        self.kisi.grid(row=1, column=2, padx=10, pady=4, sticky="w")

        tk.Label(form, text="Oda Tipi", bg=RENKLER["kart"], fg=RENKLER["yazi"], font=FONTLAR["kalin"]).grid(
            row=0, column=3, padx=10, sticky="w"
        )
        self.tip = ModernSecici(
            form,
            ("Tümü",) + ODA_TIPLERI,
            genislik=14,
            degisince=self._tip_secimi_degisti,
        )
        self.tip.grid(row=1, column=3, padx=10, pady=4, sticky="w")

        self.buton(
            form,
            "UYGUN ODA ARA",
            self.ara,
            renk=RENKLER["portakal"],
            hover_renk=RENKLER["portakal_koyu"],
        ).grid(row=1, column=4, padx=(14, 6), pady=4)

        self.buton(
            form,
            "TÜMÜNÜ GÖSTER",
            self.tumunu_goster,
            renk=RENKLER["deniz"],
            hover_renk=RENKLER["deniz_koyu"],
        ).grid(row=1, column=5, padx=6, pady=4)

        self.arama_hata = InlineHataKarti(sekme)

        # --- Ana İçerik: Solda oda tablosu, sağda AdminGiris tarzı kıvrımlı mavi fotoğraf vitrini ---
        icerik = tk.Frame(sekme, bg=RENKLER["kum"])
        icerik.pack(fill="both", expand=True, pady=(4, 2))

        tablo_alan = tk.Frame(icerik, bg=RENKLER["kum"])
        tablo_alan.pack(side="left", fill="both", expand=True, padx=(22, 10))

        kolonlar = ("no", "tip", "kapasite", "fiyat")
        self.tablo = ttk.Treeview(tablo_alan, columns=kolonlar, show="headings", height=10)
        basliklar = ("ODA NO", "ODA TİPİ", "KAPASİTE", "GECELİK FİYAT")
        genislikler = (90, 190, 115, 140)
        for kolon, baslik, genislik in zip(kolonlar, basliklar, genislikler):
            self.tablo.heading(kolon, text=baslik)
            self.tablo.column(kolon, anchor="center", width=genislik)

        self.tablo.tag_configure("acik", background=RENKLER["beyaz"])
        self.tablo.tag_configure("koyu", background=RENKLER["gri_acik"])

        self.tablo.bind("<<TreeviewSelect>>", self._oda_secildi)
        self.tablo.bind("<Double-1>", lambda _e: self._rezervasyona_gec())

        kaydirma = ttk.Scrollbar(tablo_alan, orient="vertical", command=self.tablo.yview)
        self.tablo.configure(yscrollcommand=kaydirma.set)
        self.tablo.pack(side="left", fill="both", expand=True)
        kaydirma.pack(side="right", fill="y")

        # Sağda ekranın sağ kenarına tam yaslanan, üstten ve alttan yumuşak kıvrımlı mavi vitrin
        self.liste_tuval = tk.Canvas(icerik, width=330, bg=RENKLER["kum"], highlightthickness=0, bd=0)
        self.liste_tuval.pack(side="right", fill="y")

        self.liste_gecis_btn = self.buton(
            self.liste_tuval,
            "BU ODAYI SEÇ VE İLERLE  →",
            self._rezervasyona_gec,
            renk=RENKLER["portakal"],
            hover_renk=RENKLER["portakal_koyu"],
        )
        self.liste_gecis_btn.configure(padx=14, pady=9)
        self.takvim_btn = self.buton(self.liste_tuval, "DOLULUK TAKVİMİ", self.takvim_goster,
                                     renk=RENKLER["deniz"], hover_renk=RENKLER["deniz_koyu"])
        self.takvim_btn.configure(padx=14, pady=7)
        self._liste_onizleme_veri = ("Suit", "Suit", "", ODA_ACIKLAMALARI["Suit"])
        self.liste_tuval.bind("<Configure>", lambda _e: self._liste_onizleme_ciz())

        self.bilgi_etiketi = tk.Label(
            sekme,
            text="",
            bg=RENKLER["kum"],
            fg=RENKLER["soluk_yazi"],
            font=FONTLAR["kucuk"],
            anchor="w",
        )
        self.bilgi_etiketi.pack(fill="x", padx=22, pady=(2, 8))

        self._oda_onizleme_panelini_guncelle("Suit", None)

    def _liste_onizleme_ciz(self):
        """Sağ kenara sıfır boşlukla yaslanan, üstten ve alttan kesintisiz kıvrımlı oda önizleme paneli."""
        w = max(self.liste_tuval.winfo_width(), 330)
        h = max(self.liste_tuval.winfo_height(), 465)
        self.liste_tuval.delete("all")

        top_y = 0
        if self._yan_dalga_sag is not None:
            img_h = self._yan_dalga_sag.height()
            top_y = max(0, (h - img_h) // 2)
            self.liste_tuval.create_image(w, top_y, anchor="ne", image=self._yan_dalga_sag)
        else:
            self.liste_tuval.create_rectangle(36, 0, w, h, fill=RENKLER["deniz"], outline="")

        oda_tipi, baslik, alt_bilgi, aciklama = self._liste_onizleme_veri
        cx = int(w * 0.58)
        foto_y = top_y + 118

        img = self._oda_fotografi_getir(oda_tipi)
        if img is not None:
            gw, gh = img.width(), img.height()
            self.liste_tuval.create_rectangle(
                cx - gw // 2 - 5, foto_y - gh // 2 - 5,
                cx + gw // 2 + 5, foto_y + gh // 2 + 5,
                fill="#FFFFFF",
                outline="",
            )
            self.liste_tuval.create_image(cx, foto_y, image=img)
            y = foto_y + gh // 2 + 24
        else:
            y = top_y + 120

        self.liste_tuval.create_text(cx, y, text=baslik, font=FONTLAR["alt_baslik"], fill="#FFFFFF")
        self.liste_tuval.create_text(cx, y + 24, text=alt_bilgi, font=FONTLAR["kalin"], fill="#CFE6FA")
        self.liste_tuval.create_text(
            cx,
            y + 62,
            text=aciklama,
            font=FONTLAR["kucuk"],
            fill="#E7F2FB",
            width=220,
            justify="center",
        )
        self.liste_tuval.create_window(cx, y + 116, window=self.liste_gecis_btn)
        self.liste_tuval.create_window(cx, y + 160, window=self.takvim_btn)

    def _tip_secimi_degisti(self, secilen_tip):
        self.arama_hata.gizle()
        if secilen_tip in ODA_TIPLERI:
            self._oda_onizleme_panelini_guncelle(secilen_tip, None)
        else:
            self._oda_onizleme_panelini_guncelle("Suit", None)

    def _oda_onizleme_panelini_guncelle(self, oda_tipi, oda=None):
        if oda is not None:
            baslik = f"Oda {oda.oda_no}  ·  {oda.tip}"
            alt = f"{oda.kapasite} Kişilik  ·  {self._para_yaz(oda.fiyat)} / gece"
        else:
            odalar = self.sistem.odalari_getir(oda_tipi)
            baslik = oda_tipi
            if odalar:
                fiyat = min(o.fiyat for o in odalar)
                kap = max(o.kapasite for o in odalar)
                alt = f"{kap} Kişiye kadar  ·  {self._para_yaz(fiyat)} / gece"
            else:
                alt = ""

        self._liste_onizleme_veri = (oda_tipi, baslik, alt, ODA_ACIKLAMALARI.get(oda_tipi, ""))
        self._liste_onizleme_ciz()

    def oda_tipi_ile_filtrele(self, oda_tipi):
        degerler = ("Tümü",) + ODA_TIPLERI
        if oda_tipi in degerler:
            self.tip.current(degerler.index(oda_tipi))
            self.giris.delete(0, "end")
            self.cikis.delete(0, "end")
            self._oda_onizleme_panelini_guncelle(oda_tipi, None)
            self.ara()

    # =========================================================================
    # SEKME 2: REZERVASYON YAP (Solda AdminGiris Tarzı Kıvrımlı Seçilen Oda Paneli)
    # =========================================================================
    def _rezervasyon_sekmesi(self):
        """İkinci sekme: solda pürüzsüz S-kıvrımlı mavi Seçilen Oda paneli, sağda ferah form."""
        sekme = self._yeni_sekme_cercevesi()

        govde = tk.Frame(sekme, bg=RENKLER["kum"])
        govde.pack(fill="both", expand=True, pady=(4, 2))

        # --- SOL TARAF: Sol ekran kenarına tam yaslanan, üstten ve alttan kesintisiz S-kıvrımlı panel ---
        self.rez_sol_tuval = tk.Canvas(govde, width=345, bg=RENKLER["kum"], highlightthickness=0, bd=0)
        self.rez_sol_tuval.pack(side="left", fill="y", padx=(0, 18))
        self._rez_kart_veri = {
            "oda_no": "-",
            "tip": "-",
            "kapasite": "-",
            "fiyat": "-",
            "durum": "Odalar ve Arama sekmesinden bir oda seçin.",
            "foto_tip": "Çift Kişilik",
        }
        self.rez_sol_tuval.bind("<Configure>", lambda _e: self._rez_sol_paneli_ciz())

        # --- SAĞ TARAF: Kutusuz, Ferah Web Formu ---
        sag_alan = tk.Frame(govde, bg=RENKLER["kum"], padx=8, pady=12)
        sag_alan.pack(side="left", fill="both", expand=True, padx=(0, 22))

        tk.Label(
            sag_alan,
            text="MİSAFİR VE KONAKLAMA BİLGİLERİ",
            font=FONTLAR["alt_baslik"],
            bg=RENKLER["kum"],
            fg=RENKLER["yazi"],
        ).pack(anchor="w", pady=(0, 12))

        form_kutu = tk.Frame(sag_alan, bg=RENKLER["kum"])
        form_kutu.pack(fill="x")

        self.ad = self._form_satiri(form_kutu, "Ad", 0, 0)
        self.soyad = self._form_satiri(form_kutu, "Soyad", 0, 2)
        self.telefon = self._form_satiri(form_kutu, "Telefon (05...)", 1, 0)

        tk.Label(form_kutu, text="Kişi Sayısı", bg=RENKLER["kum"], fg=RENKLER["yazi"], font=FONTLAR["kalin"]).grid(
            row=1, column=2, padx=(18, 8), pady=8, sticky="w"
        )
        self.rez_kisi = ModernSayac(form_kutu, min_deger=1, max_deger=6, baslangic=2,
                                    degisince=self._ucret_onizleme_guncelle)
        self.rez_kisi.grid(row=1, column=3, padx=6, pady=8, sticky="w")

        self.rez_giris = self._form_satiri(form_kutu, "Giriş (GG.AA.YYYY)", 2, 0)
        self.rez_cikis = self._form_satiri(form_kutu, "Çıkış (GG.AA.YYYY)", 2, 2)

        # Ekstra hizmetler: seçilince ücret önizlemesine anında eklenir
        tk.Label(form_kutu, text="Ekstra Hizmetler", bg=RENKLER["kum"], fg=RENKLER["yazi"],
                 font=FONTLAR["kalin"]).grid(row=3, column=0, pady=8, sticky="nw")
        ekstra_kutu = tk.Frame(form_kutu, bg=RENKLER["kum"])
        ekstra_kutu.grid(row=3, column=1, columnspan=3, padx=6, pady=4, sticky="w")
        self.ekstra_secimleri = {}
        for kod, hizmet in EKSTRA_HIZMETLER.items():
            secim = tk.BooleanVar(value=False)
            tk.Checkbutton(ekstra_kutu, variable=secim, command=self._ucret_onizleme_guncelle,
                           text=f"{hizmet['ad']} ({self._para_yaz(hizmet['fiyat'])} / {BIRIM_YAZILARI[hizmet['birim']]})",
                           font=FONTLAR["normal"], bg=RENKLER["kum"], activebackground=RENKLER["kum"],
                           fg=RENKLER["yazi"], selectcolor=RENKLER["beyaz"], highlightthickness=0, bd=0,
                           cursor="hand2").pack(anchor="w", pady=1)
            self.ekstra_secimleri[kod] = secim

        self.rez_giris.bind("<KeyRelease>", self._ucret_onizleme_guncelle)
        self.rez_cikis.bind("<KeyRelease>", self._ucret_onizleme_guncelle)
        self.rez_giris.bind("<FocusOut>", self._ucret_onizleme_guncelle)
        self.rez_cikis.bind("<FocusOut>", self._ucret_onizleme_guncelle)

        # Canlı ücret önizleme şeridi
        onizleme_wrap = tk.Frame(sag_alan, bg=RENKLER["deniz_acik"])
        onizleme_wrap.pack(fill="x", pady=(14, 10))
        tk.Frame(onizleme_wrap, bg=RENKLER["portakal"], width=4).pack(side="left", fill="y")

        onizleme_ic = tk.Frame(onizleme_wrap, bg=RENKLER["deniz_acik"], padx=16, pady=12)
        onizleme_ic.pack(side="left", fill="both", expand=True)

        tk.Label(
            onizleme_ic,
            text="CANLI ÜCRET ÖNİZLEMESİ",
            bg=RENKLER["deniz_acik"],
            fg=RENKLER["soluk_yazi"],
            font=FONTLAR["kucuk"],
        ).pack(anchor="w")

        self.onizleme_etiketi = tk.Label(
            onizleme_ic,
            text="Ücreti görmek için oda seçip geçerli tarih girin.",
            bg=RENKLER["deniz_acik"],
            fg=RENKLER["deniz"],
            font=FONTLAR["alt_baslik"],
            anchor="w",
            justify="left",
        )
        self.onizleme_etiketi.pack(fill="x", pady=(3, 0))

        self.rez_hata = InlineHataKarti(sag_alan)

        buton_kutu = tk.Frame(sag_alan, bg=RENKLER["kum"])
        buton_kutu.pack(fill="x", pady=(10, 0))

        rez_btn = self.buton(
            buton_kutu,
            "ŞİMDİ REZERVASYON YAP",
            self.rezervasyon_yap,
            renk=RENKLER["portakal"],
            hover_renk=RENKLER["portakal_koyu"],
        )
        rez_btn.configure(font=FONTLAR["alt_baslik"], padx=28, pady=11)
        rez_btn.pack(side="right")

        self._arama_bilgilerini_kopyala()
        self._rez_sol_paneli_ciz()

    def _rez_sol_paneli_ciz(self):
        """Sol kenara tam yaslanan, üstten ve alttan yumuşak kapanan Seçilen Oda panelini çizer."""
        w = max(self.rez_sol_tuval.winfo_width(), 345)
        h = max(self.rez_sol_tuval.winfo_height(), 490)
        self.rez_sol_tuval.delete("all")

        top_y = 0
        if self._yan_dalga_sol is not None:
            img_h = self._yan_dalga_sol.height()
            top_y = max(0, (h - img_h) // 2)
            self.rez_sol_tuval.create_image(0, top_y, anchor="nw", image=self._yan_dalga_sol)
        else:
            self.rez_sol_tuval.create_rectangle(0, 0, int(w * 0.80), h, fill=RENKLER["deniz"], outline="")

        cx = int(w * 0.42)
        foto_y = top_y + 118
        img = self._oda_fotografi_getir(self._rez_kart_veri["foto_tip"])
        if img is not None:
            gw, gh = img.width(), img.height()
            self.rez_sol_tuval.create_rectangle(
                cx - gw // 2 - 5, foto_y - gh // 2 - 5,
                cx + gw // 2 + 5, foto_y + gh // 2 + 5,
                fill="#FFFFFF",
                outline="",
            )
            self.rez_sol_tuval.create_image(cx, foto_y, image=img)
            y = foto_y + gh // 2 + 24
        else:
            y = top_y + 120

        self.rez_sol_tuval.create_text(cx, y, text="SEÇİLEN ODA", font=FONTLAR["kalin"], fill="#BFE0FA")
        y += 26

        satirlar = (
            ("Oda No", self._rez_kart_veri["oda_no"]),
            ("Oda Tipi", self._rez_kart_veri["tip"]),
            ("Kapasite", self._rez_kart_veri["kapasite"]),
            ("Gecelik", self._rez_kart_veri["fiyat"]),
        )
        sol_x = 30
        sag_x = int(w * 0.74)
        for etiket, deger in satirlar:
            self.rez_sol_tuval.create_text(sol_x, y, text=etiket, anchor="w", font=FONTLAR["normal"], fill="#CFE6FA")
            self.rez_sol_tuval.create_text(sag_x, y, text=deger, anchor="e", font=FONTLAR["kalin"], fill="#FFFFFF")
            y += 28

        self.rez_sol_tuval.create_text(
            cx,
            y + 20,
            text=self._rez_kart_veri["durum"],
            font=FONTLAR["kucuk"],
            fill="#E7F2FB",
            width=220,
            justify="center",
        )

    # =========================================================================
    # SEKME 3: REZERVASYONUM (Solda S-Kıvrımlı Durum Paneli + Sağda Detaylar)
    # =========================================================================
    def _sorgu_sekmesi(self):
        """Üçüncü sekme: üstte sorgulama şeridi, altta solda kıvrımlı durum paneli ve sağda detaylar."""
        sekme = self._yeni_sekme_cercevesi()

        # --- Üst Sorgulama Şeridi ---
        sorgu_seridi = tk.Frame(sekme, bg=RENKLER["kart"], padx=18, pady=12)
        sorgu_seridi.pack(fill="x", padx=22, pady=(4, 6))

        arama_satiri = tk.Frame(sorgu_seridi, bg=RENKLER["kart"])
        arama_satiri.pack(fill="x")

        tk.Label(
            arama_satiri,
            text="REZERVASYON NO:",
            font=FONTLAR["kalin"],
            bg=RENKLER["kart"],
            fg=RENKLER["yazi"],
        ).pack(side="left", padx=(0, 12))

        self.sorgu_no_kutu = ModernGiris(arama_satiri, width=24, ipucu=self.SORGU_IPUCU)
        self.sorgu_no_kutu.pack(side="left", padx=(0, 14))
        self.sorgu_no_kutu.bind("<Return>", lambda _e: self.rezervasyon_sorgula())

        sorgula_btn = self.buton(
            arama_satiri,
            "SORGULA",
            self.rezervasyon_sorgula,
            renk=RENKLER["portakal"],
            hover_renk=RENKLER["portakal_koyu"],
        )
        sorgula_btn.configure(padx=26, pady=8)
        sorgula_btn.pack(side="left")

        tk.Label(
            arama_satiri,
            text="  (Örn: ANT-1001 veya sadece 1001 yazıp Enter'a basın)",
            font=FONTLAR["kucuk"],
            bg=RENKLER["kart"],
            fg=RENKLER["soluk_yazi"],
        ).pack(side="left", padx=(8, 0))

        self.sorgu_hata = InlineHataKarti(sekme)

        # --- Alt Gövde: Solda ekran kenarına yaslanan kesintisiz S-kıvrımlı panel, sağda temiz detaylar ---
        govde = tk.Frame(sekme, bg=RENKLER["kum"])
        govde.pack(fill="both", expand=True, pady=(4, 2))

        self.sorgu_sol_tuval = tk.Canvas(govde, width=345, bg=RENKLER["kum"], highlightthickness=0, bd=0)
        self.sorgu_sol_tuval.pack(side="left", fill="y", padx=(0, 18))
        self._sorgu_panel_veri = {
            "rez_no": "ANT-XXXX",
            "rozet": "SORGU BEKLENİYOR",
            "rozet_bg": "#EBF4FC",
            "rozet_fg": "#2F5D8C",
            "foto_tip": "Suit",
        }
        self.sorgu_sol_tuval.bind("<Configure>", lambda _e: self._sorgu_sol_paneli_ciz())

        # Sağ taraf: ferah iki sütunlu detaylar ve alt iptal şeridi
        sag_detay = tk.Frame(govde, bg=RENKLER["kum"], padx=8, pady=12)
        sag_detay.pack(side="left", fill="both", expand=True, padx=(0, 22))

        tk.Label(
            sag_detay,
            text="REZERVASYON DETAYLARI",
            font=FONTLAR["alt_baslik"],
            bg=RENKLER["kum"],
            fg=RENKLER["yazi"],
        ).pack(anchor="w", pady=(0, 8))

        tk.Frame(sag_detay, bg=RENKLER["gri_kenar"], height=1).pack(fill="x", pady=(0, 14))

        kart_icerik = tk.Frame(sag_detay, bg=RENKLER["kum"])
        kart_icerik.pack(fill="both", expand=True)
        kart_icerik.columnconfigure(1, weight=1)
        kart_icerik.columnconfigure(3, weight=1)

        self.sorgu_rez_no = self._sorgu_satiri(kart_icerik, "Rezervasyon No:", 0, 0)
        self.sorgu_musteri = self._sorgu_satiri(kart_icerik, "Müşteri:", 1, 0)
        self.sorgu_telefon = self._sorgu_satiri(kart_icerik, "Telefon:", 2, 0)
        self.sorgu_oda = self._sorgu_satiri(kart_icerik, "Oda Bilgisi:", 3, 0)
        self.sorgu_durum = self._sorgu_satiri(kart_icerik, "Durum:", 4, 0)

        self.sorgu_giris = self._sorgu_satiri(kart_icerik, "Giriş Tarihi:", 0, 2)
        self.sorgu_cikis = self._sorgu_satiri(kart_icerik, "Çıkış Tarihi:", 1, 2)
        self.sorgu_gece = self._sorgu_satiri(kart_icerik, "Konaklama:", 2, 2)
        self.sorgu_kisi = self._sorgu_satiri(kart_icerik, "Kişi Sayısı:", 3, 2)
        self.sorgu_toplam = self._sorgu_satiri(kart_icerik, "Toplam Ücret:", 4, 2)
        self.sorgu_toplam.configure(fg=RENKLER["deniz"], font=FONTLAR["alt_baslik"])
        self.sorgu_ekstra = self._sorgu_satiri(kart_icerik, "Ekstralar:", 5, 0)

        kart_alt = tk.Frame(sag_detay, bg=RENKLER["kum"])
        kart_alt.pack(fill="x", side="bottom", pady=(10, 0))

        self.sorgu_alt_bilgi = tk.Label(
            kart_alt,
            text="Bilgilerini görmek istediğiniz rezervasyon numarasını yukarıya yazın.",
            font=FONTLAR["kucuk"],
            bg=RENKLER["kum"],
            fg=RENKLER["soluk_yazi"],
        )
        self.sorgu_alt_bilgi.pack(side="left")

        self.iptal_btn = self.buton(
            kart_alt,
            "REZERVASYONU İPTAL ET",
            self.rezervasyon_iptal_et,
            renk=RENKLER["kirmizi"],
            hover_renk=RENKLER["kirmizi_koyu"],
        )
        self.iptal_btn.configure(padx=20, pady=9)
        self.iptal_btn.pack(side="right")
        self.fis_btn = self.buton(kart_alt, "FİŞİ GÖSTER", self._sorgulanan_fisi_goster, renk=RENKLER["deniz"])
        self.fis_btn.configure(padx=16, pady=9)
        self.fis_btn.pack(side="right", padx=10)
        self._iptal_butonunu_ayarla(False)
        self._sorgu_sol_paneli_ciz()

    def _sorgu_sol_paneli_ciz(self):
        """Sol kenara tam yaslanan, üstten ve alttan kesintisiz S-kıvrımlı oda fotoğrafı ve durum rozeti."""
        w = max(self.sorgu_sol_tuval.winfo_width(), 345)
        h = max(self.sorgu_sol_tuval.winfo_height(), 460)
        self.sorgu_sol_tuval.delete("all")

        top_y = 0
        if self._yan_dalga_sol is not None:
            img_h = self._yan_dalga_sol.height()
            top_y = max(0, (h - img_h) // 2)
            self.sorgu_sol_tuval.create_image(0, top_y, anchor="nw", image=self._yan_dalga_sol)
        else:
            self.sorgu_sol_tuval.create_rectangle(0, 0, int(w * 0.80), h, fill=RENKLER["deniz"], outline="")

        cx = int(w * 0.42)
        foto_y = top_y + 135
        img = self._oda_fotografi_getir(self._sorgu_panel_veri["foto_tip"])
        if img is not None:
            gw, gh = img.width(), img.height()
            self.sorgu_sol_tuval.create_rectangle(
                cx - gw // 2 - 5, foto_y - gh // 2 - 5,
                cx + gw // 2 + 5, foto_y + gh // 2 + 5,
                fill="#FFFFFF",
                outline="",
            )
            self.sorgu_sol_tuval.create_image(cx, foto_y, image=img)
            y = foto_y + gh // 2 + 34
        else:
            y = top_y + 130

        self.sorgu_sol_tuval.create_text(
            cx, y, text=self._sorgu_panel_veri["rez_no"], font=FONTLAR["baslik"], fill="#FFFFFF"
        )
        rozet_lbl = tk.Label(
            self.sorgu_sol_tuval,
            text=f"  {self._sorgu_panel_veri['rozet']}  ",
            font=FONTLAR["kalin"],
            bg=self._sorgu_panel_veri["rozet_bg"],
            fg=self._sorgu_panel_veri["rozet_fg"],
            padx=12,
            pady=5,
        )
        self.sorgu_sol_tuval.create_window(cx, y + 42, window=rozet_lbl)

    # =========================================================================
    # SEKME 4: GÖRÜŞ VE ÖNERİ KUTUSU (yazılanlar yönetici panelinde okunur)
    # =========================================================================
    def _gorus_sekmesi(self):
        """Dördüncü sekme: solda kıvrımlı mavi bilgi paneli, sağda yorum/öneri formu."""
        sekme = self._yeni_sekme_cercevesi()
        govde = tk.Frame(sekme, bg=RENKLER["kum"])
        govde.pack(fill="both", expand=True, pady=(4, 2))

        self.gorus_sol_tuval = tk.Canvas(govde, width=345, bg=RENKLER["kum"], highlightthickness=0, bd=0)
        self.gorus_sol_tuval.pack(side="left", fill="y", padx=(0, 18))
        self.gorus_sol_tuval.bind("<Configure>", lambda _e: self._gorus_sol_paneli_ciz())

        sag_alan = tk.Frame(govde, bg=RENKLER["kum"], padx=8, pady=12)
        sag_alan.pack(side="left", fill="both", expand=True, padx=(0, 22))

        tk.Label(sag_alan, text="GÖRÜŞ, ÖNERİ VE SORULARINIZ", font=FONTLAR["alt_baslik"],
                 bg=RENKLER["kum"], fg=RENKLER["yazi"]).pack(anchor="w", pady=(0, 10))

        form = tk.Frame(sag_alan, bg=RENKLER["kum"])
        form.pack(fill="x")

        tk.Label(form, text="Adınız (isteğe bağlı)", bg=RENKLER["kum"], fg=RENKLER["yazi"],
                 font=FONTLAR["kalin"]).grid(row=0, column=0, padx=(0, 8), pady=8, sticky="w")
        self.gorus_ad = ModernGiris(form, width=24)
        self.gorus_ad.grid(row=0, column=1, padx=6, pady=8, sticky="w")

        tk.Label(form, text="Mesaj Türü", bg=RENKLER["kum"], fg=RENKLER["yazi"],
                 font=FONTLAR["kalin"]).grid(row=0, column=2, padx=(18, 8), pady=8, sticky="w")
        self.gorus_tur = ModernSecici(form, YORUM_TURLERI, genislik=12)
        self.gorus_tur.grid(row=0, column=3, padx=6, pady=8, sticky="w")

        tk.Label(form, text="Puanınız", bg=RENKLER["kum"], fg=RENKLER["yazi"],
                 font=FONTLAR["kalin"]).grid(row=1, column=0, padx=(0, 8), pady=8, sticky="w")
        yildiz_kutu = tk.Frame(form, bg=RENKLER["kum"])
        yildiz_kutu.grid(row=1, column=1, columnspan=3, padx=6, pady=8, sticky="w")
        self.gorus_puan = 5
        self._yildizlar = []
        for deger in range(1, 6):
            yildiz = tk.Label(yildiz_kutu, text="★", font=(FONTLAR["baslik"][0], 20), bg=RENKLER["kum"],
                              cursor="hand2")
            yildiz.pack(side="left")
            yildiz.bind("<Button-1>", lambda _e, d=deger: self._puan_sec(d))
            yildiz.bind("<Enter>", lambda _e, d=deger: self._yildizlari_boya(d))
            yildiz.bind("<Leave>", lambda _e: self._yildizlari_boya(self.gorus_puan))
            self._yildizlar.append(yildiz)
        self.puan_yazisi = tk.Label(yildiz_kutu, text="", font=FONTLAR["kalin"], bg=RENKLER["kum"],
                                    fg=RENKLER["soluk_yazi"])
        self.puan_yazisi.pack(side="left", padx=(10, 0))

        tk.Label(sag_alan, text="Mesajınız", bg=RENKLER["kum"], fg=RENKLER["yazi"],
                 font=FONTLAR["kalin"]).pack(anchor="w", pady=(8, 4))
        metin_cerceve = tk.Frame(sag_alan, bg=RENKLER["beyaz"], highlightthickness=1,
                                 highlightbackground=RENKLER["gri_kenar"], highlightcolor=RENKLER["portakal"],
                                 padx=10, pady=8)
        metin_cerceve.pack(fill="x")
        self.gorus_metin = tk.Text(metin_cerceve, height=7, wrap="word", font=FONTLAR["normal"],
                                   bg=RENKLER["beyaz"], fg=RENKLER["yazi"], relief="flat", bd=0,
                                   highlightthickness=0, insertbackground=RENKLER["deniz"], undo=True)
        self.gorus_metin.pack(fill="x")
        self.gorus_metin.bind("<KeyRelease>", lambda _e: self._karakter_sayacini_guncelle())
        self.gorus_metin.bind("<<Paste>>", lambda _e: self.after(1, self._karakter_sayacini_guncelle))
        self.gorus_metin.bind("<FocusIn>", lambda _e: metin_cerceve.configure(
            highlightbackground=RENKLER["portakal"], highlightthickness=2))
        self.gorus_metin.bind("<FocusOut>", lambda _e: metin_cerceve.configure(
            highlightbackground=RENKLER["gri_kenar"], highlightthickness=1))

        alt_satir = tk.Frame(sag_alan, bg=RENKLER["kum"])
        alt_satir.pack(fill="x", pady=(4, 0))
        tk.Label(alt_satir, text="Lütfen telefon, kimlik ya da kart bilgisi gibi kişisel bilgiler yazmayın.",
                 font=FONTLAR["kucuk"], bg=RENKLER["kum"], fg=RENKLER["soluk_yazi"]).pack(side="left")
        self.karakter_sayaci = tk.Label(alt_satir, text="", font=FONTLAR["kucuk"], bg=RENKLER["kum"],
                                        fg=RENKLER["soluk_yazi"])
        self.karakter_sayaci.pack(side="right")

        self.gorus_hata = InlineHataKarti(sag_alan)
        self.gorus_basari = tk.Label(sag_alan, text="", font=FONTLAR["kalin"], bg=RENKLER["kum"],
                                     fg=RENKLER["yesil"], anchor="w", justify="left")
        self.gorus_basari.pack(fill="x", pady=(8, 0))

        buton_kutu = tk.Frame(sag_alan, bg=RENKLER["kum"])
        buton_kutu.pack(fill="x", pady=(6, 0))
        self._gorus_buton_kutu = buton_kutu
        self.gorus_gonder_btn = self.buton(buton_kutu, "GÖNDER", self.gorus_gonder,
                                           renk=RENKLER["portakal"], hover_renk=RENKLER["portakal_koyu"])
        self.gorus_gonder_btn.configure(font=FONTLAR["alt_baslik"], padx=36, pady=11)
        self.gorus_gonder_btn.pack(side="right")
        self.buton(buton_kutu, "TEMİZLE", self._gorus_formunu_temizle, renk=RENKLER["deniz"]
                   ).pack(side="right", padx=10)

        self._gorus_formunu_temizle()

    def _gorus_sol_paneli_ciz(self):
        """Sol kenardaki kıvrımlı mavi panel: kutunun ne işe yaradığını ve son puan ortalamasını anlatır."""
        tuval = self.gorus_sol_tuval
        w = max(tuval.winfo_width(), 345)
        h = max(tuval.winfo_height(), 490)
        tuval.delete("all")
        top_y = 0
        if self._yan_dalga_sol is not None:
            top_y = max(0, (h - self._yan_dalga_sol.height()) // 2)
            tuval.create_image(0, top_y, anchor="nw", image=self._yan_dalga_sol)
        else:
            tuval.create_rectangle(0, 0, int(w * 0.80), h, fill=RENKLER["deniz"], outline="")

        cx = int(w * 0.42)
        y = top_y + 80
        tuval.create_text(cx, y, text="GÖRÜŞÜNÜZ\nBİZİM İÇİN DEĞERLİ", font=FONTLAR["alt_baslik"],
                          fill="#FFFFFF", justify="center", anchor="n")
        y += 64
        tuval.create_text(cx, y, width=230, justify="center", font=FONTLAR["normal"], fill="#E7F2FB",
                          anchor="n", text="Konaklamanızla ilgili yorum, öneri, soru ya da şikayetinizi "
                                           "yazın. Mesajınız doğrudan otel yönetimine iletilir.")
        y += 150
        ozet = self.sistem.yorum_ozeti()
        if ozet["toplam"]:
            tuval.create_text(cx, y, text=f"★ {ozet['ortalama_puan']:g} / 5", font=FONTLAR["buyuk_sayi"],
                              fill="#FFFFFF")
            tuval.create_text(cx, y + 34, text=f"{ozet['toplam']} misafir değerlendirmesi",
                              font=FONTLAR["kucuk"], fill="#CFE6FA")

    def _puan_sec(self, deger):
        self.gorus_puan = deger
        self._yildizlari_boya(deger)

    def _yildizlari_boya(self, deger):
        """İlk 'deger' kadar yıldız dolu (mavi), kalanlar soluk görünür."""
        for sira, yildiz in enumerate(self._yildizlar, start=1):
            yildiz.configure(fg=RENKLER["portakal"] if sira <= deger else RENKLER["gri_kenar"])
        yazilar = ("Çok kötü", "Kötü", "Orta", "İyi", "Mükemmel")
        self.puan_yazisi.configure(text=f"{deger}/5  ·  {yazilar[deger - 1]}")

    def _gorus_metni(self):
        return self.gorus_metin.get("1.0", "end-1c")

    def _karakter_sayacini_guncelle(self):
        uzunluk = len(self._gorus_metni().strip())
        self.karakter_sayaci.configure(
            text=f"{uzunluk} / {YORUM_EN_UZUN}",
            fg=RENKLER["kirmizi"] if uzunluk > YORUM_EN_UZUN else RENKLER["soluk_yazi"])

    def _gorus_formunu_temizle(self, basari_yazisini_sil=True):
        self.gorus_hata.gizle()
        if basari_yazisini_sil:
            self.gorus_basari.configure(text="")
        self.gorus_ad.delete(0, tk.END)
        self.gorus_tur.current(0)
        self.gorus_metin.delete("1.0", tk.END)
        self._puan_sec(5)
        self._karakter_sayacini_guncelle()

    def gorus_gonder(self):
        """Formu OtelSistemi.yorum_ekle'ye gönderir; doğrulama hatalarını satır içi kartta gösterir."""
        self.gorus_hata.gizle()
        self.gorus_basari.configure(text="")
        try:
            yorum = self.sistem.yorum_ekle(self.gorus_ad.get(), self.gorus_tur.get(), self.gorus_puan,
                                           self._gorus_metni())
        except OtelHatasi as e:
            self.gorus_hata.goster(e, pack_kwargs={"before": self._gorus_buton_kutu})
            return
        self._gorus_formunu_temizle(basari_yazisini_sil=False)
        self.gorus_basari.configure(text=f"Teşekkürler! Mesajınız ({yorum.tur}) #{yorum.yorum_no} "
                                         "numarasıyla otel yönetimine iletildi.")
        self._gorus_sol_paneli_ciz()

    # =========================================================================
    # YARDIMCI BİLEŞEN OLUŞTURUCULAR
    # =========================================================================
    def etiketli_kutu(self, ebeveyn, yazi, sutun):
        arkaplan = ebeveyn.cget("bg")
        tk.Label(ebeveyn, text=yazi, bg=arkaplan, fg=RENKLER["yazi"], font=FONTLAR["kalin"]).grid(
            row=0, column=sutun, padx=8, sticky="w"
        )
        kutu = ModernGiris(ebeveyn, width=13)
        kutu.grid(row=1, column=sutun, padx=8, pady=4, sticky="w")
        return kutu

    def _form_satiri(self, ebeveyn, yazi, satir, sutun):
        arkaplan = ebeveyn.cget("bg")
        sol_bosluk = 18 if sutun > 0 else 0
        tk.Label(ebeveyn, text=yazi, bg=arkaplan, fg=RENKLER["yazi"], font=FONTLAR["kalin"]).grid(
            row=satir, column=sutun, padx=(sol_bosluk, 8), pady=8, sticky="w"
        )
        kutu = ModernGiris(ebeveyn, width=15)
        kutu.grid(row=satir, column=sutun + 1, padx=6, pady=8, sticky="w")
        return kutu

    def _sorgu_satiri(self, ebeveyn, baslik, satir, sutun):
        arkaplan = ebeveyn.cget("bg")
        sol_bosluk = 24 if sutun > 0 else 0
        tk.Label(
            ebeveyn,
            text=baslik,
            bg=arkaplan,
            fg=RENKLER["soluk_yazi"],
            font=FONTLAR["normal"],
        ).grid(row=satir, column=sutun, sticky="w", pady=8, padx=(sol_bosluk, 10))

        deger = tk.Label(
            ebeveyn,
            text="-",
            bg=arkaplan,
            fg=RENKLER["yazi"],
            font=FONTLAR["kalin"],
        )
        deger.grid(row=satir, column=sutun + 1, sticky="w", pady=8)
        return deger

    # =========================================================================
    # BİÇİMLENDİRME VE FORM SIFIRLAMA YARDIMCILARI
    # =========================================================================
    def _para_yaz(self, tutar):
        return f"{tutar:,.0f} TL".replace(",", ".")

    def _varsayilan_tarihleri_yaz(self):
        yarin = date.today() + timedelta(days=1)
        uc_gun_sonra = date.today() + timedelta(days=3)
        self.giris.delete(0, "end")
        self.giris.insert(0, tarih_yaz(yarin))
        self.cikis.delete(0, "end")
        self.cikis.insert(0, tarih_yaz(uc_gun_sonra))

    def _arama_bilgilerini_kopyala(self):
        self.rez_giris.delete(0, "end")
        self.rez_giris.insert(0, self.giris.get().strip())
        self.rez_cikis.delete(0, "end")
        self.rez_cikis.insert(0, self.cikis.get().strip())
        self.rez_kisi.delete(0, "end")
        self.rez_kisi.insert(0, self.kisi.get().strip() or "1")

    def _secili_oda_kartini_sifirla(self):
        self.secili_oda_no = None
        self._rez_kart_veri = {
            "oda_no": "-",
            "tip": "-",
            "kapasite": "-",
            "fiyat": "-",
            "durum": "Odalar ve Arama sekmesinden bir oda seçin.",
            "foto_tip": "Çift Kişilik",
        }
        self._rez_sol_paneli_ciz()
        self.onizleme_etiketi.configure(text="Ücreti görmek için oda seçip geçerli tarih girin.")

    def _rezervasyon_formunu_temizle(self):
        for secim in self.ekstra_secimleri.values():
            secim.set(False)
        self.ad.delete(0, "end")
        self.soyad.delete(0, "end")
        self.telefon.delete(0, "end")
        self._secili_oda_kartini_sifirla()

    # =========================================================================
    # SORGU KARTI YÖNETİMİ
    # =========================================================================
    def _sorgulanan_fisi_goster(self):
        if not self.sorgulanan_rez_no:
            self.sorgu_hata.goster("Önce rezervasyon numaranızla sorgulama yapın.", baslik="Sorgulama Gerekli")
            return
        self.fis_penceresi_goster(self.sorgulanan_rez_no)

    def _iptal_butonunu_ayarla(self, etkin):
        if etkin:
            self.iptal_btn.configure(state="normal", bg=RENKLER["kirmizi"], cursor="hand2")
        else:
            self.iptal_btn.configure(state="disabled", bg=RENKLER["pasif_buton"], cursor="arrow")

    def _sorgu_kartini_temizle(self):
        self.sorgulanan_rez_no = None
        for etiket in (
            self.sorgu_rez_no,
            self.sorgu_musteri,
            self.sorgu_telefon,
            self.sorgu_oda,
            self.sorgu_giris,
            self.sorgu_cikis,
            self.sorgu_gece,
            self.sorgu_kisi,
            self.sorgu_toplam,
            self.sorgu_ekstra,
        ):
            etiket.configure(text="-")

        self.sorgu_durum.configure(text="-", fg=RENKLER["yazi"])
        self.sorgu_alt_bilgi.configure(
            text="Bilgilerini görmek istediğiniz rezervasyon numarasını yukarıya yazın.",
            fg=RENKLER["soluk_yazi"],
        )
        self._sorgu_panel_veri = {
            "rez_no": "ANT-XXXX",
            "rozet": "SORGU BEKLENİYOR",
            "rozet_bg": "#EBF4FC",
            "rozet_fg": "#2F5D8C",
            "foto_tip": "Suit",
        }
        self._sorgu_sol_paneli_ciz()
        self._iptal_butonunu_ayarla(False)

    def _sorgu_kartini_doldur(self, rez):
        self.sorgulanan_rez_no = rez.rez_no

        oda_tipi = "Suit"
        try:
            oda = self.sistem.oda_bul(rez.oda_no)
            oda_metni = f"Oda {oda.oda_no} ({oda.tip})"
            oda_tipi = oda.tip
        except Exception:
            oda_metni = f"Oda {rez.oda_no}"

        self.sorgu_rez_no.configure(text=rez.rez_no)
        self.sorgu_musteri.configure(text=rez.musteri.tam_ad)
        self.sorgu_telefon.configure(text=rez.musteri.telefon)
        self.sorgu_oda.configure(text=oda_metni)
        self.sorgu_giris.configure(text=tarih_yaz(rez.giris))
        self.sorgu_cikis.configure(text=tarih_yaz(rez.cikis))
        self.sorgu_gece.configure(text=f"{rez.gece} gece")
        self.sorgu_kisi.configure(text=f"{rez.kisi} kişi")
        self.sorgu_toplam.configure(text=self._para_yaz(rez.toplam))

        self.sorgu_ekstra.configure(
            text=", ".join(EKSTRA_HIZMETLER[k]["ad"] for k in rez.ekstralar if k in EKSTRA_HIZMETLER) or "Yok")

        # Durum: rozet yazısı, renkler ve alttaki açıklama (iptal sadece "Bekliyor" durumunda yapılabilir)
        rozetler = {
            Rezervasyon.AKTIF: ("BEKLİYOR", RENKLER["yesil_acik"], RENKLER["yesil"],
                                "Rezervasyonunuz onaylı, sizi bekliyoruz. İsterseniz iptal edebilirsiniz."),
            Rezervasyon.KONAKLIYOR: ("KONAKLIYOR", RENKLER["deniz_acik"], RENKLER["deniz"],
                                     "Şu an otelimizde konaklıyorsunuz. İyi tatiller!"),
            Rezervasyon.TAMAMLANDI: ("TAMAMLANDI", RENKLER["gri_acik"], RENKLER["soluk_yazi"],
                                     "Konaklamanız tamamlandı. Bizi tercih ettiğiniz için teşekkürler."),
            Rezervasyon.IPTAL: ("İPTAL EDİLDİ", RENKLER["kirmizi_acik"], RENKLER["kirmizi"],
                                "Bu rezervasyon daha önce iptal edilmiştir."),
        }
        rozet, rozet_bg, rozet_fg, aciklama = rozetler[rez.durum]
        self.sorgu_durum.configure(text=rozet, fg=rozet_fg)
        self.sorgu_alt_bilgi.configure(text=aciklama, fg=RENKLER["soluk_yazi"])
        self._sorgu_panel_veri = {"rez_no": rez.rez_no, "rozet": rozet, "rozet_bg": rozet_bg,
                                  "rozet_fg": rozet_fg, "foto_tip": oda_tipi}
        self._iptal_butonunu_ayarla(rez.durum == Rezervasyon.AKTIF)

        self._sorgu_sol_paneli_ciz()

    # =========================================================================
    # OLAY İŞLEYİCİLER VE ANA İŞ AKIŞLARI
    # =========================================================================
    def _oda_secildi(self, _olay=None):
        secili = self.tablo.selection()
        if not secili:
            return
        self.arama_hata.gizle()
        self.rez_hata.gizle()
        oda_no = self.tablo.item(secili[0])["values"][0]
        try:
            oda = self.sistem.oda_bul(oda_no)
        except Exception as e:
            self.arama_hata.goster(e, pack_kwargs={"padx": 22})
            return

        self.secili_oda_no = oda.oda_no
        self._oda_onizleme_panelini_guncelle(oda.tip, oda)

        self._rez_kart_veri = {
            "oda_no": str(oda.oda_no),
            "tip": oda.tip,
            "kapasite": f"{oda.kapasite} Kişi",
            "fiyat": self._para_yaz(oda.fiyat),
            "durum": "Oda seçildi! Sağdaki bilgileri doldurup rezervasyonu tamamlayabilirsiniz.",
            "foto_tip": oda.tip,
        }
        self._rez_sol_paneli_ciz()
        self._arama_bilgilerini_kopyala()
        self._ucret_onizleme_guncelle()

    def takvim_goster(self):
        """Tabloda seçili odanın doluluk takvimini açar."""
        if self.secili_oda_no is None or not self.tablo.selection():
            self.arama_hata.goster("Takvimi görmek için önce tablodan bir oda seçin.", baslik="Oda Seçimi Gerekli",
                                   pack_kwargs={"padx": 22})
            return
        try:
            oda = self.sistem.oda_bul(self.secili_oda_no)
        except OtelHatasi as e:
            self.arama_hata.goster(e, pack_kwargs={"padx": 22})
            return
        TakvimPenceresi(self, oda)

    def _rezervasyona_gec(self):
        secili = self.tablo.selection()
        if not secili:
            self.arama_hata.goster("Önce tablodan bir oda seçin.", baslik="Oda Seçimi Gerekli", pack_kwargs={"padx": 22})
            return
        self.arama_hata.gizle()
        self._oda_secildi()
        self._sekme_sec(1)

    def _ucret_onizleme_guncelle(self, _olay=None):
        if self.secili_oda_no is None:
            self.onizleme_etiketi.configure(text="Ücreti görmek için oda seçip geçerli tarih girin.")
            return

        giris_metni = self.rez_giris.get().strip()
        cikis_metni = self.rez_cikis.get().strip()
        if not giris_metni or not cikis_metni:
            self.onizleme_etiketi.configure(text="")
            return

        try:
            detay = self.sistem.ucret_detayi(self.secili_oda_no, giris_metni, cikis_metni,
                                             self.rez_kisi.get().strip() or 1, self._secili_ekstralar())
        except Exception:
            self.onizleme_etiketi.configure(text="")
            return
        self.onizleme_etiketi.configure(text=self._ucret_dokumu(detay))

    def _secili_ekstralar(self):
        return [kod for kod, secim in self.ekstra_secimleri.items() if secim.get()]

    def _ucret_dokumu(self, d):
        """Ücret önizlemesi ve onay özeti için kalem kalem döküm metni."""
        satirlar = [f"{d['gece']} gece x {self._para_yaz(d['gecelik'])} = {self._para_yaz(d['normal_tutar'])}"]
        if d["sezon_farki"]:
            satirlar.append(f"Yaz sezonu (%{SEZON_ZAMMI * 100:.0f}, {d['sezon_gece']} gece): "
                            f"+{self._para_yaz(d['sezon_farki'])}")
        if d["indirim"]:
            satirlar.append(f"7+ gece indirimi: -{self._para_yaz(d['indirim'])}")
        for ad, adet, tutar in d["ekstra_kalemleri"]:
            satirlar.append(f"{ad} x{adet}: +{self._para_yaz(tutar)}")
        satirlar.append(f"TOPLAM: {self._para_yaz(d['toplam'])}")
        return "\n".join(satirlar)

    def _basari_penceresi_goster(self, rez_no):
        self.fis_penceresi_goster(rez_no, yeni=True)

    def fis_penceresi_goster(self, rez_no, yeni=False):
        """Rezervasyon fişini gösterir; istenirse .txt dosyası olarak kaydedilir."""
        try:
            fis = self.sistem.rezervasyon_fisi(rez_no, OTEL_ADI)
        except OtelHatasi as e:
            messagebox.showwarning("Fiş", str(e))
            return
        pencere = tk.Toplevel(self)
        pencere.title(f"Rezervasyon Fişi - {rez_no}")
        pencere.configure(bg=RENKLER["kum"])
        pencere.resizable(False, False)
        pencere.transient(self.uygulama)
        pencere.grab_set()

        kart = tk.Frame(pencere, bg=RENKLER["kart"], padx=22, pady=16)
        kart.pack(fill="both", expand=True, padx=14, pady=14)
        if yeni:
            tk.Label(kart, text="Rezervasyonunuz alındı!", font=FONTLAR["baslik"], bg=RENKLER["kart"],
                     fg=RENKLER["yesil"]).pack(pady=(0, 2))
            tk.Label(kart, text=f"Rezervasyon numaranız: {rez_no}  ·  sorgulama ve iptal için not alın.",
                     font=FONTLAR["normal"], bg=RENKLER["kart"], fg=RENKLER["yazi"]).pack(pady=(0, 10))

        # Fiş, hizaları bozulmasın diye eş aralıklı (monospace) yazı tipiyle gösterilir
        satir_sayisi = fis.count("\n") + 1
        fis_kutusu = tk.Text(kart, width=46, height=satir_sayisi, wrap="none", font=("Courier New", 10), bg=RENKLER["beyaz"],
                             fg=RENKLER["yazi"], relief="flat", bd=0, padx=12, pady=10, highlightthickness=1,
                             highlightbackground=RENKLER["gri_kenar"])
        fis_kutusu.insert("1.0", fis)
        fis_kutusu.configure(state="disabled")
        fis_kutusu.pack()

        bilgi = tk.Label(kart, text="", font=FONTLAR["kucuk"], bg=RENKLER["kart"], fg=RENKLER["yesil"])
        bilgi.pack(pady=(6, 4))

        def kaydet():
            yol = filedialog.asksaveasfilename(parent=pencere, title="Fişi kaydet", defaultextension=".txt",
                                               initialfile=f"{rez_no}_fis.txt",
                                               filetypes=(("Metin dosyası", "*.txt"),))
            if not yol:
                return
            try:
                with open(yol, "w", encoding="utf-8") as f:
                    f.write(fis + "\n")
            except OSError as e:
                bilgi.configure(text=f"Kaydedilemedi: {e}", fg=RENKLER["kirmizi"])
                return
            bilgi.configure(text="Fiş kaydedildi.", fg=RENKLER["yesil"])

        butonlar = tk.Frame(kart, bg=RENKLER["kart"])
        butonlar.pack()
        self.buton(butonlar, "FİŞİ KAYDET (.TXT)", kaydet, renk=RENKLER["deniz"]).pack(side="left", padx=5)
        self.buton(butonlar, "TAMAM", pencere.destroy).pack(side="left", padx=5)

        pencere.update_idletasks()               # pencereyi ana pencerenin ortasına yerleştir
        x = self.uygulama.winfo_rootx() + max(0, (self.uygulama.winfo_width() - pencere.winfo_width()) // 2)
        y = self.uygulama.winfo_rooty() + max(0, (self.uygulama.winfo_height() - pencere.winfo_height()) // 2)
        pencere.geometry(f"+{x}+{y}")

    def tabloyu_doldur(self, odalar):
        self.tablo.delete(*self.tablo.get_children())
        for indeks, oda in enumerate(odalar):
            etiket = "acik" if indeks % 2 == 0 else "koyu"
            self.tablo.insert(
                "",
                "end",
                values=(oda.oda_no, f"{oda.tip} (Bakımda)" if oda.bakimda else oda.tip,
                        f"{oda.kapasite} Kişi", self._para_yaz(oda.fiyat)),
                tags=(etiket,),
            )
        self.bilgi_etiketi.configure(text=f"{len(odalar)} oda listeleniyor.")

    def yenile(self):
        self.arama_hata.gizle()
        self.rez_hata.gizle()
        self.sorgu_hata.gizle()
        self._gorus_formunu_temizle()
        self._gorus_sol_paneli_ciz()
        self._varsayilan_tarihleri_yaz()
        self.tip.current(0)
        self._rezervasyon_formunu_temizle()
        self._arama_bilgilerini_kopyala()
        self.sorgu_no_kutu.ipucu_goster()
        self._sorgu_kartini_temizle()
        self.tabloyu_doldur(self.sistem.odalari_getir())
        self._oda_onizleme_panelini_guncelle("Suit", None)

    def tumunu_goster(self):
        self.arama_hata.gizle()
        self.tip.current(0)
        self.tabloyu_doldur(self.sistem.odalari_getir())
        self._oda_onizleme_panelini_guncelle("Suit", None)

    def ara(self):
        self.arama_hata.gizle()
        giris_metni = self.giris.get().strip()
        cikis_metni = self.cikis.get().strip()
        secilen_tip = self.tip.get()

        try:
            if not giris_metni and not cikis_metni:
                tip_filtre = None if secilen_tip == "Tümü" else secilen_tip
                odalar = self.sistem.odalari_getir(tip_filtre)
            else:
                odalar = self.sistem.uygun_odalari_bul(giris_metni, cikis_metni, self.kisi.get(), secilen_tip)
        except Exception as e:
            self.arama_hata.goster(e, pack_kwargs={"padx": 22})
            return

        self.tabloyu_doldur(odalar)
        self._arama_bilgilerini_kopyala()
        if odalar:
            self._oda_onizleme_panelini_guncelle(odalar[0].tip, odalar[0])
        else:
            self.arama_hata.goster(
                "Seçtiğiniz tarih ve kriterlerde müsait oda bulunamadı.",
                baslik="Uygun Oda Yok",
                pack_kwargs={"padx": 22},
            )

    def onay_ozeti_goster(self, oda_no):
        giris_metni = self.rez_giris.get().strip()
        cikis_metni = self.rez_cikis.get().strip()
        detay = self.sistem.ucret_detayi(oda_no, giris_metni, cikis_metni, self.rez_kisi.get().strip(),
                                         self._secili_ekstralar())
        oda = self.sistem.oda_bul(oda_no)
        metin = (f"Oda: {oda}\nGiriş: {giris_metni}   Çıkış: {cikis_metni}\n\n{self._ucret_dokumu(detay)}"
                 "\n\nRezervasyon oluşturulsun mu?")
        return messagebox.askyesno("Rezervasyon Özeti", metin)

    def rezervasyon_yap(self):
        self.rez_hata.gizle()
        if self.secili_oda_no is None:
            self.rez_hata.goster(
                "Önce Odalar ve Arama sekmesinden bir oda seçin.",
                baslik="Oda Seçimi Gerekli",
            )
            return

        try:
            if not self.onay_ozeti_goster(self.secili_oda_no):
                return
            rez = self.sistem.rezervasyon_olustur(
                self.ad.get().strip(),
                self.soyad.get().strip(),
                self.telefon.get().strip(),
                self.secili_oda_no,
                self.rez_giris.get().strip(),
                self.rez_cikis.get().strip(),
                self.rez_kisi.get().strip(),
                self._secili_ekstralar(),
            )
        except Exception as e:
            self.rez_hata.goster(e)
            return

        self._basari_penceresi_goster(rez.rez_no)
        self._rezervasyon_formunu_temizle()
        self._tabloyu_sessiz_yenile()

    def rezervasyon_sorgula(self):
        self.sorgu_hata.gizle()
        rez_no = self.sorgu_no_kutu.get().strip()
        try:
            rez = self.sistem.rezervasyon_bul(rez_no)
        except Exception as e:
            self._sorgu_kartini_temizle()
            self.sorgu_hata.goster(e, pack_kwargs={"padx": 22})
            return

        self._sorgu_kartini_doldur(rez)

    def rezervasyon_iptal_et(self):
        if not self.sorgulanan_rez_no:
            return

        onay = messagebox.askyesno(
            "Emin misiniz?",
            f"{self.sorgulanan_rez_no} numaralı rezervasyon iptal edilecek. Bu işlem geri alınamaz.",
        )
        if not onay:
            return

        try:
            rez = self.sistem.rezervasyon_iptal(self.sorgulanan_rez_no)
        except Exception as e:
            self.sorgu_hata.goster(e)
            return

        self.sorgu_hata.gizle()
        self._sorgu_kartini_doldur(rez)
        self._tabloyu_sessiz_yenile()
        self.sorgu_alt_bilgi.configure(
            text=f"{rez.rez_no} numaralı rezervasyon başarıyla iptal edildi.",
            fg=RENKLER["kirmizi"],
        )

    def _tabloyu_sessiz_yenile(self):
        giris_metni = self.giris.get().strip()
        cikis_metni = self.cikis.get().strip()
        try:
            if giris_metni and cikis_metni:
                odalar = self.sistem.uygun_odalari_bul(giris_metni, cikis_metni, self.kisi.get(), self.tip.get())
            else:
                odalar = self.sistem.odalari_getir()
            self.tabloyu_doldur(odalar)
        except Exception:
            self.tabloyu_doldur(self.sistem.odalari_getir())
