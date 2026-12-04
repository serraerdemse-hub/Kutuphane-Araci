"""Rapor katmani testleri: JSON icerigi ve atomik yazma."""
import json
from datetime import date
from pathlib import Path

import pytest

from kutuphane.model import Kitap, Kutuphane, Odunc, Uye
from kutuphane.rapor import guvenli_yaz, rapor_sozlugu, uye_ceza_metni

BUGUN = date(2026, 12, 4)


@pytest.fixture
def kutuphane() -> Kutuphane:
    """Dosya acmadan, elle kurulmus kucuk bir kutuphane."""
    return Kutuphane(
        uyeler={"U01": Uye("U01", "Ayşe")},
        kitaplar={"K001": Kitap("K001", "Körlük", "Saramago")},
        oduncler=[Odunc("U01", "K001", date(2026, 11, 1))],     # 19 gun gecikme
    )


def test_rapor_sozlugu_para_metin(kutuphane: Kutuphane) -> None:
    r = rapor_sozlugu(kutuphane, BUGUN)
    assert r["toplam_ceza_tl"] == "47.50"
    assert r["gecikenler"][0]["gecikme_gunu"] == 19


def test_guvenli_yaz_gecici_dosya_birakmaz(tmp_path: Path, kutuphane: Kutuphane) -> None:
    hedef = tmp_path / "rapor.json"
    guvenli_yaz(hedef, rapor_sozlugu(kutuphane, BUGUN))
    assert [p.name for p in tmp_path.iterdir()] == ["rapor.json"]
    veri = json.loads(hedef.read_text(encoding="utf-8"))
    assert veri["gecikenler"][0]["uye"] == "Ayşe"          # Turkce harf bozulmadi


def test_olmayan_uye_hata_verir(kutuphane: Kutuphane) -> None:
    with pytest.raises(ValueError, match="uye yok"):
        uye_ceza_metni(kutuphane, "U99", BUGUN)
