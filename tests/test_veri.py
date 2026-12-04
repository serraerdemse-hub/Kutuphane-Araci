"""Veri katmani testleri: her test kendi gecici CSV dosyalarini yazar (tmp_path)."""
from datetime import date
from pathlib import Path

import pytest

from kutuphane.veri import VeriHatasi, normalize_baslik, tarihe_cevir, yukle

UYELER = "uye_id,ad\nU01,Ayşe\nU02,Mehmet\n"
KITAPLAR = "kitap_id,baslik,yazar\nK001,Körlük,Saramago\nK002,Sefiller,Hugo\n"


def klasor_hazirla(tmp_path: Path, odunc: str, uyeler: str = UYELER,
                   kitaplar: str = KITAPLAR) -> Path:
    """Uc dosyayi gecici klasore yazar ve klasoru dondurur."""
    (tmp_path / "uyeler.csv").write_text(uyeler, encoding="utf-8")
    (tmp_path / "kitaplar.csv").write_text(kitaplar, encoding="utf-8")
    (tmp_path / "odunc.csv").write_text(odunc, encoding="utf-8")
    return tmp_path


@pytest.mark.parametrize(
    "ham, beklenen",
    [(" Üye ID ", "uye_id"), ("Başlık", "baslik"), ("İade Tarihi", "iade_tarihi"), ("ad", "ad")],
)
def test_normalize_baslik(ham: str, beklenen: str) -> None:
    assert normalize_baslik(ham) == beklenen


@pytest.mark.parametrize("metin", ["2026-11-05", "05.11.2026", "05/11/2026", " 2026-11-05 "])
def test_tarihe_cevir(metin: str) -> None:
    assert tarihe_cevir(metin) == date(2026, 11, 5)


@pytest.mark.parametrize("metin", ["", "31.02.2026", "yarın", "2026-13-01"])
def test_bozuk_tarih(metin: str) -> None:
    with pytest.raises(ValueError):
        tarihe_cevir(metin)


def test_bozuk_satir_atlanir_ve_sayilir(tmp_path: Path) -> None:
    odunc = ("uye_id,kitap_id,alis_tarihi,iade_tarihi\n"
             "U01,K001,2026-11-01,\n"
             "U02,K002,31.02.2026,\n"      # bozuk tarih
             "U99,K001,2026-11-01,\n"      # bilinmeyen uye
             "U02,,2026-11-01,\n")         # bos alan
    k = yukle(klasor_hazirla(tmp_path, odunc))
    assert len(k.oduncler) == 1
    assert [h.satir_no for h in k.atlananlar] == [3, 4, 5]
    assert "bilinmeyen uye" in k.atlananlar[1].sebep


def test_yinelenen_kayit_bir_kez_alinir(tmp_path: Path) -> None:
    odunc = "uye_id,kitap_id,alis_tarihi,iade_tarihi\nU01,K001,2026-11-01,\nU01,K001,01.11.2026,\n"
    k = yukle(klasor_hazirla(tmp_path, odunc))
    assert len(k.oduncler) == 1 and k.yinelenen == 1


def test_excel_csv_bom_ve_noktali_virgul(tmp_path: Path) -> None:
    odunc = "﻿Üye ID;Kitap ID;Alış Tarihi;İade Tarihi\nU01;K001;01.11.2026;20.11.2026\n"
    k = yukle(klasor_hazirla(tmp_path, odunc))
    assert k.oduncler[0].iade_tarihi == date(2026, 11, 20)


def test_dosya_yoksa_veri_hatasi(tmp_path: Path) -> None:
    with pytest.raises(VeriHatasi, match="bulunamadi"):
        yukle(tmp_path)


def test_baslik_yanlissa_veri_hatasi(tmp_path: Path) -> None:
    odunc = "uye,kitap,tarih\nU01,K001,2026-11-01\n"
    with pytest.raises(VeriHatasi, match="eksik sutun"):
        yukle(klasor_hazirla(tmp_path, odunc))


def test_hic_gecerli_kayit_yoksa_veri_hatasi(tmp_path: Path) -> None:
    odunc = "uye_id,kitap_id,alis_tarihi,iade_tarihi\nU01,K001,yok,\n"
    with pytest.raises(VeriHatasi, match="Hicbir gecerli"):
        yukle(klasor_hazirla(tmp_path, odunc))
