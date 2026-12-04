"""Veri katmani: CSV dosyalarini okur, dogrular, temizler ve NEYIN ATILDIGINI raporlar.

* utf-8-sig        -> Excel'in koydugu BOM ilk basligi bozmaz
* ayrac sezgisi    -> ',' de ';' de calisir
* baslik normalize -> ' Üye No ' ile 'uye_no' ayni sutundur
* bozuk satir      -> program cokmez; satir ATLANIR ve SatirHatasi olarak kaydedilir
* yinelenen kayit  -> kume (set) ile O(1) denetim
"""
import csv
from collections.abc import Iterator
from datetime import date, datetime
from pathlib import Path

from kutuphane.model import Kitap, Kutuphane, Odunc, SatirHatasi, Uye

UYE_ALANLARI = ("uye_id", "ad")
KITAP_ALANLARI = ("kitap_id", "baslik", "yazar")
ODUNC_ALANLARI = ("uye_id", "kitap_id", "alis_tarihi", "iade_tarihi")
TARIH_BICIMLERI = ("%Y-%m-%d", "%d.%m.%Y", "%d/%m/%Y")
_SADE = str.maketrans("ÇĞİIÖŞÜçğıöşü", "CGIIOSUcgiosu")


class VeriHatasi(Exception):
    """Dosyanin tamami kullanilamaz: yok, bos ya da basligi yanlis."""


def normalize_baslik(ad: str) -> str:
    """' Üye No ' -> 'uye_no': kirp, Turkce harfi sadelestir, kucult, bosluk -> '_'."""
    return "_".join(ad.strip().translate(_SADE).lower().split())


def tarihe_cevir(metin: str) -> date:
    """Desteklenen tarih bicimlerini sirayla dener; hicbiri tutmazsa ValueError."""
    ham = metin.strip()
    if not ham:
        raise ValueError("tarih bos")
    for bicim in TARIH_BICIMLERI:
        try:
            return datetime.strptime(ham, bicim).date()
        except ValueError:
            continue
    raise ValueError(f"tarih bicimi taninmadi: {ham!r}")


def _zorunlu(satir: dict[str, str], alan: str) -> str:
    """Alani kirpip dondurur; bossa ValueError."""
    deger = (satir.get(alan) or "").strip()
    if not deger:
        raise ValueError(f"{alan} bos")
    return deger


def _ayraci_sez(ornek: str) -> str:
    """Ilk 1 KB'a bakarak ayraci tahmin eder; emin olamazsa virgul."""
    try:
        return csv.Sniffer().sniff(ornek, delimiters=",;").delimiter
    except csv.Error:
        return ","


def satirlari_uret(yol: Path, zorunlu_alanlar: tuple[str, ...]) -> Iterator[dict[str, str]]:
    """Dosyayi satir satir uretir (jenerator). Baslik yanlissa VeriHatasi."""
    try:
        with open(yol, encoding="utf-8-sig", newline="") as dosya:
            ayrac = _ayraci_sez(dosya.read(1024))
            dosya.seek(0)
            okuyucu = csv.DictReader(dosya, delimiter=ayrac)
            if okuyucu.fieldnames is None:
                raise VeriHatasi(f"Dosya bos: {yol.name}")
            okuyucu.fieldnames = [normalize_baslik(a) for a in okuyucu.fieldnames]
            eksik = [a for a in zorunlu_alanlar if a not in okuyucu.fieldnames]
            if eksik:
                raise VeriHatasi(f"{yol.name}: baslikta eksik sutun(lar): {', '.join(eksik)}")
            yield from okuyucu
    except FileNotFoundError as hata:
        raise VeriHatasi(f"Veri dosyasi bulunamadi: {yol}") from hata
    except UnicodeDecodeError as hata:
        raise VeriHatasi(f"{yol.name} UTF-8 degil (Excel'de 'CSV UTF-8' olarak kaydedin)") from hata


def uyeleri_oku(yol: Path, kutuphane: Kutuphane) -> None:
    """uyeler.csv dosyasini okuyup kutuphane.uyeler sozlugune ekler."""
    for no, satir in enumerate(satirlari_uret(yol, UYE_ALANLARI), start=2):
        try:
            uye = Uye(_zorunlu(satir, "uye_id"), _zorunlu(satir, "ad"))
            if uye.uye_id in kutuphane.uyeler:
                raise ValueError(f"ayni uye no iki kez: {uye.uye_id}")
        except ValueError as hata:
            kutuphane.atlananlar.append(SatirHatasi(yol.name, no, str(hata)))
            continue
        kutuphane.uyeler[uye.uye_id] = uye


def kitaplari_oku(yol: Path, kutuphane: Kutuphane) -> None:
    """kitaplar.csv dosyasini okuyup kutuphane.kitaplar sozlugune ekler."""
    for no, satir in enumerate(satirlari_uret(yol, KITAP_ALANLARI), start=2):
        try:
            kitap = Kitap(_zorunlu(satir, "kitap_id"), _zorunlu(satir, "baslik"),
                          (satir.get("yazar") or "").strip() or "bilinmiyor")
            if kitap.kitap_id in kutuphane.kitaplar:
                raise ValueError(f"ayni kitap no iki kez: {kitap.kitap_id}")
        except ValueError as hata:
            kutuphane.atlananlar.append(SatirHatasi(yol.name, no, str(hata)))
            continue
        kutuphane.kitaplar[kitap.kitap_id] = kitap


def _satiri_odunce_cevir(satir: dict[str, str], kutuphane: Kutuphane) -> Odunc:
    """Ham satiri Odunc'e cevirir; bozuksa ya da uye/kitap bilinmiyorsa ValueError."""
    uye_id = _zorunlu(satir, "uye_id")
    kitap_id = _zorunlu(satir, "kitap_id")
    if uye_id not in kutuphane.uyeler:
        raise ValueError(f"bilinmeyen uye: {uye_id}")
    if kitap_id not in kutuphane.kitaplar:
        raise ValueError(f"bilinmeyen kitap: {kitap_id}")
    iade_ham = (satir.get("iade_tarihi") or "").strip()
    return Odunc(
        uye_id=uye_id,
        kitap_id=kitap_id,
        alis_tarihi=tarihe_cevir(_zorunlu(satir, "alis_tarihi")),
        iade_tarihi=tarihe_cevir(iade_ham) if iade_ham else None,   # bos = henuz iade yok
    )


def odunclari_oku(yol: Path, kutuphane: Kutuphane) -> None:
    """odunc.csv dosyasini okur. Uyeler ve kitaplar ONCEDEN okunmus olmalidir."""
    gorulen: set[tuple[str, str, date]] = set()
    for no, satir in enumerate(satirlari_uret(yol, ODUNC_ALANLARI), start=2):
        try:
            odunc = _satiri_odunce_cevir(satir, kutuphane)
        except ValueError as hata:
            kutuphane.atlananlar.append(SatirHatasi(yol.name, no, str(hata)))
            continue
        iz = (odunc.uye_id, odunc.kitap_id, odunc.alis_tarihi)
        if iz in gorulen:                       # ayni kayit ikinci kez: alinmaz
            kutuphane.yinelenen += 1
            continue
        gorulen.add(iz)
        kutuphane.oduncler.append(odunc)


def yukle(klasor: Path) -> Kutuphane:
    """Klasordeki uc dosyayi dogru sirayla okur ve dolu bir Kutuphane dondurur."""
    kutuphane = Kutuphane()
    uyeleri_oku(klasor / "uyeler.csv", kutuphane)
    kitaplari_oku(klasor / "kitaplar.csv", kutuphane)
    odunclari_oku(klasor / "odunc.csv", kutuphane)
    if not kutuphane.oduncler:
        raise VeriHatasi(f"Hicbir gecerli odunc kaydi okunamadi ({len(kutuphane.atlananlar)} satir atlandi)")
    return kutuphane
