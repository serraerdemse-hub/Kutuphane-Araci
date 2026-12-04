# Kütüphane Yönetim Aracı

Üye, kitap ve ödünç kayıtlarını CSV dosyalarından okuyan; gecikme günlerini ve ceza tutarlarını hesaplayan Python konsol uygulaması. Hem terminal üzerinden tek seferlik komutlarla hem de etkileşimli menü üzerinden çalışır; çıktıları ekrana basabilir veya JSON formatında dışa aktarabilir.

**Ders:** YMS 301 Python ile Programlama · 9. Hafta Lab Projesi (Bireysel)

---

## Kurulum ve Çalıştırma

Uygulama tip tanımlamalarında `date | None` yapısını kullandığı için **Python 3.10 veya üzeri** bir sürüm gerektirir. Projenin kendisi yalnızca Python standart kütüphanelerini kullanır; `requirements.txt` içindeki `pytest` paketi sadece birim testlerini çalıştırmak içindir.

```bash
git clone [https://github.com/serraerdemse-hub/kutuphane-araci.git](https://github.com/serraerdemse-hub/kutuphane-araci.git)
cd kutuphane-araci
python -m venv .venv

# Sanal ortamı aktifleştirme:
# Windows için:
.venv\Scripts\activate
# macOS / Linux için:
source .venv/bin/activate

pip install -r requirements.txt
```

### Temel Kullanım Komutları

Projeyi etkileşimli menüyle başlatmak için doğrudan modül adıyla çalıştırabilirsiniz:

```bash
python -m kutuphane
```

Doğrudan komut satırı argümanlarıyla kullanmak için ise şu seçenekler mevcuttur:

* **Geciken kitapları listeleme:** `python -m kutuphane --gecikenler` (En çok gecikenden başlayarak sıralar)
* **Üye bazlı ceza dökümü:** `python -m kutuphane --ceza U01`
* **Kitap adına göre arama:** `python -m kutuphane --ara madonna`
* **Raporu JSON olarak kaydetme:** `python -m kutuphane --json rapor.json`
* **Veri okuma ve hata özeti:** `python -m kutuphane --ozet` (Okunan ve atlanan satırların dökümünü verir)
* **Tarih sabitleme:** `--bugun 2026-12-04` (Varsayılan olarak sistem tarihini alır, test ve karşılaştırma için sabitlenebilir)
* **Farklı veri klasörü:** `--veri KLASOR_ADI` (Varsayılan: `data/`)
* **Detaylı loglama:** `-v` (Atlanan hatalı satırları çalıştırma anında ekrana basar)
* **Testleri çalıştırma:** `python -m pytest -q`

### Örnek Çalıştırma Çıktıları

`--bugun 2026-12-04` parametresi ve varsayılan `data/` klasörü ile alınan örnek sonuçlar:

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

**Çıkış Kodları (Exit Codes):**
* `0`: İşlem başarıyla tamamlandı.
* `1`: Veri veya dosya hatası (Eksik dosya, bozuk CSV başlığı veya sistemde olmayan üye ID'si).
* `2`: Komut satırı argüman hatası (`argparse` tarafından üretilir).

---

## Ceza Hesaplama Kuralı ve Veri Yapısı

Ödünç alınan her kitap için ilk **14 gün** ücretsizdir. 14 günü aşan her gün için **2.50 TL** gecikme cezası uygulanır:

```text
gecikme_gunu = max(0, (bitis_tarihi - alis_tarihi) - 14)
ceza_tutari  = gecikme_gunu * 2.50
```

Buradaki `bitis_tarihi`, kitap teslim edildiyse üyenin kitabı getirdiği **iade tarihi**, henüz teslim edilmediyse sorgunun yapıldığı **bugünün tarihi** olarak alınır.

### CSV Dosya Kuralları
* **`uyeler.csv` (`uye_id, ad`):** Üye numarası `U` harfi ile başlamalı ve rakamla devam etmelidir (`U01` gibi). İsim boş bırakılamaz ve aynı ID tekrar edemez.
* **`kitaplar.csv` (`kitap_id, baslik, yazar`):** Kitap numarası `K` + rakam formatında olmalıdır. Başlık zorunludur; yazar alanı boşsa sistem otomatik olarak `"bilinmiyor"` atar.
* **`odunc.csv` (`uye_id, kitap_id, alis_tarihi, iade_tarihi`):** Kayıttaki üye ve kitabın ilgili listelerde tanımlı olması gerekir. Tarihler `YYYY-AA-GG`, `GG.AA.YYYY` veya `GG/AA/YYYY` formatlarında kabul edilir. Boş `iade_tarihi` kitabın hâlâ üyede olduğunu gösterir; iade tarihi alış tarihinden önce olamaz.

*Not: Başlıklar okunurken büyük/küçük harf ve Türkçe karakter farkları normalize edilir (`Üye ID` ile `uye_id` aynı kabul edilir). `data/` klasöründeki kasıtlı bırakılmış 9 bozuk satır ve 1 mükerrer kayıt program tarafından ayıklanır.*

---

## Proje Mimarisi

Kodun okunabilirliğini artırmak ve test yazımını kolaylaştırmak için sorumluluklar modüllere ayrıldı:

```text
kutuphane-araci/
├── kutuphane/
│   ├── __main__.py   # python -m kutuphane giriş noktası
│   ├── model.py      # Uye, Kitap, Odunc, SatirHatasi veri sınıfları ve doğrulama kuralları
│   ├── cekirdek.py   # Gecikme, ceza hesaplama, sıralama ve arama mantığı
│   ├── veri.py       # CSV okuma, tarih ayrıştırma, bozuk satır ve tekrar temizliği
│   ├── rapor.py      # Metin ve JSON çıktı üretimi
│   ├── menu.py       # Etkileşimli terminal menüsü
│   └── cli.py        # Argüman yönetimi (argparse), çıkış kodları ve loglama
├── data/             # Örnek veri seti
├── tests/            # 57 adet pytest birim testi
├── requirements.txt
└── pytest.ini
```

Modüller arası bağımlılık tek yönlü tutulmuştur: `cli → menu → rapor → cekirdek → model` ve `cli → veri → model`. Temel iş mantığını barındıran `cekirdek.py` hiçbir dosya okuma/yazma veya ekrana yazdırma işlemi yapmaz; bu sayede testler dışa bağımlılık olmadan doğrudan bellek üzerinde çalışır.

### Ek Özellik: Türkçe Duyarlı Kitap Arama (`--ara`)
Menüdeki 3. seçenek veya `--ara` parametresi ile kitap adında arama yapılabilir. Python'da standart `.lower()` metodu Türkçe büyük `İ` harfini dönüştürürken karakter kaymasına (`i̇`) yol açabildiği için, arama öncesinde `str.maketrans` ile Türkçe karakterleri sadeleştirip ardından küçük harfe çeviren bir normalizasyon fonksiyonu ekledim. Böylece `"İNCE"`, `"ince"` ve `"İnce"` aramalarının tamamı eşleşiyor.

---

## Tasarım Kararları ve Savunma

Projeyi geliştirirken aldığım temel mimari kararlar ve gerekçeleri şunlardır:

1. **İş mantığının I/O işlemlerinden ayrılması:** Gecikme ve ceza hesaplamalarını `cekirdek.py` içinde saf fonksiyonlar olarak tuttum. İleride veriler CSV yerine bir veritabanından (örneğin SQLite) okunmak istenirse yalnızca `veri.py` modülünü güncellemek yeterli olacaktır.
2. **Para biriminde `Decimal` kullanımı:** Kayan noktalı sayılarda (`float`) yaşanan hassasiyet kayıplarını önlemek için ceza hesaplamalarında Python'ın `Decimal` sınıfını kullandım ve `quantize` ile 2 ondalık basamağa sabitledim. JSON çıktısında da veri kaybı olmaması için tutarlar metin (`"47.50"`) olarak saklanıyor.
3. **İade edilmiş kitaplarda ceza hesabı:** Kitabını zamanında veya gecikmeli olarak teslim etmiş bir üyenin borcu teslim ettiği gün donmalıdır. Bu nedenle `Odunc` sınıfındaki `bitis_tarihi()` metodu, kitap iade edildiyse iade tarihini, edilmediyse bugünü baz alacak şekilde kurgulandı.
4. **Hatalı verilerin sessizce geçilmemesi:** CSV dosyalarındaki bozuk satırlar programı çökertmek yerine `SatirHatasi` nesnesi olarak kayıt altına alınıyor (Excel satır numarasıyla uyumlu olacak şekilde). Kullanıcıya her çalıştırmada kaç satırın atlandığı bilgisi veriliyor; dosyanın hiç bulunamaması veya başlıkların tamamen yanlış olması durumunda ise `VeriHatasi` fırlatılarak program `1` çıkış koduyla sonlandırılıyor.
5. **Veri doğrulamanın model katmanında yapılması:** `Uye` ve `Kitap` sınıflarında `__post_init__` kullanarak geçersiz ID veya boş başlık gibi durumların nesne oluşturulma aşamasında engellenmesini sağladım. Böylece veri ister CSV'den gelsin ister test fonksiyonundan üretilsin aynı kurallara tabi oluyor.
6. **Yinelenen kayıt kontrolünde `set` kullanımı:** Aynı üyenin aynı kitabı aynı tarihte birden fazla kez ödünç almış gibi göründüğü mükerrer kayıtları ayıklarken arama maliyetini $O(1)$ seviyesinde tutmak için liste yerine küme (`set`) yapısını tercih ettim.
7. **Test edilebilir menü ve tarih parametreleri:** `menu.py` içindeki fonksiyonların `input` ve `print` yerine parametre olarak akış alması sayesinde menü döngüsü birim testlerle simüle edilebiliyor. Benzer şekilde `--bugun` parametresi, zamana bağlı gecikme testlerinin her gün aynı sonucu vermesini sağlıyor.

---

## Yapay Zekâ Kullanımı Beyanı

* **Destek Alınan Alanlar:** Proje klasör yapısının oluşturulması, 57 farklı senaryoyu kapsayan `pytest` testlerinin şablonlarının hazırlanması ve CSV okuma sırasında karşılaşılan farklı tarih formatlarının (`YYYY-AA-GG`, `GG.AA.YYYY`) ayrıştırılması aşamalarında yapay zekâ asistanından faydalandım.
* **Doğrulama Süreci:** Üretilen tüm test senaryolarını `python -m pytest -q` komutuyla çalıştırdım. Ayrıca `data/` klasöründeki `U01` ve `U05` kullanıcılarının gecikme günlerini ve ceza tutarlarını (örneğin 33 günlük ödünç süresi için 19 gün gecikme × 2.50 TL = 47.50 TL) kağıt üzerinde manuel hesaplayarak program çıktılarıyla karşılaştırdım.
* **Değiştirilen / Reddedilen Öneri:** Yapay zekâ ilk aşamada tüm hatalı CSV satırlarında programın doğrudan `ValueError` fırlatarak durmasını (fail-fast) önermişti. Ancak gerçek hayat senaryolarında tek bir bozuk satır yüzünden tüm kütüphane raporunun alınamaması kullanışlı olmadığı için bu yaklaşımı reddettim; bunun yerine hatalı satırları `SatirHatasi` listesinde toplayıp kullanıcıya `--ozet` ile raporlayan yapıyı kurguladım.
