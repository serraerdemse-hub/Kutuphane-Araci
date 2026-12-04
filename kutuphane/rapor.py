"""Rapor katmani: cekirdegin sonuclarini metne ve JSON'a cevirir, diske GUVENLE yazar.

Bu modul ekrana basmaz; metin DONDURUR. Basmak menu/cli katmaninin isidir.
"""
import json
import os
from datetime import date
from decimal import Decimal
from pathlib import Path

from kutuphane import cekirdek
from kutuphane.model import Kutuphane


def _tl(tutar: Decimal) -> str:
    """Decimal tutari '47.50 TL' bicimine cevirir."""
    return f"{tutar:.2f} TL"


def gecikenler_metni(k: Kutuphane, bugun: date) -> str:
    """Geciken kayitlarin tablo hali."""
    liste = cekirdek.gecikenler(k.oduncler, bugun)
    if not liste:
        return f"{bugun} itibariyla geciken kayit yok."
    satirlar = [f"Geciken kayitlar ({bugun} itibariyla): {len(liste)}",
                f"{'Uye':<22} {'Kitap':<30} {'Gecikme':>8} {'Ceza':>10}  Durum"]
    for o, gun in liste:
        uye = k.uyeler[o.uye_id]
        kitap = k.kitaplar[o.kitap_id]
        durum = "iade edildi" if o.iade_edildi_mi else "hala uyede"
        satirlar.append(f"{str(uye):<22} {kitap.baslik[:30]:<30} {gun:>5} gun "
                        f"{_tl(cekirdek.ceza_hesapla(gun)):>10}  {durum}")
    satirlar.append(f"Toplam ceza: {_tl(cekirdek.toplam_ceza(k.oduncler, bugun))}")
    return "\n".join(satirlar)


def uye_ceza_metni(k: Kutuphane, uye_id: str, bugun: date) -> str:
    """Bir uyenin ceza dokumu. Uye yoksa ValueError (cagiran yakalar)."""
    uye = k.uyeler.get(uye_id.strip().upper())
    if uye is None:
        raise ValueError(f"Boyle bir uye yok: {uye_id!r}")
    satirlar = [f"{uye} icin ceza dokumu ({bugun} itibariyla):"]
    for o in (o for o in k.oduncler if o.uye_id == uye.uye_id):
        gun = cekirdek.odunc_gecikmesi(o, bugun)
        satirlar.append(f"  {k.kitaplar[o.kitap_id].baslik:<30} {gun:>3} gun gecikme  "
                        f"{_tl(cekirdek.ceza_hesapla(gun)):>10}")
    satirlar.append(f"  TOPLAM: {_tl(cekirdek.uye_cezasi(k.oduncler, uye.uye_id, bugun))}")
    return "\n".join(satirlar)


def ozet_metni(k: Kutuphane) -> str:
    """Okuma ozeti: kac kayit alindi, kac satir neden atlandi."""
    satirlar = [f"{len(k.uyeler)} uye · {len(k.kitaplar)} kitap · {len(k.oduncler)} odunc okundu · "
                f"{len(k.atlananlar)} satir atlandi · {k.yinelenen} yinelenen"]
    for h in k.atlananlar:
        satirlar.append(f"  {h.dosya} satir {h.satir_no}: {h.sebep}")
    return "\n".join(satirlar)


def rapor_sozlugu(k: Kutuphane, bugun: date) -> dict:
    """JSON'a yazilacak sade sozluk. Para metin olarak ('47.50') yazilir: float'a donmesin."""
    return {
        "tarih": bugun.isoformat(),
        "uye_sayisi": len(k.uyeler),
        "kitap_sayisi": len(k.kitaplar),
        "odunc_sayisi": len(k.oduncler),
        "atlanan_satir": len(k.atlananlar),
        "yinelenen": k.yinelenen,
        "toplam_ceza_tl": f"{cekirdek.toplam_ceza(k.oduncler, bugun):.2f}",
        "gecikenler": [
            {
                "uye_id": o.uye_id,
                "uye": k.uyeler[o.uye_id].ad,
                "kitap": k.kitaplar[o.kitap_id].baslik,
                "alis_tarihi": o.alis_tarihi.isoformat(),
                "iade_tarihi": o.iade_tarihi.isoformat() if o.iade_tarihi else None,
                "gecikme_gunu": gun,
                "ceza_tl": f"{cekirdek.ceza_hesapla(gun):.2f}",
            }
            for o, gun in cekirdek.gecikenler(k.oduncler, bugun)
        ],
        "atlananlar": [
            {"dosya": h.dosya, "satir_no": h.satir_no, "sebep": h.sebep} for h in k.atlananlar
        ],
    }


def guvenli_yaz(yol: Path, veri: dict) -> None:
    """Atomik yazma: once .tmp dosyasina yaz, sonra os.replace ile tek hamlede yerine koy."""
    gecici = yol.with_suffix(yol.suffix + ".tmp")
    gecici.write_text(json.dumps(veri, ensure_ascii=False, indent=2), encoding="utf-8")
    os.replace(gecici, yol)


def arama_metni(k: Kutuphane, sorgu: str) -> str:
    """Kitap arama sonucunu, her kitabin su an uyede olup olmadigiyla birlikte verir."""
    bulunan = cekirdek.kitap_ara(k.kitaplar.values(), sorgu)
    if not bulunan:
        return f"'{sorgu.strip()}' icin kitap bulunamadi."
    uyede = {o.kitap_id for o in k.oduncler if not o.iade_edildi_mi}
    satirlar = [f"'{sorgu.strip()}' icin {len(bulunan)} kitap:"]
    for kitap in bulunan:
        durum = "odunc verilmis" if kitap.kitap_id in uyede else "rafta"
        satirlar.append(f"  {kitap}  [{durum}]")
    return "\n".join(satirlar)
