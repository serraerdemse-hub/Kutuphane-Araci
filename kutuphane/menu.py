"""Menu katmani: secim -> islem -> tekrar dongusu.

girdi/cikti fonksiyonlari parametre olarak alinir; boylece menu testte
gercek klavye olmadan, hazir bir cevap listesiyle calistirilabilir.
"""
from collections.abc import Callable
from datetime import date
from pathlib import Path

from kutuphane import rapor
from kutuphane.model import Kutuphane

MENU = """
========== KUTUPHANE YONETIM ARACI ==========
 1) Geciken kayitlar
 2) Uye ceza sorgula
 3) Kitap ara (ada gore)
 4) Okuma ozeti / atlanan satirlar
 5) JSON rapor yaz
 0) Cikis
============================================="""


def menu_dongusu(k: Kutuphane, bugun: date,
                 girdi: Callable[[str], str] = input,
                 cikti: Callable[[str], None] = print) -> None:
    """Kullanici 0 secene kadar menuyu gosterir. Hatali secim programi durdurmaz."""
    while True:
        cikti(MENU)
        try:
            secim = girdi("Seciminiz: ").strip()
        except (EOFError, KeyboardInterrupt):   # Ctrl+D / Ctrl+C: cokmeden cik
            cikti("\nCikiliyor.")
            break
        if secim == "0":
            cikti("Gule gule!")
            break
        try:
            if secim == "1":
                cikti(rapor.gecikenler_metni(k, bugun))
            elif secim == "2":
                cikti(rapor.uye_ceza_metni(k, girdi("Uye no (or. U01): "), bugun))
            elif secim == "3":
                cikti(rapor.arama_metni(k, girdi("Aranacak kelime: ")))
            elif secim == "4":
                cikti(rapor.ozet_metni(k))
            elif secim == "5":
                yol = Path(girdi("Dosya adi [rapor.json]: ").strip() or "rapor.json")
                rapor.guvenli_yaz(yol, rapor.rapor_sozlugu(k, bugun))
                cikti(f"Rapor yazildi: {yol}")
            else:
                cikti(f"Gecersiz secim: {secim!r} (0-5 arasi bir sayi girin)")
        except ValueError as hata:          # or. olmayan uye no
            cikti(f"Hata: {hata}")
        except OSError as hata:             # or. yazma izni yok
            cikti(f"Dosya yazilamadi: {hata}")
