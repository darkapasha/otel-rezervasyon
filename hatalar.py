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


class GirisKilitliHatasi(OtelHatasi):
    """Arka arkaya çok fazla hatalı yönetici girişi yapıldı; giriş bir süre kilitli."""


class VeriHatasi(OtelHatasi):
    """JSON dosyası okunamadı ya da yazılamadı."""
