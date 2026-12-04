"""Model kurallari testleri: gecersiz nesne olusturulamamali."""
from dataclasses import FrozenInstanceError
from datetime import date

import pytest

from kutuphane.model import Kitap, Odunc, Uye


@pytest.mark.parametrize("uye_id", ["01", "X01", "U", "Uab", ""])
def test_gecersiz_uye_no_reddedilir(uye_id: str) -> None:
    with pytest.raises(ValueError, match="uye no"):
        Uye(uye_id, "Ayse")


def test_bos_kitap_basligi_reddedilir() -> None:
    with pytest.raises(ValueError, match="bos olamaz"):
        Kitap("K001", "   ", "Yazar")


def test_iade_alistan_once_olamaz() -> None:
    with pytest.raises(ValueError, match="iade tarihi"):
        Odunc("U01", "K001", date(2026, 11, 10), date(2026, 11, 1))


def test_odunc_degistirilemez() -> None:
    o = Odunc("U01", "K001", date(2026, 11, 1))
    with pytest.raises(FrozenInstanceError):
        o.uye_id = "U02"  # type: ignore[misc]


def test_bitis_tarihi_iadeye_gore() -> None:
    bugun = date(2026, 12, 4)
    iade_edilmemis = Odunc("U01", "K001", date(2026, 11, 1))
    iade_edilmis = Odunc("U01", "K001", date(2026, 11, 1), date(2026, 11, 20))
    assert iade_edilmemis.bitis_tarihi(bugun) == bugun
    assert iade_edilmis.bitis_tarihi(bugun) == date(2026, 11, 20)
    assert iade_edilmis.iade_edildi_mi and not iade_edilmemis.iade_edildi_mi
