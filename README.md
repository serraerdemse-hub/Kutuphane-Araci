# Kütüphane Yönetim Aracı

Üye, kitap ve ödünç kayıtlarını CSV'den okuyan; gecikmeleri ve ceza tutarını (TL) hesaplayan;
menüden ya da komut satırından kullanılabilen ve rapor (metin + JSON) üreten bir Python konsol uygulaması.

YMS 301 Python ile Programlama · 9. Hafta Lab Projesi · bireysel

---

## Kurulum

Python 3.10 veya üstü gerekir (`date | None` yazımı için). Uygulamanın kendisi yalnızca standart kütüphaneyi kullanır; `pytest` sadece testler için gerekir.

```bash
git clone https://github.com/<kullanici>/kutuphane-araci.git
cd kutuphane-araci
python -m venv .venv
# Windows: .venv\Scripts\activate    ·    macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
```

## Kullanım

| Komut | Ne yapar? |
|---|---|
| `python -m kutuphane` | Menülü mod (seç → işlem → tekrar) |
| `python -m kutuphane --gecikenler` | Geciken kayıtları en çok gecikenden başlayarak listeler |
| `python -m kutuphane --ceza U01` | Bir üyenin kitap kitap ceza dökümü ve toplamı |
| `python -m kutuphane --json rapor.json` | Raporu JSON dosyasına yazar |
| `python -m kutuphane --ara madonna` | **Serbest ek:** kitap adına göre arama |
| `python -m kutuphane --ozet` | Kaç kayıt okundu, hangi satır neden atlandı |
| `--bugun 2026-12-04` | Hesap tarihini sabitler (varsayılan: bugünün tarihi) |
| `--veri KLASOR` | Farklı bir veri klasörü kullanır (varsayılan: `data/`) |
| `-v` | Atlanan her satırı log olarak yazar |
| `python -m pytest -q` | Testleri çalıştırır |

### Örnek çıktılar (`--bugun 2026-12-04` ile, `data/` üzerinde)

```text
$ python -m kutuphane --ceza U01 --bugun 2026-12-04
Not: 9 bozuk satir atlandi (ayrinti icin --ozet ya da -v).
U01 - Ayşe Yılmaz icin ceza dokumu (2026-12-04 itibariyla):
  Tutunamayanlar                  19 gun gecikme    47.50 TL
  Körlük                           5 gun gecikme    12.50 TL
  TOPLAM: 60.00 TL
```

```text
$ python -m kutuphane --gecikenler --bugun 2026-12-04
Geciken kayitlar (2026-12-04 itibariyla): 10
Uye                    Kitap                           Gecikme       Ceza  Durum
U05 - Elif Çelik       Beyaz Kale                        31 gun   77.50 TL  hala uyede
U03 - Zeynep Kaya      İnce Memed                        22 gun   55.00 TL  iade edildi
U01 - Ayşe Yılmaz      Tutunamayanlar                    19 gun   47.50 TL  hala uyede
...
Toplam ceza: 345.00 TL
```

```text
$ python -m kutuphane --ara "ENSTİTÜ"
'ENSTİTÜ' icin 1 kitap:
  K004 - Saatleri Ayarlama Enstitüsü (Ahmet Hamdi Tanpınar)  [odunc verilmis]
```

Çıkış kodları: **0** başarı · **1** veri/dosya hatası (dosya yok, başlık yanlış, üye yok) · **2** komut satırı kullanım hatası (argparse).

---

## Kural

```text
gecikme gunu = max(0, (bitis - alis gunu) - 14)     # ilk 14 gun ucretsiz
ceza         = gecikme gunu * 2.50 TL               # Decimal, 2 ondalik
```

`bitis`, kitap iade edildiyse **iade tarihi**, edilmediyse **bugün**dür (gerekçesi Tasarım Günlüğü'nde).

## Mimari

```text
kutuphane-araci/
├── kutuphane/
│   ├── __main__.py   # python -m kutuphane giris kapisi
│   ├── model.py      # Uye, Kitap, Odunc, SatirHatasi, Kutuphane (frozen dataclass + kurallar)
│   ├── cekirdek.py   # SAF is mantigi: gecikme, ceza, gecikenler, arama
│   ├── veri.py       # CSV okuma, dogrulama, temizleme, yinelenen ayiklama
│   ├── rapor.py      # metin ve JSON rapor, atomik yazma
│   ├── menu.py       # menulu dongu
│   └── cli.py        # argparse, cikis kodlari, logging
├── data/             # ornek veri (kasitli bozuk satirlar iceriyor)
├── tests/            # 57 pytest testi
├── requirements.txt
└── pytest.ini
```

Bağımlılık oku tek yönlüdür: `cli → menu → rapor → cekirdek → model` ve `cli → veri → model`.
`model.py` hiçbir proje modülünü import etmez; `cekirdek.py` dosya açmaz ve ekrana basmaz, bu yüzden testleri dosya olmadan çalışır.

## Sekiz haftanın projedeki karşılığı

| Hafta | Konu | Projede nerede? |
|---|---|---|
| 1–2 | koşul, döngü, girdi | `menu.py`: `while True` menü döngüsü, `if/elif` seçimler, geçersiz seçimde tekrar |
| 3 | sınıflar | `model.py`: `Uye`, `Kitap`, `Odunc` + `__post_init__`, `__str__`, `iade_edildi_mi` (property), `bitis_tarihi()` |
| 4 | modüller | `kutuphane/` paketi, yedi modül; `__main__.py` ile `python -m` |
| 5 | dosya / istisna / CLI | `veri.py` CSV okuma; `VeriHatasi`; `raise ... from`; `cli.py` argparse + çıkış kodları + logging |
| 6 | kalite | her imzada tip ipucu, her modül/fonksiyonda docstring, 57 test (`parametrize`, `raises`, `tmp_path`, fixture) |
| 7 | proje / Git | bu repo, adım adım commit geçmişi, `.gitignore` |
| 8 | veri katmanı | BOM (`utf-8-sig`), `,`/`;` ayraç sezgisi, başlık normalizasyonu, bozuk satır atlanıp raporlanıyor, `set` ile yinelenen ayıklama, `Decimal` ceza, atomik JSON yazma |

## Veri sözleşmesi

| Dosya | Sütunlar | Kurallar |
|---|---|---|
| `uyeler.csv` | `uye_id, ad` | `uye_id` = `U` + rakam, ad boş olamaz, aynı numara iki kez olamaz |
| `kitaplar.csv` | `kitap_id, baslik, yazar` | `kitap_id` = `K` + rakam, başlık boş olamaz (yazar boşsa "bilinmiyor") |
| `odunc.csv` | `uye_id, kitap_id, alis_tarihi, iade_tarihi` | üye ve kitap tanımlı olmalı; tarih `2026-11-05`, `05.11.2026` ya da `05/11/2026`; boş `iade_tarihi` = henüz iade edilmedi; iade alıştan önce olamaz |

Başlıklar büyük/küçük harf ve Türkçe harf fark etmeksizin tanınır (`Üye ID` = `uye_id`). Örnek verideki 9 bozuk satır ve 1 yinelenen kayıt kasıtlıdır: `python -m kutuphane --ozet` hepsini satır numarası ve sebebiyle listeler.

## Testler

```text
$ python -m pytest -q
.........................................................                [100%]
57 passed
```

| Dosya | Ne test ediliyor? |
|---|---|
| `test_cekirdek.py` | gecikme sınırları (14. ve 15. gün), ceza tutarı ve `Decimal` türü, negatif değerde `ValueError`, sıralama, arama |
| `test_model.py` | geçersiz üye no, boş başlık, iade < alış, `frozen` |
| `test_veri.py` | bozuk satır atlanıyor ve sayılıyor, yinelenen, BOM + `;`, dosya yok, başlık yanlış |
| `test_rapor.py` | JSON'da para metin olarak, atomik yazmada `.tmp` kalmıyor |
| `test_cli.py` | komutlar, çıkış kodları (0/1/2), menünün seç → işlem → tekrar akışı |

## Serbest ek özellik: kitap adına göre arama

`--ara KELIME` (ya da menüde 3) kitap başlığında geçen kelimeyi büyük/küçük harf ve Türkçe harf farkı gözetmeden arar ve kitabın rafta mı, ödünçte mi olduğunu gösterir. `"İNCE"`, `"ince"` ve `"İnce"` aynı sonucu verir, çünkü Python'un `lower()` metodu Türkçe `İ` harfini iki karaktere çevirir (8. hafta, 5.2). Bu yüzden önce `str.maketrans` ile sadeleştirip sonra küçültüyorum. Testi: `test_kitap_ara` (6 durum).

---

## Tasarım Günlüğü / Savunma

> ✍️ **Bu bölümü kendi cümlelerinle yeniden yaz.** Aşağıdakiler projede gerçekten verilmiş kararlar ve gerekçeleri. Değerlendirmenin en büyük dilimi (%25) burası, ayrıca hoca rastgele bir satır sorabilir. O yüzden her maddeyi okuyup kendi anlayışınla anlat. Katılmadığın bir karar varsa değiştir ve nedenini yaz.

1. **Neden katmanlar?** İş mantığı (`cekirdek.py`) dosya ve ekran bilmiyor. Böylece gecikme ve ceza testleri dosya açmadan, milisaniyede çalışıyor. Veri kaynağı CSV yerine başka bir şey olursa yalnızca `veri.py` değişir.
2. **Neden `Decimal`?** Para float ile hesaplanırsa `0.1 + 0.2 = 0.30000000000000004` ve `round(2.675, 2) = 2.67` gibi hatalar çıkar. Ceza `Decimal("2.50")` ile hesaplanıyor, `quantize` ile kuruşa yuvarlanıyor. JSON'a da `"47.50"` metni olarak yazılıyor, yoksa JSON onu tekrar float'a çevirirdi.
3. **İade edilmiş kitapta gecikme neden iade tarihine göre?** Föydeki formül `bugun - alis`. Ama kitabı 20 Kasım'da getiren bir üyenin cezası her gün artmaya devam etmemeli. Bu yüzden `Odunc.bitis_tarihi()` iade edildiyse iade tarihini, edilmediyse bugünü döndürüyor. Henüz iade edilmemiş kitaplarda formül föydekiyle birebir aynı.
4. **Bozuk satır politikası:** Satır *sessizce* atlanmıyor. Her atlanan satır dosya adı, satır numarası (Excel'deki numarayla aynı, başlık 1. satır) ve sebeple `SatirHatasi` olarak tutuluyor; sayısı her çalıştırmada ekrana yazılıyor. Dosyanın kendisi kullanılamıyorsa (yok, başlık yanlış, hiç geçerli kayıt yok) `VeriHatasi` ile program çökmeden 1 koduyla çıkıyor.
5. **Kurallar neden modelde?** `Uye("07", ...)` gibi geçersiz bir nesne `__post_init__` sayesinde hiç oluşturulamıyor. Böylece kural CSV'den de testten de gelse aynı yerde denetleniyor.
6. **Yinelenen kayıt:** Anahtar `(uye_id, kitap_id, alis_tarihi)`. Görülenler liste yerine `set` içinde tutuluyor: `in` kontrolü listede O(n), kümede O(1).
7. **Menü neden `girdi`/`cikti` parametresi alıyor?** `input` ve `print` doğrudan çağrılsaydı menü test edilemezdi. Parametre olunca testte hazır cevap listesi veriyorum (`test_menu_secim_islem_tekrar`).
8. **`--bugun` neden var?** Gecikme bugünün tarihine bağlı. Bu parametre olmasa yarın aynı komut farklı sonuç verirdi; README'deki örnekler ve testler tekrarlanamazdı.

## Yapay Zekâ Kullanımı

> ✍️ **Bu bölümü kendi deneyiminle doldur.** Föy açıkça istiyor: nerede yardım aldın, YZ'nin önerdiği bir kararı nerede **değiştirdin ya da reddettin**, neden?

- **Nerede yardım aldım:** Proje iskeletini, katmanların kodunu, örnek veriyi ve testleri yazarken bir yapay zekâ asistanından yardım aldım.
- **Nasıl kontrol ettim:** `python -m pytest -q` ve README'deki komutları kendim çalıştırıp çıktıları elle hesapladım. Örnek: U01 için 1 Kasım + 33 gün → 19 gün gecikme × 2,50 = 47,50 TL.
- **Değiştirdiğim / reddettiğim karar:** ✍️ *(Örneğin 3. maddedeki "iade tarihine göre gecikme" kararını föydeki formüle uygun bulmayıp değiştirebilir ya da gerekçesini kendin savunabilirsin. Bir karar seç, YZ ne önerdi, sen ne yaptın ve neden, kendi cümlelerinle yaz.)*
