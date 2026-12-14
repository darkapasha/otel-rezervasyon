# ana pencere sayfa geçişleri ortak panel sınıfı ve giriş ekranı burada duruyor
from pathlib import Path
import tkinter as tk
from tkinter import messagebox

from hatalar import OtelHatasi
from stil import FONTLAR, OTEL_ADI, RENKLER, stil_uygula

# bu dosyanın olduğu klasörün içindeki gorseller klasörünü otomatik buluyor
GORSEL_KLASORU = Path(__file__).resolve().parent / "gorseller"


def hata_goster(hata):
    # bizim yazdığımız bir otel hatasıysa uyarı penceresi aç değilse genel hata göster
    if isinstance(hata, OtelHatasi):
        messagebox.showwarning("Uyarı", str(hata))
    else:
        messagebox.showerror("Beklenmeyen hata", f"Bir şeyler ters gitti:\n{hata}")


class BasePanel(tk.Frame):
    # diğer tüm ekranlar buradan miras alıyor ortak işleri buraya topladık

    def __init__(self, uygulama, sistem):
        super().__init__(uygulama, bg=RENKLER["kum"])
        self.uygulama = uygulama
        self.sistem = sistem

    def yenile(self):
        # her alt ekran kendi yenile metodunu yazmak zorunda sayfa açılınca burası çalışır
        raise NotImplementedError

    def buton(self, ebeveyn, yazi, komut):
        # her yerde aynı görünümde turuncu buton üretmek için yardımcı metot
        btn = tk.Button(
            ebeveyn,
            text=yazi,
            command=komut,
            bg=RENKLER["portakal"],
            fg=RENKLER["beyaz"],
            activebackground=RENKLER["portakal_koyu"],
            activeforeground=RENKLER["beyaz"],
            font=FONTLAR["kalin"],
            relief="flat",
            padx=14,
            pady=6,
            cursor="hand2",
        )
        # fare butonun üstüne gelince rengi koyulaşsın çıkınca eski rengine dönsün
        btn.bind("<Enter>", lambda e: btn.configure(bg=RENKLER["portakal_koyu"]))
        btn.bind("<Leave>", lambda e: btn.configure(bg=RENKLER["portakal"]))
        return btn

    def ust_bar(self, yazi, renk=None):
        # ekranların en üstüne solda başlık sağda ana sayfa butonu olan şerit ekliyor
        bar_rengi = renk or RENKLER["deniz"]
        bar = tk.Frame(self, bg=bar_rengi, padx=16, pady=10)
        bar.pack(fill="x")

        tk.Label(
            bar,
            text=yazi,
            font=FONTLAR["baslik"],
            bg=bar_rengi,
            fg=RENKLER["beyaz"],
        ).pack(side="left")

        # basınca ana ekrana geri götüren buton
        self.buton(bar, "Ana Sayfa", lambda: self.uygulama.goster("ana")).pack(side="right")
        return bar


class AnaEkran(BasePanel):
    # program ilk açıldığında kullanıcıyı karşılayan giriş ekranı

    def __init__(self, uygulama, sistem):
        super().__init__(uygulama, sistem)
        self.gorsel = None
        # ekranı parça parça ayrı metotlarla kuruyoruz
        self._baslik_alani()
        self._gorsel_alani()
        self._buton_alani()
        self._alt_bilgi()

    def _baslik_alani(self):
        # en üstte otel adı altında antalya yazısı ve slogan duruyor
        ust = tk.Frame(self, bg=RENKLER["kum"])
        ust.pack(pady=(35, 16))

        tk.Label(
            ust,
            text=OTEL_ADI,
            font=FONTLAR["buyuk_sayi"],
            bg=RENKLER["kum"],
            fg=RENKLER["deniz"],
        ).pack()

        tk.Label(
            ust,
            text="Antalya",
            font=FONTLAR["alt_baslik"],
            bg=RENKLER["kum"],
            fg=RENKLER["portakal"],
        ).pack(pady=(4, 2))

        tk.Label(
            ust,
            text="Akdeniz'in kalbinde huzurlu bir konaklama",
            font=FONTLAR["normal"],
            bg=RENKLER["kum"],
            fg=RENKLER["soluk_yazi"],
        ).pack()

    def _gorsel_alani(self):
        # gorseller klasöründeki ana.png dosyasını ekrana koymaya çalışıyoruz
        gorsel_yolu = GORSEL_KLASORU / "ana.png"
        try:
            # görseli self ile saklamazsak python bunu bellekten siliyor ve yeri boş kalıyor
            self.gorsel = tk.PhotoImage(file=str(gorsel_yolu))
            tk.Label(
                self,
                image=self.gorsel,
                bg=RENKLER["kum"],
                bd=0,
            ).pack(pady=10)
        except (tk.TclError, FileNotFoundError):
            # dosya yoksa ya da bozuksa program çökmesin diye yerine mavi kutu koyuyoruz
            yedek = tk.Frame(self, width=800, height=300, bg=RENKLER["deniz"])
            yedek.pack(pady=10)
            # kutu içindeki yazı kadar küçülmesin tam 800x300 kalsın diye bunu kapatıyoruz
            yedek.pack_propagate(False)
            tk.Label(
                yedek,
                text="☀ Antalya",
                font=FONTLAR["buyuk_sayi"],
                bg=RENKLER["deniz"],
                fg=RENKLER["beyaz"],
            ).pack(expand=True)

    def _buton_alani(self):
        # görselin altında yan yana duran müşteri ve yönetici giriş butonları
        kutu = tk.Frame(self, bg=RENKLER["kum"])
        kutu.pack(pady=(24, 10))

        musteri_btn = self.buton(kutu, "Müşteri Paneli", lambda: self.uygulama.goster("musteri"))
        musteri_btn.configure(font=FONTLAR["alt_baslik"], padx=28, pady=12)
        musteri_btn.pack(side="left", padx=14)

        admin_btn = self.buton(kutu, "Yönetici Girişi", lambda: self.uygulama.goster("admin_giris"))
        admin_btn.configure(font=FONTLAR["alt_baslik"], padx=28, pady=12)
        admin_btn.pack(side="left", padx=14)

    def _alt_bilgi(self):
        # pencerenin en altında duran küçük ders bilgisi yazısı
        tk.Label(
            self,
            text="Bilgisayar Programlama 2 Projesi",
            font=FONTLAR["kucuk"],
            bg=RENKLER["kum"],
            fg=RENKLER["soluk_yazi"],
        ).pack(side="bottom", pady=14)

    def yenile(self):
        # ana ekranda yenilenecek bir tablo yok ama metot boş da olsa durmalı
        pass


class Uygulama(tk.Tk):
    # tüm ekranları tek bir pencerede tutup goster metoduyla öne getiren ana sınıf

    def __init__(self, sistem):
        super().__init__()
        stil_uygula(self)
        self.title(OTEL_ADI)
        # pencere bu boyuttan daha fazla küçültülemesin ki tasarım bozulmasın
        self.minsize(950, 620)
        self._pencereyi_ortala(1100, 700)
        self.configure(bg=RENKLER["kum"])
        self.sistem = sistem
        self.sayfalar = {}

    def _pencereyi_ortala(self, genislik, yukseklik):
        # bilgisayarın ekran boyutunu alıp pencereyi tam ortada açacak konumu hesaplıyor
        ekran_g = self.winfo_screenwidth()
        ekran_y = self.winfo_screenheight()
        x = max(0, (ekran_g - genislik) // 2)
        y = max(0, (ekran_y - yukseklik) // 2)
        self.geometry(f"{genislik}x{yukseklik}+{x}+{y}")

    def sayfa_ekle(self, ad, sinif):
        # yeni bir sayfayı oluşturup pencerenin tamamını kaplayacak şekilde üst üste yerleştiriyor
        sayfa = sinif(self, self.sistem)
        sayfa.place(relx=0, rely=0, relwidth=1, relheight=1)
        self.sayfalar[ad] = sayfa

    def goster(self, ad):
        # istenen sayfayı önce yeniliyor sonra en öne alıyor
        sayfa = self.sayfalar[ad]
        try:
            sayfa.yenile()
        except Exception as e:
            # yenileme sırasında hata çıksa bile program kapanmasın
            hata_goster(e)
        sayfa.tkraise()