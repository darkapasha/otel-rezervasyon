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
