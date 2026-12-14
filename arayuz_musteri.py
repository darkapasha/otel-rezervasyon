# müşterilerin oda aradığı rezervasyon yaptığı ve sorguladığı ekran
from datetime import date, timedelta
import tkinter as tk
from tkinter import messagebox, ttk

from arayuz_ana import BasePanel, hata_goster
from modeller import ODA_TIPLERI, tarih_yaz
from stil import FONTLAR, RENKLER


class MusteriPaneli(BasePanel):
    def __init__(self, uygulama, sistem):
        super().__init__(uygulama, sistem)
        # şu an hangi odanın seçili olduğunu burada tutuyoruz başta hiçbiri seçili değil
        self.secili_oda_no = None

        # üstteki mavi başlık şeridini BasePanel içinden çağırıyoruz
        self.ust_bar("Müşteri Paneli")

        # üç sekmeyi içinde tutacak sekme yapısı
        self.sekmeler = ttk.Notebook(self)
        self.sekmeler.pack(fill="both", expand=True, padx=16, pady=12)

        # her sekmeyi ayrı metotla kuruyoruz
        self._odalar_sekmesi()
        self._rezervasyon_sekmesi()
        self._sorgu_sekmesi()

    def _odalar_sekmesi(self):
        # ilk sekme olan odalar ve arama ekranını kuruyor
        sekme = tk.Frame(self.sekmeler, bg=RENKLER["kum"])
        self.sekmeler.add(sekme, text="Odalar ve Arama")

        # üstteki tarih kişi ve oda tipi arama çubuğu
        form = tk.Frame(sekme, bg=RENKLER["kum"])
        form.pack(fill="x", padx=12, pady=(12, 8))

        self.giris = self.etiketli_kutu(form, "Giriş (GG.AA.YYYY)", 0)
        self.cikis = self.etiketli_kutu(form, "Çıkış (GG.AA.YYYY)", 1)
        self._varsayilan_tarihleri_yaz()

        # kişi sayısını 1 ile 6 arasında seçmek için yukarı aşağı ok tuşlu kutu
        tk.Label(form, text="Kişi Sayısı", bg=RENKLER["kum"], fg=RENKLER["yazi"], font=FONTLAR["normal"]).grid(
            row=0, column=2, padx=6, sticky="w"
        )
        self.kisi = tk.Spinbox(form, from_=1, to=6, width=6, font=FONTLAR["normal"])
        self.kisi.delete(0, "end")
        self.kisi.insert(0, "2")
        self.kisi.grid(row=1, column=2, padx=6, pady=4, sticky="w")

        # oda tipini seçmek için açılır liste readonly yaptık ki kullanıcı kafasına göre yazı yazamasın
        tk.Label(form, text="Oda Tipi", bg=RENKLER["kum"], fg=RENKLER["yazi"], font=FONTLAR["normal"]).grid(
            row=0, column=3, padx=6, sticky="w"
        )
        self.tip = ttk.Combobox(form, values=("Tümü",) + ODA_TIPLERI, state="readonly", width=15, font=FONTLAR["normal"])
        self.tip.current(0)
        self.tip.grid(row=1, column=3, padx=6, pady=4)

        # arama ve sıfırlama butonları
        self.buton(form, "Uygun Oda Ara", self.ara).grid(row=1, column=4, padx=(12, 6), pady=4)
        self.buton(form, "Tümünü Göster", self.tumunu_goster).grid(row=1, column=5, padx=6, pady=4)

        # odaların listeleneceği tablo ve yanındaki kaydırma çubuğu
        kutu = tk.Frame(sekme, bg=RENKLER["kum"])
        kutu.pack(fill="both", expand=True, padx=12, pady=(6, 4))

        kolonlar = ("no", "tip", "kapasite", "fiyat")
        self.tablo = ttk.Treeview(kutu, columns=kolonlar, show="headings", height=12)
        basliklar = ("Oda No", "Oda Tipi", "Kapasite", "Gecelik Fiyat")
        genislikler = (120, 220, 120, 180)
        for kolon, baslik, genislik in zip(kolonlar, basliklar, genislikler):
            self.tablo.heading(kolon, text=baslik)
            self.tablo.column(kolon, anchor="center", width=genislik)

        # satırlar zebra gibi bir açık bir koyu görünsün diye iki etiket tanımlıyoruz
        self.tablo.tag_configure("acik", background=RENKLER["beyaz"])
        self.tablo.tag_configure("koyu", background=RENKLER["gri_acik"])

        # tablodan bir satır seçilince hemen seçilen oda kartını güncellemesi için olayı bağlıyoruz
        self.tablo.bind("<<TreeviewSelect>>", self._oda_secildi)

        # tablonun sağındaki kaydırma çubuğunu tabloya bağlıyoruz
        kaydirma = ttk.Scrollbar(kutu, orient="vertical", command=self.tablo.yview)
        self.tablo.configure(yscrollcommand=kaydirma.set)
        self.tablo.pack(side="left", fill="both", expand=True)
        kaydirma.pack(side="right", fill="y")

        # tablonun altında solda oda sayısı sağda rezervasyona geçme butonu dursun
        alt_cubuk = tk.Frame(sekme, bg=RENKLER["kum"])
        alt_cubuk.pack(fill="x", padx=12, pady=(4, 10))

        self.bilgi_etiketi = tk.Label(
            alt_cubuk,
            text="",
            bg=RENKLER["kum"],
            fg=RENKLER["soluk_yazi"],
            font=FONTLAR["normal"],
            anchor="w",
        )
        self.bilgi_etiketi.pack(side="left")

        self.buton(alt_cubuk, "Bu Odayı Seç ve Rezervasyona Geç", self._rezervasyona_gec).pack(side="right")

    def _rezervasyon_sekmesi(self):
        # ikinci sekme olan rezervasyon yapma ekranını sol kart ve sağ form olarak ikiye bölüyoruz
        sekme = tk.Frame(self.sekmeler, bg=RENKLER["kum"])
        self.sekmeler.add(sekme, text="Rezervasyon Yap")

        govde = tk.Frame(sekme, bg=RENKLER["kum"])
        govde.pack(fill="both", expand=True, padx=16, pady=16)

        # sol tarafta seçilen odanın bilgilerini gösteren beyaz kart
        sol_kart = tk.Frame(
            govde,
            bg=RENKLER["beyaz"],
            highlightbackground=RENKLER["gri_kenar"],
            highlightthickness=1,
            width=320,
        )
        sol_kart.pack(side="left", fill="y", padx=(0, 16))
        # kart kendi genişliğini korusun içindeki yazıya göre daralmasın
        sol_kart.pack_propagate(False)

        # kartın üstündeki deniz mavisi başlık şeridi
        kart_baslik = tk.Frame(sol_kart, bg=RENKLER["deniz"], padx=14, pady=10)
        kart_baslik.pack(fill="x")
        tk.Label(
            kart_baslik,
            text="Seçilen Oda",
            font=FONTLAR["alt_baslik"],
            bg=RENKLER["deniz"],
            fg=RENKLER["beyaz"],
        ).pack(anchor="w")

        # oda detaylarını iki sütunlu düzenli halde göstereceğimiz alan
        kart_icerik = tk.Frame(sol_kart, bg=RENKLER["beyaz"], padx=16, pady=16)
        kart_icerik.pack(fill="x")

        # her bilgi satırını oluşturup değer etiketlerini self ile saklıyoruz ki oda seçilince değiştirebilelim
        self.kart_oda_no = self._kart_satiri(kart_icerik, "Oda No:", 0)
        self.kart_tip = self._kart_satiri(kart_icerik, "Oda Tipi:", 1)
        self.kart_kapasite = self._kart_satiri(kart_icerik, "Kapasite:", 2)
        self.kart_fiyat = self._kart_satiri(kart_icerik, "Gecelik Fiyat:", 3)

        self.kart_durum = tk.Label(
            sol_kart,
            text="Odalar ve Arama sekmesinden bir oda seçin.",
            bg=RENKLER["beyaz"],
            fg=RENKLER["soluk_yazi"],
            font=FONTLAR["kucuk"],
            wraplength=280,
            justify="left",
        )
        self.kart_durum.pack(anchor="w", padx=16, pady=(6, 12))

        # sağ tarafta müşteri bilgileri ve tarih giriş formu
        sag_alan = tk.Frame(
            govde,
            bg=RENKLER["beyaz"],
            highlightbackground=RENKLER["gri_kenar"],
            highlightthickness=1,
            padx=20,
            pady=16,
        )
        sag_alan.pack(side="left", fill="both", expand=True)

        tk.Label(
            sag_alan,
            text="Rezervasyon Bilgileri",
            font=FONTLAR["alt_baslik"],
            bg=RENKLER["beyaz"],
            fg=RENKLER["deniz"],
        ).pack(anchor="w", pady=(0, 12))

        # form kutularını grid ile hizalı şekilde yerleştiriyoruz
        form_kutu = tk.Frame(sag_alan, bg=RENKLER["beyaz"])
        form_kutu.pack(fill="x")

        self.ad = self._form_satiri(form_kutu, "Ad:", 0, 0)
        self.soyad = self._form_satiri(form_kutu, "Soyad:", 0, 2)
        self.telefon = self._form_satiri(form_kutu, "Telefon:", 1, 0)

        # tarih ve kişi kutuları arama sekmesinden otomatik doluyor ama müşteri isterse değiştirebiliyor
        self.rez_giris = self._form_satiri(form_kutu, "Giriş (GG.AA.YYYY):", 2, 0)
        self.rez_cikis = self._form_satiri(form_kutu, "Çıkış (GG.AA.YYYY):", 2, 2)

        tk.Label(form_kutu, text="Kişi Sayısı:", bg=RENKLER["beyaz"], fg=RENKLER["yazi"], font=FONTLAR["normal"]).grid(
            row=1, column=2, padx=(16, 6), pady=8, sticky="w"
        )
        self.rez_kisi = tk.Spinbox(form_kutu, from_=1, to=6, width=8, font=FONTLAR["normal"])
        self.rez_kisi.delete(0, "end")
        self.rez_kisi.insert(0, "2")
        self.rez_kisi.grid(row=1, column=3, padx=6, pady=8, sticky="w")

        # tarih kutusuna bir şey yazıldıkça canlı fiyat önizlemesi anında güncellensin
        self.rez_giris.bind("<KeyRelease>", self._ucret_onizleme_guncelle)
        self.rez_cikis.bind("<KeyRelease>", self._ucret_onizleme_guncelle)
        self.rez_giris.bind("<FocusOut>", self._ucret_onizleme_guncelle)
        self.rez_cikis.bind("<FocusOut>", self._ucret_onizleme_guncelle)

        # formun altında toplam fiyatı canlı gösteren kutu
        onizleme_kutu = tk.Frame(sag_alan, bg=RENKLER["kum"], padx=14, pady=12)
        onizleme_kutu.pack(fill="x", pady=(18, 16))

        tk.Label(
            onizleme_kutu,
            text="Tahmini Ücret:",
            bg=RENKLER["kum"],
            fg=RENKLER["soluk_yazi"],
            font=FONTLAR["kucuk"],
        ).pack(anchor="w")

        self.onizleme_etiketi = tk.Label(
            onizleme_kutu,
            text="",
            bg=RENKLER["kum"],
            fg=RENKLER["deniz"],
            font=FONTLAR["alt_baslik"],
            anchor="w",
            justify="left",
        )
        self.onizleme_etiketi.pack(fill="x", pady=(4, 0))

        # rezervasyonu tamamlayan ana buton
        buton_kutu = tk.Frame(sag_alan, bg=RENKLER["beyaz"])
        buton_kutu.pack(fill="x", pady=(6, 0))
        rez_btn = self.buton(buton_kutu, "Rezervasyon Yap", self.rezervasyon_yap)
        rez_btn.configure(font=FONTLAR["alt_baslik"], padx=24, pady=10)
        rez_btn.pack(side="right")

        # arama kutularındaki varsayılan tarihleri rezervasyon formuna da kopyalıyoruz
        self._arama_bilgilerini_kopyala()

    def _kart_satiri(self, ebeveyn, baslik, satir):
        # seçilen oda kartı içindeki başlık ve değer ikilisini oluşturuyor
        tk.Label(
            ebeveyn,
            text=baslik,
            bg=RENKLER["beyaz"],
            fg=RENKLER["soluk_yazi"],
            font=FONTLAR["normal"],
        ).grid(row=satir, column=0, sticky="w", pady=8, padx=(0, 10))
        deger = tk.Label(
            ebeveyn,
            text="-",
            bg=RENKLER["beyaz"],
            fg=RENKLER["yazi"],
            font=FONTLAR["kalin"],
        )
        deger.grid(row=satir, column=1, sticky="w", pady=8)
        return deger

    def _form_satiri(self, ebeveyn, yazi, satir, sutun):
        # rezervasyon formundaki etiket ve yazı kutusu ikilisini oluşturuyor
        sol_bosluk = 16 if sutun > 0 else 0
        tk.Label(ebeveyn, text=yazi, bg=RENKLER["beyaz"], fg=RENKLER["yazi"], font=FONTLAR["normal"]).grid(
            row=satir, column=sutun, padx=(sol_bosluk, 6), pady=8, sticky="w"
        )
        kutu = tk.Entry(ebeveyn, width=18, font=FONTLAR["normal"])
        kutu.grid(row=satir, column=sutun + 1, padx=6, pady=8, sticky="w")
        return kutu

    def _sorgu_sekmesi(self):
        # rezervasyon sorgulama ve iptal sekmesi bunu bir sonraki adımda yapacağız
        sekme = tk.Frame(self.sekmeler, bg=RENKLER["kum"])
        self.sekmeler.add(sekme, text="Rezervasyonum")
        tk.Label(
            sekme,
            text="Yakında",
            font=FONTLAR["alt_baslik"],
            bg=RENKLER["kum"],
            fg=RENKLER["soluk_yazi"],
        ).pack(expand=True)

    def _para_yaz(self, tutar):
        # parayı 1.500 TL şeklinde okunaklı noktalı biçime çeviriyor
        return f"{tutar:,.0f} TL".replace(",", ".")

    def _varsayilan_tarihleri_yaz(self):
        # kullanıcı uğraşmasın diye giriş kutusuna yarını çıkış kutusuna 3 gün sonrasını yazıyoruz
        yarin = date.today() + timedelta(days=1)
        uc_gun_sonra = date.today() + timedelta(days=3)
        self.giris.delete(0, "end")
        self.giris.insert(0, tarih_yaz(yarin))
        self.cikis.delete(0, "end")
        self.cikis.insert(0, tarih_yaz(uc_gun_sonra))

    def _arama_bilgilerini_kopyala(self):
        # odalar sekmesindeki tarihleri ve kişi sayısını rezervasyon formuna otomatik aktarıyor
        self.rez_giris.delete(0, "end")
        self.rez_giris.insert(0, self.giris.get().strip())
        self.rez_cikis.delete(0, "end")
        self.rez_cikis.insert(0, self.cikis.get().strip())
        self.rez_kisi.delete(0, "end")
        self.rez_kisi.insert(0, self.kisi.get().strip() or "1")

    def _secili_oda_kartini_sifirla(self):
        # seçili oda yoksa karttaki bilgileri boş çizgiye çeviriyor
        self.secili_oda_no = None
        self.kart_oda_no.configure(text="-")
        self.kart_tip.configure(text="-")
        self.kart_kapasite.configure(text="-")
        self.kart_fiyat.configure(text="-")
        self.kart_durum.configure(text="Odalar ve Arama sekmesinden bir oda seçin.")
        self.onizleme_etiketi.configure(text="")

    def _oda_secildi(self, event=None):
        # tablodan bir odaya tıklandığında o odanın bilgilerini soldaki karta yazıyor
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
        self.kart_durum.configure(text="Bilgileri doldurup Rezervasyon Yap butonuna basabilirsiniz.")
        self._arama_bilgilerini_kopyala()
        self._ucret_onizleme_guncelle()

    def _rezervasyona_gec(self):
        # seçili oda varsa rezervasyon sekmesine geçiyor yoksa kullanıcıyı uyarıyor
        secili = self.tablo.selection()
        if not secili:
            messagebox.showwarning("Uyarı", "Önce tablodan bir oda seçin.")
            return
        self._oda_secildi()
        self.sekmeler.select(1)

    def _ucret_onizleme_guncelle(self, event=None):
        # tarihler geçerliyse sistemden ücreti hesaplatıp canlı olarak ekrana yazıyor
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
            # kullanıcı tarihi henüz yazmayı bitirmediyse ya da hatalıysa uyarı vermeden boş bırak
            self.onizleme_etiketi.configure(text="")
            return

        if indirim:
            metin = (
                f"{gece} gece x {self._para_yaz(oda.fiyat)} = {self._para_yaz(ara_toplam)}\n"
                f"İndirim: -{self._para_yaz(indirim)}   Toplam: {self._para_yaz(toplam)}"
            )
        else:
            metin = f"{gece} gece x {self._para_yaz(oda.fiyat)} = {self._para_yaz(toplam)}"
        self.onizleme_etiketi.configure(text=metin)

    def _rezervasyon_formunu_temizle(self):
        # işlem bitince müşteri kutularını boşaltıp kartı başa alıyor
        self.ad.delete(0, "end")
        self.soyad.delete(0, "end")
        self.telefon.delete(0, "end")
        self._secili_oda_kartini_sifirla()

    def _basari_penceresi_goster(self, rez_no):
        # rezervasyon başarılı olunca rezervasyon numarasını vurgulayan ayrı bir pencere açıyor
        pencere = tk.Toplevel(self)
        pencere.title("Rezervasyon Alındı")
        pencere.configure(bg=RENKLER["kum"])
        pencere.resizable(False, False)
        pencere.transient(self.uygulama)
        pencere.grab_set()

        # açılan küçük pencereyi ana pencerenin tam ortasına yerleştiriyoruz
        genislik = 420
        yukseklik = 230
        ana_x = self.uygulama.winfo_rootx()
        ana_y = self.uygulama.winfo_rooty()
        ana_g = self.uygulama.winfo_width()
        ana_yuks = self.uygulama.winfo_height()
        x = ana_x + max(0, (ana_g - genislik) // 2)
        y = ana_y + max(0, (ana_yuks - yukseklik) // 2)
        pencere.geometry(f"{genislik}x{yukseklik}+{x}+{y}")

        tk.Label(
            pencere,
            text="Rezervasyonunuz alındı!",
            font=FONTLAR["baslik"],
            bg=RENKLER["kum"],
            fg=RENKLER["yesil"],
        ).pack(pady=(24, 8))

        tk.Label(
            pencere,
            text="Rezervasyon numaranız:",
            font=FONTLAR["normal"],
            bg=RENKLER["kum"],
            fg=RENKLER["yazi"],
        ).pack()

        tk.Label(
            pencere,
            text=rez_no,
            font=FONTLAR["buyuk_sayi"],
            bg=RENKLER["kum"],
            fg=RENKLER["deniz"],
        ).pack(pady=4)

        tk.Label(
            pencere,
            text="Lütfen bu numarayı sorgulama ve iptal işlemleri için not alın.",
            font=FONTLAR["kucuk"],
            bg=RENKLER["kum"],
            fg=RENKLER["soluk_yazi"],
        ).pack(pady=(0, 14))

        self.buton(pencere, "Tamam", pencere.destroy).pack()

    def etiketli_kutu(self, ebeveyn, yazi, sutun):
        # üstünde yazı altında giriş kutusu olan ikiliyi hızlıca kuruyor
        tk.Label(ebeveyn, text=yazi, bg=RENKLER["kum"], fg=RENKLER["yazi"], font=FONTLAR["normal"]).grid(
            row=0, column=sutun, padx=6, sticky="w"
        )
        kutu = tk.Entry(ebeveyn, width=15, font=FONTLAR["normal"])
        kutu.grid(row=1, column=sutun, padx=6, pady=4)
        return kutu

    def tabloyu_doldur(self, odalar):
        # önce eski satırları siliyoruz yoksa yeni odalar eskilerin altına eklenir
        self.tablo.delete(*self.tablo.get_children())
        for indeks, oda in enumerate(odalar):
            # çift satırlar beyaz tek satırlar açık gri olsun
            etiket = "acik" if indeks % 2 == 0 else "koyu"
            fiyat_metni = self._para_yaz(oda.fiyat)
            self.tablo.insert("", "end", values=(oda.oda_no, oda.tip, f"{oda.kapasite} Kişi", fiyat_metni), tags=(etiket,))
        self.bilgi_etiketi.configure(text=f"{len(odalar)} oda listeleniyor.")

    def yenile(self):
        # müşteri paneli her açıldığında tarihleri ve formu sıfırlayıp tüm odaları getiriyor
        self._varsayilan_tarihleri_yaz()
        self.tip.current(0)
        self._rezervasyon_formunu_temizle()
        self._arama_bilgilerini_kopyala()
        self.tabloyu_doldur(self.sistem.odalari_getir())

    def tumunu_goster(self):
        # filtreyi temizleyip bütün odaları yeniden tabloya basıyor
        self.tip.current(0)
        self.tabloyu_doldur(self.sistem.odalari_getir())

    def ara(self):
        # kullanıcının girdiği tarih kişi ve oda tipine göre odaları filtreliyor
        giris_metni = self.giris.get().strip()
        cikis_metni = self.cikis.get().strip()
        secilen_tip = self.tip.get()

        try:
            # iki tarih de boşsa sadece oda tipine göre filtre yapıyoruz
            if not giris_metni and not cikis_metni:
                tip_filtre = None if secilen_tip == "Tümü" else secilen_tip
                odalar = self.sistem.odalari_getir(tip_filtre)
            else:
                # tarihler doluysa sistemden o tarihlerde boş olan odaları istiyoruz
                odalar = self.sistem.uygun_odalari_bul(giris_metni, cikis_metni, self.kisi.get(), secilen_tip)
        except Exception as e:
            # tarih yanlışsa ya da eksikse program çökmesin uyarı göstersin
            hata_goster(e)
            return

        self.tabloyu_doldur(odalar)
        self._arama_bilgilerini_kopyala()
        if not odalar:
            messagebox.showinfo("Sonuç", "Bu tarihlerde uygun oda yok.")

    def onay_ozeti_goster(self, oda_no):
        # rezervasyonu kaydetmeden önce rezervasyon sekmesindeki tarihlerle özet gösterip onay alıyor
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
        # seçili oda ve form bilgileriyle sistem üzerinden yeni rezervasyon oluşturuyor
        if self.secili_oda_no is None:
            messagebox.showwarning("Uyarı", "Önce Odalar ve Arama sekmesinden bir oda seçin.")
            return

        try:
            # önce kullanıcıya fiyat özetini gösteriyoruz hayır derse işlemi iptal ediyoruz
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
            # boş alan kapasite aşımı veya tarih çakışması olursa uyarı gösterip çıkıyoruz
            hata_goster(e)
            return

        # rezervasyon oluştuğunda bilgi penceresini açıp formu temizliyoruz ve tabloyu güncelliyoruz
        self._basari_penceresi_goster(rez.rez_no)
        self._rezervasyon_formunu_temizle()
        self._tabloyu_sessiz_yenile()

    def _tabloyu_sessiz_yenile(self):
        # rezervasyondan sonra tablo güncel kalsın diye aramayı mesaj açmadan yeniliyor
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