"""Arayuz katmani: argparse ile komutlari ayristirir, ciktiyi basar, cikis kodunu dondurur.

Cikis kodlari: 0 basari · 1 veri/dosya hatasi · 2 komut satiri kullanim hatasi (argparse).
"""
import argparse
import logging
import sys
from datetime import date
from pathlib import Path

from kutuphane import rapor
from kutuphane.menu import menu_dongusu
from kutuphane.veri import VeriHatasi, tarihe_cevir, yukle

VARSAYILAN_VERI = Path(__file__).resolve().parent.parent / "data"
log = logging.getLogger("kutuphane")


def _tarih_argumani(metin: str) -> date:
    """argparse icin tarih turu: hatali tarihte argparse kendi mesajiyla 2 koduyla cikar."""
    try:
        return tarihe_cevir(metin)
    except ValueError as hata:
        raise argparse.ArgumentTypeError(str(hata)) from hata


def arguman_ayristir(argv: list[str] | None = None) -> argparse.Namespace:
    """Komut satirini ayristirir. argv verilirse (testte) sys.argv yerine o kullanilir."""
    ap = argparse.ArgumentParser(
        prog="python -m kutuphane",
        description="Kutuphane odunc kayitlarindan gecikme ve ceza (TL) raporu uretir. "
                    "Komut verilmezse menulu mod acilir.",
    )
    islem = ap.add_mutually_exclusive_group()
    islem.add_argument("--gecikenler", action="store_true", help="geciken kayitlari listele")
    islem.add_argument("--ceza", metavar="UYE_ID", help="bir uyenin toplam cezasini goster (or. U01)")
    islem.add_argument("--json", metavar="YOL", type=Path, help="raporu JSON dosyasina yaz")
    islem.add_argument("--ara", metavar="KELIME", help="kitap adina gore ara (Turkce harf duyarsiz)")
    islem.add_argument("--ozet", action="store_true", help="okuma ozeti ve atlanan satirlar")
    ap.add_argument("--veri", type=Path, default=VARSAYILAN_VERI,
                    help="uyeler.csv, kitaplar.csv, odunc.csv klasoru (varsayilan: data/)")
    ap.add_argument("--bugun", type=_tarih_argumani, default=None,
                    help="hesap tarihi, or. 2026-12-04 (varsayilan: bugunun tarihi)")
    ap.add_argument("-v", "--ayrintili", action="store_true", help="atlanan her satiri logla")
    return ap.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    """Programin giris noktasi. Int dondurur; __main__ bunu cikis koduna cevirir."""
    args = arguman_ayristir(argv)
    logging.basicConfig(level=logging.INFO if args.ayrintili else logging.WARNING,
                        format="%(levelname)s: %(message)s", stream=sys.stderr)
    bugun = args.bugun or date.today()

    try:
        k = yukle(args.veri)
    except VeriHatasi as hata:
        print(f"Hata: {hata}", file=sys.stderr)
        return 1

    for h in k.atlananlar:
        log.info("%s satir %d atlandi: %s", h.dosya, h.satir_no, h.sebep)
    if k.atlananlar:
        print(f"Not: {len(k.atlananlar)} bozuk satir atlandi (ayrinti icin --ozet ya da -v).")

    try:
        if args.gecikenler:
            print(rapor.gecikenler_metni(k, bugun))
        elif args.ceza:
            print(rapor.uye_ceza_metni(k, args.ceza, bugun))
        elif args.json:
            rapor.guvenli_yaz(args.json, rapor.rapor_sozlugu(k, bugun))
            print(f"Rapor yazildi: {args.json}")
        elif args.ara:
            print(rapor.arama_metni(k, args.ara))
        elif args.ozet:
            print(rapor.ozet_metni(k))
        else:
            menu_dongusu(k, bugun)
    except ValueError as hata:
        print(f"Hata: {hata}", file=sys.stderr)
        return 1
    except OSError as hata:
        print(f"Hata: dosya yazilamadi: {hata}", file=sys.stderr)
        return 1
    return 0
