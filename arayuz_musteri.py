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
