"""Cekirdek saf fonksiyon testleri: gecikme ve ceza hesabi."""
from datetime import date
from decimal import Decimal

import pytest

from kutuphane.cekirdek import (
    ceza_hesapla,
    gecikenler,
    gecikme_gunu,
    kitap_ara,
    toplam_ceza,
    uye_cezasi,
)
from kutuphane.model import Kitap, Odunc

BUGUN = date(2026, 12, 4)


@pytest.mark.parametrize(
    "alis, bitis, beklenen",
    [
        (date(2026, 11, 1), date(2026, 11, 10), 0),   # limit icinde
        (date(2026, 11, 1), date(2026, 11, 15), 0),   # tam 14 gun: sinir
        (date(2026, 11, 1), date(2026, 11, 16), 1),   # 15. gun: 1 gun gecikme
        (date(2026, 11, 1), date(2026, 12, 4), 19),   # 33 gun -> 19
        (date(2026, 12, 10), date(2026, 12, 4), 0),   # alis gelecekte: negatif olmaz
    ],
)
def test_gecikme_gunu(alis: date, bitis: date, beklenen: int) -> None:
    assert gecikme_gunu(alis, bitis) == beklenen


@pytest.mark.parametrize(
    "gecikme, beklenen",
    [(0, Decimal("0.00")), (1, Decimal("2.50")), (3, Decimal("7.50")), (19, Decimal("47.50"))],
)
def test_ceza_hesapla(gecikme: int, beklenen: Decimal) -> None:
    sonuc = ceza_hesapla(gecikme)
    assert sonuc == beklenen
    assert isinstance(sonuc, Decimal)
    assert str(sonuc) == str(beklenen)          # 2 ondalik: "7.50", "7.5" degil


def test_negatif_gecikme_hata_verir() -> None:
    with pytest.raises(ValueError, match="negatif"):
        ceza_hesapla(-1)


def test_negatif_limit_hata_verir() -> None:
    with pytest.raises(ValueError, match="limit"):
        gecikme_gunu(date(2026, 11, 1), BUGUN, limit=-1)


def test_gecikenler_sirali_ve_suzulmus() -> None:
    oduncler = [
        Odunc("U01", "K001", date(2026, 11, 25)),                    # 9 gun: gecikme yok
        Odunc("U02", "K002", date(2026, 11, 10)),                    # 24 gun -> 10
        Odunc("U03", "K003", date(2026, 11, 1)),                     # 33 gun -> 19
        Odunc("U04", "K004", date(2026, 10, 1), date(2026, 10, 10)),  # zamaninda iade
    ]
    sonuc = gecikenler(oduncler, BUGUN)
    assert [(o.uye_id, g) for o, g in sonuc] == [("U03", 19), ("U02", 10)]


def test_uye_ve_toplam_ceza() -> None:
    oduncler = [
        Odunc("U01", "K001", date(2026, 11, 1)),                     # 19 gun -> 47.50
        Odunc("U01", "K002", date(2026, 10, 1), date(2026, 10, 20)),  # 5 gun  -> 12.50
        Odunc("U02", "K003", date(2026, 11, 18)),                    # 2 gun  -> 5.00
    ]
    assert uye_cezasi(oduncler, "U01", BUGUN) == Decimal("60.00")
    assert uye_cezasi(oduncler, "U99", BUGUN) == Decimal("0.00")
    assert toplam_ceza(oduncler, BUGUN) == Decimal("65.00")


# ------------------------------------------------ serbest ek: kitap arama
KITAPLAR = [Kitap("K001", "İnce Memed", "Yaşar Kemal"),
            Kitap("K002", "Kürk Mantolu Madonna", "Sabahattin Ali"),
            Kitap("K003", "Saatleri Ayarlama Enstitüsü", "Tanpınar")]


@pytest.mark.parametrize(
    "sorgu, beklenen",
    [("ince", ["K001"]), ("İNCE", ["K001"]), ("kurk", ["K002"]),
     ("  ENSTİTÜSÜ ", ["K003"]), ("a", ["K002", "K003"]), ("python", [])],
)
def test_kitap_ara(sorgu: str, beklenen: list[str]) -> None:
    assert [k.kitap_id for k in kitap_ara(KITAPLAR, sorgu)] == beklenen


def test_bos_arama_hata_verir() -> None:
    with pytest.raises(ValueError, match="bos"):
        kitap_ara(KITAPLAR, "   ")
