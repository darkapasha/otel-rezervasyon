# Müşterilerin odaları incelediği, uygun oda aradığı, rezervasyon yaptığı,
# rezervasyonunu sorguladığı ve iptal ettiği ekran (MusteriPaneli) bu dosyadadır.
from datetime import date, timedelta   # Varsayılan giriş (yarın) ve çıkış (+3 gün) tarihlerini üretmek için
import tkinter as tk                   # Standart Tkinter arayüz bileşenleri
from tkinter import messagebox, ttk    # Bilgi/onay pencereleri ve tablo (Treeview) + kaydırma çubuğu

from arayuz_ana import BasePanel, hata_goster  # Ortak panel sınıfı ve merkezi hata gösterici
from modeller import ODA_TIPLERI, tarih_yaz    # Oda tipleri listesi ve GG.AA.YYYY tarih biçimleyici
from stil import (                             # Merkezi pastel tema ve modern özel bileşenler
    FONTLAR,
    RENKLER,
    ModernGiris,
    ModernSayac,
    ModernSecici,
)


class MusteriPaneli(BasePanel):
    """Modern özel sekme çubuklu müşteri arayüzü: Odalar ve Arama, Rezervasyon Yap, Rezervasyonum."""

    # Sorgulama kutusunda kullanıcı yazı yazmadan önce görünecek gri ipucu metni
    SORGU_IPUCU = "ANT-1001"

    def __init__(self, uygulama, sistem):
        super().__init__(uygulama, sistem)

        # Kullanıcının tablodan seçtiği oda numarasını burada saklıyoruz (başta seçim yok).
        self.secili_oda_no = None
        # Sorgulama sekmesinde ekranda gösterilen rezervasyon numarasını burada tutuyoruz.
        self.sorgulanan_rez_no = None
        # Modern özel sekmelerin butonlarını, alt çizgilerini ve içerik çerçevelerini tutan listeler
        self._sekme_butonlari = []
        self._sekme_cizgileri = []
        self._sekme_cerceveleri = []
        self._aktif_sekme = 0

        # Üstteki modern taş-vizon başlık şeridini BasePanel'den oluşturuyoruz (sağda ANA SAYFA butonu).
        self.ust_bar("MÜŞTERİ PANELİ")

        # Eski Windows 7 tarzı ttk.Notebook yerine şık, alt çizgili modern sekme çubuğu kuruyoruz.
        self._sekme_cubugu_kur()

        # Üç sekmenin sayfalarını içinde barındıracak ana içerik alanı
        self.sekme_icerik_alani = tk.Frame(self, bg=RENKLER["kum"])
        self.sekme_icerik_alani.pack(fill="both", expand=True, padx=18, pady=(8, 12))

        # Her sekmeyi ayrı bir metotla kuruyoruz ki kod düzenli ve okunaklı olsun.
        self._odalar_sekmesi()
        self._rezervasyon_sekmesi()
        self._sorgu_sekmesi()

        # Başlangıçta ilk sekmeyi (Odalar ve Arama) öne çıkarıyoruz.
        self._sekme_sec(0)

    # =========================================================================
    # MODERN ÖZEL SEKME ÇUBUĞU (Eski ttk.Notebook yerine)
    # =========================================================================
    def _sekme_cubugu_kur(self):
        """Üst barın hemen altına modern, hover efektli ve aktif alt çizgili sekme menüsünü kurar."""
        bar_kapsayici = tk.Frame(self, bg=RENKLER["kart"])
        bar_kapsayici.pack(fill="x")

        # Sekme başlıklarını yan yana dizeceğimiz iç satır
        sekme_satiri = tk.Frame(bar_kapsayici, bg=RENKLER["kart"], padx=18)
        sekme_satiri.pack(fill="x")

        sekme_adlari = ("ODALAR VE ARAMA", "REZERVASYON YAP", "REZERVASYONUM")
        for indeks, baslik in enumerate(sekme_adlari):
            # Her sekme bir kutudan (üstte yazı, altta 3px aktif vurgu çizgisi) oluşur.
            kutu = tk.Frame(sekme_satiri, bg=RENKLER["kart"], cursor="hand2")
            kutu.pack(side="left", padx=(0, 8), pady=(6, 0))

            etiket = tk.Label(
                kutu,
                text=baslik,
                font=FONTLAR["kalin"],
                bg=RENKLER["kart"],
                fg=RENKLER["soluk_yazi"],
                padx=22,
                pady=11,
                cursor="hand2",
            )
            etiket.pack()

            # Aktif sekmenin altında beliren zarif 3 piksel kalınlığında vurgu çizgisi
            alt_cizgi = tk.Frame(kutu, bg=RENKLER["kart"], height=3)
            alt_cizgi.pack(fill="x")

            # Sekmeye tıklandığında ilgili sekmeye geçiş yapar; fare üstüne gelince hafif krem vurgu verir.
            for parca in (kutu, etiket):
                parca.bind("<Button-1>", lambda _e, i=indeks: self._sekme_sec(i))
                parca.bind("<Enter>", lambda _e, i=indeks: self._sekme_hover(i, True))
                parca.bind("<Leave>", lambda _e, i=indeks: self._sekme_hover(i, False))

            self._sekme_butonlari.append((kutu, etiket))
            self._sekme_cizgileri.append(alt_cizgi)

        # Sekme çubuğu ile içerik alanı arasına ince, zarif ayırıcı çizgi
        tk.Frame(bar_kapsayici, bg=RENKLER["gri_kenar"], height=1).pack(fill="x")

    def _sekme_hover(self, indeks, uzerinde_mi):
        """Pasif bir sekmenin üstüne fare gelince yumuşak krem vurgu ve koyu yazı gösterir."""
        if indeks == self._aktif_sekme:
            return
        kutu, etiket = self._sekme_butonlari[indeks]
        arka = RENKLER["gri_acik"] if uzerinde_mi else RENKLER["kart"]
        yazi = RENKLER["yazi"] if uzerinde_mi else RENKLER["soluk_yazi"]
        kutu.configure(bg=arka)
        etiket.configure(bg=arka, fg=yazi)

    def _sekme_sec(self, indeks):
        """Seçilen sekmeyi görsel olarak vurgular ve o sekmenin çerçevesini en öne getirir."""
        self._aktif_sekme = indeks
        for i, ((kutu, etiket), cizgi) in enumerate(zip(self._sekme_butonlari, self._sekme_cizgileri)):
            if i == indeks:
                # Aktif sekme: saf beyaz arka plan, net koyu yazı ve altta belirgin taş-vizon çizgi
                kutu.configure(bg=RENKLER["beyaz"])
                etiket.configure(bg=RENKLER["beyaz"], fg=RENKLER["yazi"])
                cizgi.configure(bg=RENKLER["deniz"])
            else:
                # Pasif sekme: sakin açık krem arka plan ve yumuşak taş grisi yazı
                kutu.configure(bg=RENKLER["kart"])
                etiket.configure(bg=RENKLER["kart"], fg=RENKLER["soluk_yazi"])
                cizgi.configure(bg=RENKLER["kart"])

        if 0 <= indeks < len(self._sekme_cerceveleri):
            self._sekme_cerceveleri[indeks].tkraise()

    def _yeni_sekme_cercevesi(self):
        """Tüm sekmelerin üst üste tam alan kaplaması için yeni bir sekme çerçevesi üretir."""
        cerceve = tk.Frame(self.sekme_icerik_alani, bg=RENKLER["kum"])
        cerceve.place(relx=0, rely=0, relwidth=1, relheight=1)
        self._sekme_cerceveleri.append(cerceve)
        return cerceve

    # =========================================================================
    # SEKME 1: ODALAR VE ARAMA (Görev 2.3)
    # =========================================================================
    def _odalar_sekmesi(self):
        """İlk sekme: modern arama çubuğu, zebra desenli oda tablosu ve seçim butonu."""
        sekme = self._yeni_sekme_cercevesi()

        # Arama formunu çok açık pastel-krem kart içine alarak beyaz arka plandan zarifçe ayırıyoruz.
        arama_karti = tk.Frame(
            sekme,
            bg=RENKLER["kart"],
            highlightbackground=RENKLER["gri_kenar"],
            highlightthickness=1,
            padx=16,
            pady=14,
        )
        arama_karti.pack(fill="x", pady=(6, 10))

        # Kart içinde tüm modern giriş bileşenlerini grid ile hizalayacağımız ayrı iç çerçeve
        form = tk.Frame(arama_karti, bg=RENKLER["kart"])
        form.pack(fill="x")

        # Giriş ve çıkış tarihi kutularını ModernGiris ile oluşturup varsayılan tarihleri dolduruyoruz.
        self.giris = self.etiketli_kutu(form, "Giriş (GG.AA.YYYY)", 0)
        self.cikis = self.etiketli_kutu(form, "Çıkış (GG.AA.YYYY)", 1)
        self._varsayilan_tarihleri_yaz()

        # Tarih kutularında Enter tuşuna basılınca da hemen arama çalışsın.
        self.giris.bind("<Return>", lambda _e: self.ara())
        self.cikis.bind("<Return>", lambda _e: self.ara())

        # Eski Spinbox yerine modern [ -  2  + ] kişi sayısı sayacı
        tk.Label(form, text="Kişi Sayısı", bg=RENKLER["kart"], fg=RENKLER["yazi"], font=FONTLAR["kalin"]).grid(
            row=0, column=2, padx=10, sticky="w"
        )
        self.kisi = ModernSayac(form, min_deger=1, max_deger=6, baslangic=2)
        self.kisi.grid(row=1, column=2, padx=10, pady=5, sticky="w")

        # Eski Combobox yerine özel pastel açılır menülü ModernSecici
        tk.Label(form, text="Oda Tipi", bg=RENKLER["kart"], fg=RENKLER["yazi"], font=FONTLAR["kalin"]).grid(
            row=0, column=3, padx=10, sticky="w"
        )
        self.tip = ModernSecici(form, ("Tümü",) + ODA_TIPLERI, genislik=14)
        self.tip.grid(row=1, column=3, padx=10, pady=5, sticky="w")

        # Ana arama butonu ve filtre sıfırlama butonu (hover'da belirgin koyulaşırlar)
        self.buton(
            form,
            "UYGUN ODA ARA",
            self.ara,
            renk=RENKLER["portakal"],
            hover_renk=RENKLER["portakal_koyu"],
        ).grid(row=1, column=4, padx=(14, 6), pady=5)

        self.buton(
            form,
            "TÜMÜNÜ GÖSTER",
            self.tumunu_goster,
            renk=RENKLER["deniz"],
            hover_renk=RENKLER["deniz_koyu"],
        ).grid(row=1, column=5, padx=6, pady=5)

        # --- Oda Tablosu (Treeview) ve Dikey Kaydırma Çubuğu ---
        tablo_karti = tk.Frame(
            sekme,
            bg=RENKLER["beyaz"],
            highlightbackground=RENKLER["gri_kenar"],
            highlightthickness=1,
            padx=1,
            pady=1,
        )
        tablo_karti.pack(fill="both", expand=True, pady=(2, 8))

        kolonlar = ("no", "tip", "kapasite", "fiyat")
        self.tablo = ttk.Treeview(tablo_karti, columns=kolonlar, show="headings", height=10)
        basliklar = ("ODA NO", "ODA TİPİ", "KAPASİTE", "GECELİK FİYAT")
        genislikler = (120, 250, 150, 190)
        for kolon, baslik, genislik in zip(kolonlar, basliklar, genislikler):
            self.tablo.heading(kolon, text=baslik)
            self.tablo.column(kolon, anchor="center", width=genislik)

        # Zebra görünümü: satırlar rahat okunsun diye bir saf beyaz bir çok açık krem olur.
        self.tablo.tag_configure("acik", background=RENKLER["beyaz"])
        self.tablo.tag_configure("koyu", background=RENKLER["gri_acik"])

        # Tablodan oda seçilince kart güncellenir; çift tıklanınca rezervasyon sekmesine geçilir.
        self.tablo.bind("<<TreeviewSelect>>", self._oda_secildi)
        self.tablo.bind("<Double-1>", lambda _e: self._rezervasyona_gec())

        kaydirma = ttk.Scrollbar(tablo_karti, orient="vertical", command=self.tablo.yview)
        self.tablo.configure(yscrollcommand=kaydirma.set)
        self.tablo.pack(side="left", fill="both", expand=True)
        kaydirma.pack(side="right", fill="y")

        # --- Alt Şerit: Solda listelenen oda sayısı, sağda rezervasyona geçiş butonu ---
        alt_cubuk = tk.Frame(sekme, bg=RENKLER["kum"])
        alt_cubuk.pack(fill="x", pady=(2, 4))

        self.bilgi_etiketi = tk.Label(
            alt_cubuk,
            text="",
            bg=RENKLER["kum"],
            fg=RENKLER["soluk_yazi"],
            font=FONTLAR["normal"],
            anchor="w",
        )
        self.bilgi_etiketi.pack(side="left")

        gecis_btn = self.buton(
            alt_cubuk,
            "BU ODAYI SEÇ VE REZERVASYONA GEÇ  →",
            self._rezervasyona_gec,
            renk=RENKLER["portakal"],
            hover_renk=RENKLER["portakal_koyu"],
        )
        gecis_btn.configure(padx=22, pady=9)
        gecis_btn.pack(side="right")

    # =========================================================================
    # SEKME 2: REZERVASYON YAP (Görev 2.4)
    # =========================================================================
    def _rezervasyon_sekmesi(self):
        """İkinci sekme: solda Seçilen Oda kartı, sağda modern müşteri formu ve canlı ücret önizlemesi."""
        sekme = self._yeni_sekme_cercevesi()

        govde = tk.Frame(sekme, bg=RENKLER["kum"])
        govde.pack(fill="both", expand=True, pady=(6, 4))

        # --- SOL TARAF: Seçilen Oda Bilgi Kartı ---
        sol_kart = tk.Frame(
            govde,
            bg=RENKLER["kart"],
            highlightbackground=RENKLER["gri_kenar"],
            highlightthickness=1,
            width=295,
        )
        sol_kart.pack(side="left", fill="y", padx=(0, 16))
        sol_kart.pack_propagate(False)  # Kart genişliği sabit kalsın, içerik değişince kaymasın

        kart_baslik = tk.Frame(sol_kart, bg=RENKLER["deniz"], padx=16, pady=12)
        kart_baslik.pack(fill="x")
        tk.Label(
            kart_baslik,
            text="SEÇİLEN ODA",
            font=FONTLAR["alt_baslik"],
            bg=RENKLER["deniz"],
            fg=RENKLER["beyaz"],
        ).pack(anchor="w")

        kart_icerik = tk.Frame(sol_kart, bg=RENKLER["kart"], padx=16, pady=14)
        kart_icerik.pack(fill="x")

        self.kart_oda_no = self._kart_satiri(kart_icerik, "Oda No:", 0)
        self.kart_tip = self._kart_satiri(kart_icerik, "Oda Tipi:", 1)
        self.kart_kapasite = self._kart_satiri(kart_icerik, "Kapasite:", 2)
        self.kart_fiyat = self._kart_satiri(kart_icerik, "Gecelik Fiyat:", 3)

        # Kartın altında kullanıcıyı yönlendiren pastel krem bilgilendirme kutusu
        durum_kutusu = tk.Frame(
            sol_kart,
            bg=RENKLER["deniz_acik"],
            highlightbackground=RENKLER["gri_kenar"],
            highlightthickness=1,
            padx=12,
            pady=10,
        )
        durum_kutusu.pack(fill="x", padx=14, pady=(8, 12))

        self.kart_durum = tk.Label(
            durum_kutusu,
            text="Odalar ve Arama sekmesinden bir oda seçin.",
            bg=RENKLER["deniz_acik"],
            fg=RENKLER["yazi"],
            font=FONTLAR["kucuk"],
            wraplength=240,
            justify="left",
        )
        self.kart_durum.pack(anchor="w")

        # --- SAĞ TARAF: Müşteri Bilgileri Formu ve Canlı Ücret Önizlemesi ---
        sag_alan = tk.Frame(
            govde,
            bg=RENKLER["kart"],
            highlightbackground=RENKLER["gri_kenar"],
            highlightthickness=1,
            padx=22,
            pady=18,
        )
        sag_alan.pack(side="left", fill="both", expand=True)

        tk.Label(
            sag_alan,
            text="REZERVASYON BİLGİLERİ",
            font=FONTLAR["alt_baslik"],
            bg=RENKLER["kart"],
            fg=RENKLER["yazi"],
        ).pack(anchor="w", pady=(0, 14))

        form_kutu = tk.Frame(sag_alan, bg=RENKLER["kart"])
        form_kutu.pack(fill="x")

        # Müşteri iletişim bilgileri (ModernGiris kutuları)
        self.ad = self._form_satiri(form_kutu, "Ad:", 0, 0)
        self.soyad = self._form_satiri(form_kutu, "Soyad:", 0, 2)
        self.telefon = self._form_satiri(form_kutu, "Telefon (05...):", 1, 0)

        # Kişi sayısı (modern [ -  2  + ] sayacı; arama formundan kopyalanır, burada da değiştirilebilir)
        tk.Label(form_kutu, text="Kişi Sayısı:", bg=RENKLER["kart"], fg=RENKLER["yazi"], font=FONTLAR["kalin"]).grid(
            row=1, column=2, padx=(18, 8), pady=9, sticky="w"
        )
        self.rez_kisi = ModernSayac(form_kutu, min_deger=1, max_deger=6, baslangic=2)
        self.rez_kisi.grid(row=1, column=3, padx=6, pady=9, sticky="w")

        # Giriş ve çıkış tarihleri
        self.rez_giris = self._form_satiri(form_kutu, "Giriş (GG.AA.YYYY):", 2, 0)
        self.rez_cikis = self._form_satiri(form_kutu, "Çıkış (GG.AA.YYYY):", 2, 2)

        # Kullanıcı tarih yazdıkça veya kutudan çıkınca canlı ücret önizlemesi anında yenilenir.
        self.rez_giris.bind("<KeyRelease>", self._ucret_onizleme_guncelle)
        self.rez_cikis.bind("<KeyRelease>", self._ucret_onizleme_guncelle)
        self.rez_giris.bind("<FocusOut>", self._ucret_onizleme_guncelle)
        self.rez_cikis.bind("<FocusOut>", self._ucret_onizleme_guncelle)

        # --- Canlı Ücret Önizleme Kutusu ---
        onizleme_kutu = tk.Frame(
            sag_alan,
            bg=RENKLER["deniz_acik"],
            highlightbackground=RENKLER["deniz"],
            highlightthickness=1,
            padx=16,
            pady=12,
        )
        onizleme_kutu.pack(fill="x", pady=(18, 16))

        tk.Label(
            onizleme_kutu,
            text="CANLI ÜCRET ÖNİZLEMESİ",
            bg=RENKLER["deniz_acik"],
            fg=RENKLER["soluk_yazi"],
            font=FONTLAR["kucuk"],
        ).pack(anchor="w")

        self.onizleme_etiketi = tk.Label(
            onizleme_kutu,
            text="",
            bg=RENKLER["deniz_acik"],
            fg=RENKLER["yazi"],
            font=FONTLAR["alt_baslik"],
            anchor="w",
            justify="left",
        )
        self.onizleme_etiketi.pack(fill="x", pady=(4, 0))

        # --- Alt Buton Alanı ---
        buton_kutu = tk.Frame(sag_alan, bg=RENKLER["kart"])
        buton_kutu.pack(fill="x", pady=(6, 0))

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

    # =========================================================================
    # SEKME 3: REZERVASYONUM — SORGULAMA VE İPTAL (Görev 2.5)
    # =========================================================================
    def _sorgu_sekmesi(self):
        """Üçüncü sekme: rezervasyon numarasıyla sorgulama, bilgi kartı ve onaylı iptal işlemi."""
        sekme = self._yeni_sekme_cercevesi()

        merkez = tk.Frame(sekme, bg=RENKLER["kum"])
        merkez.pack(fill="both", expand=True, padx=36, pady=(6, 4))

        # --- Üst Kart: Rezervasyon Numarası Arama Kutusu ---
        sorgu_karti = tk.Frame(
            merkez,
            bg=RENKLER["kart"],
            highlightbackground=RENKLER["gri_kenar"],
            highlightthickness=1,
            padx=22,
            pady=16,
        )
        sorgu_karti.pack(fill="x", pady=(0, 14))

        tk.Label(
            sorgu_karti,
            text="REZERVASYON SORGULAMA",
            font=FONTLAR["alt_baslik"],
            bg=RENKLER["kart"],
            fg=RENKLER["yazi"],
        ).pack(anchor="w", pady=(0, 4))

        tk.Label(
            sorgu_karti,
            text="Rezervasyon numaranızı girip Sorgula butonuna basın veya Enter tuşunu kullanın.",
            font=FONTLAR["kucuk"],
            bg=RENKLER["kart"],
            fg=RENKLER["soluk_yazi"],
        ).pack(anchor="w", pady=(0, 12))

        arama_satiri = tk.Frame(sorgu_karti, bg=RENKLER["kart"])
        arama_satiri.pack(fill="x")

        tk.Label(
            arama_satiri,
            text="Rezervasyon No:",
            font=FONTLAR["kalin"],
            bg=RENKLER["kart"],
            fg=RENKLER["yazi"],
        ).pack(side="left", padx=(0, 12))

        # Dahili gri "ANT-1001" ipuçlu modern giriş kutusu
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

        # --- Alt Kart: Bulunan Rezervasyonun Detay Bilgi Kartı ---
        bilgi_karti = tk.Frame(
            merkez,
            bg=RENKLER["kart"],
            highlightbackground=RENKLER["gri_kenar"],
            highlightthickness=1,
        )
        bilgi_karti.pack(fill="both", expand=True)

        kart_ust = tk.Frame(bilgi_karti, bg=RENKLER["deniz"], padx=18, pady=11)
        kart_ust.pack(fill="x")

        tk.Label(
            kart_ust,
            text="REZERVASYON DETAYLARI",
            font=FONTLAR["alt_baslik"],
            bg=RENKLER["deniz"],
            fg=RENKLER["beyaz"],
        ).pack(side="left")

        self.sorgu_rozet = tk.Label(
            kart_ust,
            text="Sorgu bekleniyor",
            font=FONTLAR["kalin"],
            bg=RENKLER["deniz_acik"],
            fg=RENKLER["yazi"],
            padx=12,
            pady=3,
        )
        self.sorgu_rozet.pack(side="right")

        kart_icerik = tk.Frame(bilgi_karti, bg=RENKLER["kart"], padx=22, pady=16)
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

        kart_alt = tk.Frame(bilgi_karti, bg=RENKLER["gri_acik"], padx=18, pady=12)
        kart_alt.pack(fill="x", side="bottom")

        self.sorgu_alt_bilgi = tk.Label(
            kart_alt,
            text="Bilgilerini görmek istediğiniz rezervasyon numarasını yukarıya yazın.",
            font=FONTLAR["kucuk"],
            bg=RENKLER["gri_acik"],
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
        self.iptal_btn.configure(padx=20, pady=8)
        self.iptal_btn.pack(side="right")
        self._iptal_butonunu_ayarla(False)

    # =========================================================================
    # YARDIMCI BİLEŞEN OLUŞTURUCULAR
    # =========================================================================
    def etiketli_kutu(self, ebeveyn, yazi, sutun):
        """Arama satırında üstte başlık, altta modern giriş kutusu olan ikiliyi kurar."""
        arkaplan = ebeveyn.cget("bg")
        tk.Label(ebeveyn, text=yazi, bg=arkaplan, fg=RENKLER["yazi"], font=FONTLAR["kalin"]).grid(
            row=0, column=sutun, padx=8, sticky="w"
        )
        kutu = ModernGiris(ebeveyn, width=13)
        kutu.grid(row=1, column=sutun, padx=8, pady=5, sticky="w")
        return kutu

    def _kart_satiri(self, ebeveyn, baslik, satir):
        """Seçilen Oda kartındaki başlık ve değer etiketi ikilisini oluşturur."""
        arkaplan = ebeveyn.cget("bg")
        tk.Label(
            ebeveyn,
            text=baslik,
            bg=arkaplan,
            fg=RENKLER["soluk_yazi"],
            font=FONTLAR["normal"],
        ).grid(row=satir, column=0, sticky="w", pady=7, padx=(0, 10))

        deger = tk.Label(
            ebeveyn,
            text="-",
            bg=arkaplan,
            fg=RENKLER["yazi"],
            font=FONTLAR["kalin"],
        )
        deger.grid(row=satir, column=1, sticky="w", pady=7)
        return deger

    def _form_satiri(self, ebeveyn, yazi, satir, sutun):
        """Rezervasyon formundaki etiket ve modern giriş kutusu ikilisini oluşturur."""
        arkaplan = ebeveyn.cget("bg")
        sol_bosluk = 18 if sutun > 0 else 0
        tk.Label(ebeveyn, text=yazi, bg=arkaplan, fg=RENKLER["yazi"], font=FONTLAR["kalin"]).grid(
            row=satir, column=sutun, padx=(sol_bosluk, 8), pady=9, sticky="w"
        )
        kutu = ModernGiris(ebeveyn, width=15)
        kutu.grid(row=satir, column=sutun + 1, padx=6, pady=9, sticky="w")
        return kutu

    def _sorgu_satiri(self, ebeveyn, baslik, satir, sutun):
        """Rezervasyonum sekmesindeki bilgi kartının bir etiket + değer ikilisini oluşturur."""
        arkaplan = ebeveyn.cget("bg")
        sol_bosluk = 28 if sutun > 0 else 0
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
        """Sayısal tutarı Türk lirası alışkanlığına uygun '12.500 TL' biçimine çevirir."""
        return f"{tutar:,.0f} TL".replace(",", ".")

    def _varsayilan_tarihleri_yaz(self):
        """Kullanıcıya kolaylık olsun diye giriş kutusuna yarını, çıkış kutusuna 3 gün sonrasını yazar."""
        yarin = date.today() + timedelta(days=1)
        uc_gun_sonra = date.today() + timedelta(days=3)
        self.giris.delete(0, "end")
        self.giris.insert(0, tarih_yaz(yarin))
        self.cikis.delete(0, "end")
        self.cikis.insert(0, tarih_yaz(uc_gun_sonra))

    def _arama_bilgilerini_kopyala(self):
        """Arama sekmesindeki tarih ve kişi sayısını rezervasyon formuna otomatik aktarır."""
        self.rez_giris.delete(0, "end")
        self.rez_giris.insert(0, self.giris.get().strip())
        self.rez_cikis.delete(0, "end")
        self.rez_cikis.insert(0, self.cikis.get().strip())
        self.rez_kisi.delete(0, "end")
        self.rez_kisi.insert(0, self.kisi.get().strip() or "1")

    def _secili_oda_kartini_sifirla(self):
        """Seçili oda olmadığında soldaki oda kartını ve canlı ücret önizlemesini temizler."""
        self.secili_oda_no = None
        self.kart_oda_no.configure(text="-")
        self.kart_tip.configure(text="-")
        self.kart_kapasite.configure(text="-")
        self.kart_fiyat.configure(text="-")
        self.kart_durum.configure(text="Odalar ve Arama sekmesinden bir oda seçin.", fg=RENKLER["yazi"])
        self.onizleme_etiketi.configure(text="")

    def _rezervasyon_formunu_temizle(self):
        """Rezervasyon tamamlandıktan sonra müşteri giriş alanlarını ve oda seçimini temizler."""
        self.ad.delete(0, "end")
        self.soyad.delete(0, "end")
        self.telefon.delete(0, "end")
        self._secili_oda_kartini_sifirla()

    # =========================================================================
    # SORGU KARTI YÖNETİMİ
    # =========================================================================
    def _iptal_butonunu_ayarla(self, etkin):
        """İptal butonunu aktif/pasif duruma göre hem işlevsel hem görsel olarak günceller."""
        if etkin:
            self.iptal_btn.configure(state="normal", bg=RENKLER["kirmizi"], cursor="hand2")
        else:
            self.iptal_btn.configure(state="disabled", bg=RENKLER["pasif_buton"], cursor="arrow")

    def _sorgu_kartini_temizle(self):
        """Sorgulama kartındaki tüm alanları sıfırlar ve iptal butonunu pasifleştirir."""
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
        ):
            etiket.configure(text="-")

        self.sorgu_durum.configure(text="-", fg=RENKLER["yazi"])
        self.sorgu_rozet.configure(text="Sorgu bekleniyor", bg=RENKLER["deniz_acik"], fg=RENKLER["yazi"])
        self.sorgu_alt_bilgi.configure(
            text="Bilgilerini görmek istediğiniz rezervasyon numarasını yukarıya yazın."
        )
        self._iptal_butonunu_ayarla(False)

    def _sorgu_kartini_doldur(self, rez):
        """Bulunan Rezervasyon nesnesinin tüm bilgilerini sorgulama kartına yazar."""
        self.sorgulanan_rez_no = rez.rez_no

        try:
            oda = self.sistem.oda_bul(rez.oda_no)
            oda_metni = f"Oda {oda.oda_no} ({oda.tip})"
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

        if rez.aktif_mi:
            self.sorgu_durum.configure(text="AKTİF", fg=RENKLER["yesil"])
            self.sorgu_rozet.configure(text="  AKTİF  ", bg=RENKLER["yesil_acik"], fg=RENKLER["yesil"])
            self.sorgu_alt_bilgi.configure(text="Bu rezervasyon aktif durumda. İsterseniz iptal edebilirsiniz.")
            self._iptal_butonunu_ayarla(True)
        else:
            self.sorgu_durum.configure(text="İPTAL EDİLDİ", fg=RENKLER["kirmizi"])
            self.sorgu_rozet.configure(text="  İPTAL EDİLDİ  ", bg=RENKLER["kirmizi_acik"], fg=RENKLER["kirmizi"])
            self.sorgu_alt_bilgi.configure(text="Bu rezervasyon daha önce iptal edilmiştir.")
            self._iptal_butonunu_ayarla(False)

    # =========================================================================
    # OLAY İŞLEYİCİLER VE ANA İŞ AKIŞLARI
    # =========================================================================
    def _oda_secildi(self, _olay=None):
        """Tablodan bir satır seçilince o odanın bilgilerini soldaki karta yükler."""
        secili = self.tablo.selection()
        if not secili:
            return
        oda_no = self.tablo.item(secili[0])["values"][0]
        try:
            oda = self.sistem.oda_bul(oda_no)
        except Exception as e:
            hata_goster(e)
            return

        self.secili_oda_no = oda.oda_no
        self.kart_oda_no.configure(text=str(oda.oda_no))
        self.kart_tip.configure(text=oda.tip)
        self.kart_kapasite.configure(text=f"{oda.kapasite} Kişi")
        self.kart_fiyat.configure(text=self._para_yaz(oda.fiyat))
        self.kart_durum.configure(
            text="Oda seçildi! Sağdaki formu doldurup rezervasyonu tamamlayabilirsiniz.",
            fg=RENKLER["yesil"],
        )
        self._arama_bilgilerini_kopyala()
        self._ucret_onizleme_guncelle()

    def _rezervasyona_gec(self):
        """Tabloda oda seçiliyse Rezervasyon Yap sekmesine geçer; seçili değilse uyarır."""
        secili = self.tablo.selection()
        if not secili:
            messagebox.showwarning("Uyarı", "Önce tablodan bir oda seçin.")
            return
        self._oda_secildi()
        self._sekme_sec(1)

    def _ucret_onizleme_guncelle(self, _olay=None):
        """Rezervasyon formundaki tarihler geçerliyse canlı olarak ücret özetini hesaplayıp yazar."""
        if self.secili_oda_no is None:
            self.onizleme_etiketi.configure(text="")
            return

        giris_metni = self.rez_giris.get().strip()
        cikis_metni = self.rez_cikis.get().strip()
        if not giris_metni or not cikis_metni:
            self.onizleme_etiketi.configure(text="")
            return

        try:
            gece, ara_toplam, indirim, toplam = self.sistem.ucret_hesapla(
                self.secili_oda_no, giris_metni, cikis_metni
            )
            oda = self.sistem.oda_bul(self.secili_oda_no)
        except Exception:
            self.onizleme_etiketi.configure(text="")
            return

        if indirim:
            metin = (
                f"{gece} gece x {self._para_yaz(oda.fiyat)} = {self._para_yaz(ara_toplam)}\n"
                f"Uzun konaklama indirimi: -{self._para_yaz(indirim)}   |   Toplam: {self._para_yaz(toplam)}"
            )
        else:
            metin = f"{gece} gece x {self._para_yaz(oda.fiyat)} = {self._para_yaz(toplam)}"
        self.onizleme_etiketi.configure(text=metin)

    def _basari_penceresi_goster(self, rez_no):
        """Rezervasyon oluşturulduğunda rezervasyon numarasını büyük gösteren şık bilgi penceresi açar."""
        pencere = tk.Toplevel(self)
        pencere.title("Rezervasyon Alındı")
        pencere.configure(bg=RENKLER["kum"])
        pencere.resizable(False, False)
        pencere.transient(self.uygulama)
        pencere.grab_set()

        genislik, yukseklik = 440, 255
        ana_x = self.uygulama.winfo_rootx()
        ana_y = self.uygulama.winfo_rooty()
        x = ana_x + max(0, (self.uygulama.winfo_width() - genislik) // 2)
        y = ana_y + max(0, (self.uygulama.winfo_height() - yukseklik) // 2)
        pencere.geometry(f"{genislik}x{yukseklik}+{x}+{y}")

        kart = tk.Frame(
            pencere,
            bg=RENKLER["kart"],
            highlightbackground=RENKLER["gri_kenar"],
            highlightthickness=1,
            padx=20,
            pady=18,
        )
        kart.pack(fill="both", expand=True, padx=16, pady=16)

        tk.Label(
            kart,
            text="Rezervasyonunuz alındı!",
            font=FONTLAR["baslik"],
            bg=RENKLER["kart"],
            fg=RENKLER["yesil"],
        ).pack(pady=(2, 8))

        tk.Label(
            kart,
            text="Rezervasyon numaranız:",
            font=FONTLAR["normal"],
            bg=RENKLER["kart"],
            fg=RENKLER["yazi"],
        ).pack()

        tk.Label(
            kart,
            text=f"  {rez_no}  ",
            font=FONTLAR["buyuk_sayi"],
            bg=RENKLER["deniz_acik"],
            fg=RENKLER["deniz"],
            pady=4,
        ).pack(pady=8)

        tk.Label(
            kart,
            text="Lütfen sorgulama ve iptal işlemleri için bu numarayı not alın.",
            font=FONTLAR["kucuk"],
            bg=RENKLER["kart"],
            fg=RENKLER["soluk_yazi"],
        ).pack(pady=(0, 12))

        self.buton(kart, "TAMAM", pencere.destroy).pack()

    def tabloyu_doldur(self, odalar):
        """Oda listesini tabloya basar; öncesinde mutlaka eski satırları temizler."""
        self.tablo.delete(*self.tablo.get_children())
        for indeks, oda in enumerate(odalar):
            etiket = "acik" if indeks % 2 == 0 else "koyu"
            self.tablo.insert(
                "",
                "end",
                values=(oda.oda_no, oda.tip, f"{oda.kapasite} Kişi", self._para_yaz(oda.fiyat)),
                tags=(etiket,),
            )
        self.bilgi_etiketi.configure(text=f"{len(odalar)} oda listeleniyor.")

    def yenile(self):
        """Müşteri paneli her açıldığında tüm sekmeleri temizler ve güncel oda listesini yükler."""
        self._varsayilan_tarihleri_yaz()
        self.tip.current(0)
        self._rezervasyon_formunu_temizle()
        self._arama_bilgilerini_kopyala()
        self.sorgu_no_kutu.ipucu_goster()
        self._sorgu_kartini_temizle()
        self.tabloyu_doldur(self.sistem.odalari_getir())

    def tumunu_goster(self):
        """Oda tipi filtresini sıfırlayıp tüm odaları yeniden listeler."""
        self.tip.current(0)
        self.tabloyu_doldur(self.sistem.odalari_getir())

    def ara(self):
        """Tarihler boşsa oda tipine göre filtreler, doluysa uygun odaları sistemden sorgular."""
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
            hata_goster(e)
            return

        self.tabloyu_doldur(odalar)
        self._arama_bilgilerini_kopyala()
        if not odalar:
            messagebox.showinfo("Sonuç", "Bu tarihlerde uygun oda yok.")

    def onay_ozeti_goster(self, oda_no):
        """Rezervasyonu kaydetmeden önce ücret özetini gösterir; kullanıcı Evet derse True döner."""
        giris_metni = self.rez_giris.get().strip()
        cikis_metni = self.rez_cikis.get().strip()
        gece, ara_toplam, indirim, toplam = self.sistem.ucret_hesapla(oda_no, giris_metni, cikis_metni)
        oda = self.sistem.oda_bul(oda_no)

        metin = (
            f"Oda: {oda}\n"
            f"Giriş: {giris_metni}   Çıkış: {cikis_metni}\n"
            f"Gece: {gece}   Gecelik: {self._para_yaz(oda.fiyat)}\n"
        )
        if indirim:
            metin += f"Ara toplam: {self._para_yaz(ara_toplam)}\n7+ gece indirimi: -{self._para_yaz(indirim)}\n"
        metin += f"TOPLAM: {self._para_yaz(toplam)}\n\nRezervasyon oluşturulsun mu?"
        return messagebox.askyesno("Rezervasyon Özeti", metin)

    def rezervasyon_yap(self):
        """Seçilen oda ve formdaki bilgilerle onay alıp sistem üzerinden rezervasyon oluşturur."""
        if self.secili_oda_no is None:
            messagebox.showwarning("Uyarı", "Önce Odalar ve Arama sekmesinden bir oda seçin.")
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
            )
        except Exception as e:
            hata_goster(e)
            return

        self._basari_penceresi_goster(rez.rez_no)
        self._rezervasyon_formunu_temizle()
        self._tabloyu_sessiz_yenile()

    def rezervasyon_sorgula(self):
        """Girilen rezervasyon numarasını sistemde arar; bulursa kartı doldurur, bulamazsa temizler."""
        rez_no = self.sorgu_no_kutu.get().strip()
        try:
            rez = self.sistem.rezervasyon_bul(rez_no)
        except Exception as e:
            self._sorgu_kartini_temizle()
            hata_goster(e)
            return

        self._sorgu_kartini_doldur(rez)

    def rezervasyon_iptal_et(self):
        """Ekranda açık olan aktif rezervasyonu kullanıcı onayından sonra iptal eder."""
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
            hata_goster(e)
            return

        self._sorgu_kartini_doldur(rez)
        self._tabloyu_sessiz_yenile()
        messagebox.showinfo("İptal Edildi", f"{rez.rez_no} numaralı rezervasyon başarıyla iptal edildi.")

    def _tabloyu_sessiz_yenile(self):
        """Rezervasyon oluşturma veya iptal sonrası oda tablosunu ek uyarı açmadan yeniler."""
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
