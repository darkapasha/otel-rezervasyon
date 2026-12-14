# tüm ekranlar renkleri yazı tiplerini ve otel adını buradan çekiyor
from tkinter import ttk

# otelin adını değiştirmek istersek sadece burayı değiştirmemiz yetiyor
OTEL_ADI = "Otel Adı Burada"

# antalya temasının pastel ve göz yormayan açık tonları
RENKLER = {
    "deniz": "#2E8FA8",              # önemli yerlerdeki açık deniz mavisi başlıklar üst bar ve seçili sekme için
    "deniz_koyu": "#257A91",         # deniz mavisinin biraz koyusu fare üstüne gelince kullanılır
    "kum": "#FDF8F0",                # ekranların genel arka planı için yumuşak pastel krem rengi
    "portakal": "#F09446",           # butonlar ve seçili satır için canlı ama açık turuncu tonu
    "portakal_koyu": "#DE8133",      # butonun üstüne fare gelince bu tona dönüyor
    "lacivert": "#4B6584",           # admin paneli üst barı için koyu olmayan açık mavi gri tonu
    "yazi": "#334155",               # siyah yerine göz yormayan koyu gri yazı rengi
    "soluk_yazi": "#7A8D9E",         # alttaki bilgi ve açıklama yazıları için pastel gri ton
    "beyaz": "#FFFFFF",              # kartların ve kutuların içi için düz beyaz
    "gri_acik": "#EEF6F8",           # tablodaki zebra satırları ve seçili olmayan sekmeler için pastel buz mavisi
    "gri_kenar": "#D5E3E8",          # kartların ve yazı kutularının ince pastel kenar çizgisi
    "kirmizi": "#E56B6F",            # iptal ve hata yazıları için yumuşak mercan kırmızısı
    "yesil": "#3FA672",              # aktif rezervasyon ve başarılı yazıları için açık nane yeşili
}

# ekrandaki yazı tipleri ve boyutları
FONTLAR = {
    "baslik": ("Segoe UI", 20, "bold"),
    "alt_baslik": ("Segoe UI", 13, "bold"),
    "kalin": ("Segoe UI", 11, "bold"),
    "normal": ("Segoe UI", 11),
    "kucuk": ("Segoe UI", 9),
    "buyuk_sayi": ("Segoe UI", 24, "bold"),
}


def stil_uygula(pencere):
    # ttk bileşenleri normalde renk değiştirmiyor o yüzden clam temasını seçiyoruz
    stil = ttk.Style(pencere)
    stil.theme_use("clam")

    # tablo satırlarının rengi yüksekliği ve yazı tipi
    stil.configure(
        "Treeview",
        background=RENKLER["beyaz"],
        fieldbackground=RENKLER["beyaz"],
        foreground=RENKLER["yazi"],
        font=FONTLAR["normal"],
        rowheight=28,
        borderwidth=1,
    )
    # tabloda bir satıra tıklayınca seçili satır açık turuncu olsun
    stil.map(
        "Treeview",
        background=[("selected", RENKLER["portakal"])],
        foreground=[("selected", RENKLER["beyaz"])],
    )
    # tablo sütun başlıkları açık deniz mavisi üstüne beyaz yazı olsun
    stil.configure(
        "Treeview.Heading",
        background=RENKLER["deniz"],
        foreground=RENKLER["beyaz"],
        font=FONTLAR["kalin"],
        relief="flat",
        padding=(8, 6),
    )
    # tablo başlığının üstüne fare gelince biraz koyulaşsın
    stil.map(
        "Treeview.Heading",
        background=[("active", RENKLER["deniz_koyu"])],
    )

    # sekmelerin arka planını pastel krem yapıyoruz
    stil.configure(
        "TNotebook",
        background=RENKLER["kum"],
        borderwidth=0,
    )
    # seçili olmayan sekmeler pastel buz mavisi görünsün
    stil.configure(
        "TNotebook.Tab",
        background=RENKLER["gri_acik"],
        foreground=RENKLER["yazi"],
        font=FONTLAR["kalin"],
        padding=(16, 8),
        borderwidth=0,
    )
    # hangi sekmedeysek o sekme açık deniz mavisi ve beyaz yazılı olsun
    stil.map(
        "TNotebook.Tab",
        background=[("selected", RENKLER["deniz"])],
        foreground=[("selected", RENKLER["beyaz"])],
    )

    # açılır liste metin kutusu ve kaydırma çubuğu renk ayarları
    stil.configure(
        "TCombobox",
        fieldbackground=RENKLER["beyaz"],
        background=RENKLER["beyaz"],
        foreground=RENKLER["yazi"],
        bordercolor=RENKLER["gri_kenar"],
        padding=4,
    )
    stil.configure(
        "TEntry",
        fieldbackground=RENKLER["beyaz"],
        foreground=RENKLER["yazi"],
        bordercolor=RENKLER["gri_kenar"],
        padding=4,
    )
    stil.configure(
        "TScrollbar",
        background=RENKLER["gri_acik"],
        troughcolor=RENKLER["kum"],
        bordercolor=RENKLER["kum"],
        arrowcolor=RENKLER["deniz"],
    )