"""Model katmani: Uye, Kitap, Odunc siniflari ve kurallari.

Bu modul projedeki hicbir modulu import etmez (bagimlilik oku tek yonlu).
Kurallar __post_init__ icinde: gecersiz bir nesnenin var olmasi imkansizdir.
"""
from dataclasses import dataclass, field
from datetime import date


@dataclass(frozen=True, slots=True)
class Uye:
    """Kutuphane uyesi. uye_id 'U' + rakamlar bicimindedir (U01, U12)."""

    uye_id: str
    ad: str

    def __post_init__(self) -> None:
        if not (self.uye_id.startswith("U") and self.uye_id[1:].isdigit()):
            raise ValueError(f"uye no 'U' + rakam olmali: {self.uye_id!r}")
        if not self.ad.strip():
            raise ValueError("uye adi bos olamaz")

    def __str__(self) -> str:
        return f"{self.uye_id} - {self.ad}"


@dataclass(frozen=True, slots=True)
class Kitap:
    """Kutuphanedeki bir kitap. kitap_id 'K' + rakamlar bicimindedir (K001)."""

    kitap_id: str
    baslik: str
    yazar: str

    def __post_init__(self) -> None:
        if not (self.kitap_id.startswith("K") and self.kitap_id[1:].isdigit()):
            raise ValueError(f"kitap no 'K' + rakam olmali: {self.kitap_id!r}")
        if not self.baslik.strip():
            raise ValueError("kitap basligi bos olamaz")

    def __str__(self) -> str:
        return f"{self.kitap_id} - {self.baslik} ({self.yazar})"


@dataclass(frozen=True, slots=True)
class Odunc:
    """Bir uyenin bir kitabi odunc almasi. iade_tarihi None ise kitap henuz donmedi."""

    uye_id: str
    kitap_id: str
    alis_tarihi: date
    iade_tarihi: date | None = None

    def __post_init__(self) -> None:
        if self.iade_tarihi is not None and self.iade_tarihi < self.alis_tarihi:
            raise ValueError(
                f"iade tarihi alis tarihinden once olamaz: {self.iade_tarihi} < {self.alis_tarihi}"
            )

    @property
    def iade_edildi_mi(self) -> bool:
        """Kitap geri getirildiyse True."""
        return self.iade_tarihi is not None

    def bitis_tarihi(self, bugun: date) -> date:
        """Gecikme hesabinin bitis gunu: iade edildiyse iade tarihi, edilmediyse bugun."""
        return self.iade_tarihi if self.iade_tarihi is not None else bugun


@dataclass(frozen=True, slots=True)
class SatirHatasi:
    """Atlanan bir CSV satiri: hangi dosya, kacinci satir, neden."""

    dosya: str
    satir_no: int
    sebep: str


@dataclass(slots=True)
class Kutuphane:
    """Okunan tum veriyi bir arada tutan kap. Veri katmani doldurur, cekirdek okur."""

    uyeler: dict[str, Uye] = field(default_factory=dict)
    kitaplar: dict[str, Kitap] = field(default_factory=dict)
    oduncler: list[Odunc] = field(default_factory=list)
    atlananlar: list[SatirHatasi] = field(default_factory=list)
    yinelenen: int = 0
