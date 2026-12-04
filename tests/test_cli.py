"""Arayuz testleri: main(argv) ve menu dongusu, ornek veri (data/) uzerinde."""
from datetime import date
from pathlib import Path

import pytest

from kutuphane.cli import main
from kutuphane.menu import menu_dongusu
from kutuphane.veri import yukle

VERI = Path(__file__).resolve().parent.parent / "data"
BUGUN = ["--bugun", "2026-12-04"]


def test_ceza_komutu(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["--ceza", "U01", *BUGUN]) == 0
    assert "TOPLAM: 60.00 TL" in capsys.readouterr().out


def test_json_komutu(tmp_path: Path) -> None:
    hedef = tmp_path / "rapor.json"
    assert main(["--json", str(hedef), *BUGUN]) == 0
    assert hedef.exists()


@pytest.mark.parametrize(
    "argv, kod",
    [(["--ceza", "U77", *BUGUN], 1),            # olmayan uye
     (["--veri", "olmayan_klasor"], 1),        # veri yok
     (["--bugun", "yarin"], 2),                 # argparse kullanim hatasi
     (["--gecikenler", "--ozet"], 2)],          # ayni anda iki islem
)
def test_hata_kodlari(argv: list[str], kod: int) -> None:
    if kod == 2:
        with pytest.raises(SystemExit) as cikis:
            main(argv)
        assert cikis.value.code == 2
    else:
        assert main(argv) == kod


def test_menu_secim_islem_tekrar() -> None:
    cevaplar = iter(["9", "2", "U01", "3", "madonna", "0"])
    ekran: list[str] = []
    menu_dongusu(yukle(VERI), date(2026, 12, 4), girdi=lambda _: next(cevaplar), cikti=ekran.append)
    metin = "\n".join(ekran)
    assert "Gecersiz secim" in metin
    assert "TOPLAM: 60.00 TL" in metin
    assert "Kürk Mantolu Madonna" in metin
    assert ekran[-1] == "Gule gule!"
