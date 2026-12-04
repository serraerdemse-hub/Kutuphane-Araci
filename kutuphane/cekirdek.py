"""Cekirdek katman: is mantigi. Hepsi SAF fonksiyon: dosya acmaz, ekrana basmaz.

Kural (proje foyu):
    gecikme gunu = max(0, (bugun - alis gunu) - gun limiti)    # limit 14 gun
    ceza         = gecikme gunu * 2.50 TL                      # Decimal, 2 ondalik
"""
from collections.abc import Iterable
from datetime import date
from decimal import ROUND_HALF_UP, Decimal

from kutuphane.model import Kitap, Odunc

GUN_LIMITI = 14
GUNLUK_CEZA = Decimal("2.50")
KURUS = Decimal("0.01")
# lower() Turkceyi bilmez ("İ".lower() iki karakter olur): once sadelestir, sonra kucult
_SADE = str.maketrans("ÇĞİIÖŞÜçğıöşü", "cgiiosucgiosu")


def gecikme_gunu(alis: date, bitis: date, limit: int = GUN_LIMITI) -> int:
    """Ucretsiz limiti asan gun sayisini dondurur; asilmadiysa 0.

    >>> gecikme_gunu(date(2026, 11, 1), date(2026, 11, 20))
    5
    """
    if limit < 0:
        raise ValueError(f"gun limiti negatif olamaz: {limit}")
    return max(0, (bitis - alis).days - limit)


def ceza_hesapla(gecikme: int, gunluk: Decimal = GUNLUK_CEZA) -> Decimal:
    """Gecikme gununu TL cezaya cevirir. Para oldugu icin Decimal, kurusa yuvarlanir."""
    if gecikme < 0:
        raise ValueError(f"gecikme gunu negatif olamaz: {gecikme}")
    return (gunluk * gecikme).quantize(KURUS, rounding=ROUND_HALF_UP)


def odunc_gecikmesi(odunc: Odunc, bugun: date) -> int:
    """Tek bir odunc kaydinin gecikme gunu (iade edildiyse iade tarihine gore)."""
    return gecikme_gunu(odunc.alis_tarihi, odunc.bitis_tarihi(bugun))


def odunc_cezasi(odunc: Odunc, bugun: date) -> Decimal:
    """Tek bir odunc kaydinin cezasi."""
    return ceza_hesapla(odunc_gecikmesi(odunc, bugun))


def gecikenler(oduncler: Iterable[Odunc], bugun: date) -> list[tuple[Odunc, int]]:
    """Gecikmesi olan kayitlari (kayit, gecikme gunu) olarak, en cok gecikenden baslayarak dondurur."""
    sonuc = [(o, odunc_gecikmesi(o, bugun)) for o in oduncler]
    return sorted([(o, g) for o, g in sonuc if g > 0], key=lambda ikili: ikili[1], reverse=True)


def uye_cezasi(oduncler: Iterable[Odunc], uye_id: str, bugun: date) -> Decimal:
    """Bir uyenin tum odunclerinden dogan toplam ceza."""
    return sum((odunc_cezasi(o, bugun) for o in oduncler if o.uye_id == uye_id), Decimal("0.00"))


def toplam_ceza(oduncler: Iterable[Odunc], bugun: date) -> Decimal:
    """Butun kutuphanenin toplam ceza alacagi."""
    return sum((odunc_cezasi(o, bugun) for o in oduncler), Decimal("0.00"))


def sadelestir(metin: str) -> str:
    """Karsilastirma icin sade bicim: '  İNCE  Memed ' -> 'ince memed'."""
    return " ".join(metin.translate(_SADE).lower().split())


def kitap_ara(kitaplar: Iterable[Kitap], sorgu: str) -> list[Kitap]:
    """Basliginda sorgu gecen kitaplari dondurur (buyuk/kucuk ve Turkce harf duyarsiz)."""
    aranan = sadelestir(sorgu)
    if not aranan:
        raise ValueError("arama metni bos olamaz")
    return [k for k in kitaplar if aranan in sadelestir(k.baslik)]
