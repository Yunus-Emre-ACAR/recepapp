# recepapp – Mini Otel Rezervasyon Sistemi

Python ve Tkinter ile yazılmış, **Müşteri** ve **Yönetici** panelli bir otel rezervasyon uygulamasıdır. Veriler `data/` altında JSON dosyalarında tutulur. İş mantığı (`hotel.py` içindeki `Hotel` sınıfı) arayüzden (`gui/`) ayrıdır; arayüz yalnızca `Hotel` metotlarını çağırır.

## Özellikler

- **Müşteri paneli** (`gui/customer.py`), sekmeler: Odalar, Uygun Oda Ara, Rezervasyon Yap, Rezervasyon Sorgula / İptal.
- **Yönetici girişi ve paneli** (`gui/admin.py`), bölümler: Özet, Oda Yönetimi, Rezervasyon Yönetimi, Müşteriler, Doluluk, Gelir ve İstatistik.
- **Oda filtreleme:** oda tipine ve fiyat aralığına göre (`Hotel.filter_rooms`).
- **Uzun konaklama indirimi:** 7 ve üzeri gecede %10 (`hotel.py` içinde `DISCOUNT_MIN_NIGHTS`, `DISCOUNT_RATE`; hesap `Hotel.price_breakdown`).
- **Gelir grafiği:** oda tipine göre gelir (`gui/charts.py`, opsiyonel matplotlib).
- **Takvimden tarih seçimi:** tkinter ile yazılmış kendi takvimi (`gui/date_picker.py`); tarih elle de yazılabilir.
- Gece sayısı, ücret ve istatistikler her zaman verilerden hesaplanır; hatalı girişlerde program çökmez, sebep `messagebox` ile gösterilir.

## Gereksinimler

- **Python 3.10 veya üzeri** (kodda `X | None` tip ipuçları kullanılır).
- **tkinter.** Linux'ta ayrı paket olabilir; ör. Debian/Ubuntu için `python3-tk`.
- **Opsiyonel:** gelir grafiği için matplotlib ve Pillow'un ImageTk desteği (Debian/Ubuntu: `python3-matplotlib python3-pil.imagetk`, ya da `pip install matplotlib pillow`). Yüklü değilse uygulama yine çalışır, yalnızca yönetici panelindeki "Gelir Grafiğini Göster" butonu devre dışı kalır.
- Başka üçüncü parti bağımlılık yoktur (`json`, `datetime`, `pathlib`, `hashlib`, `hmac`, `secrets` vb. standart kütüphane).

## Çalıştırma

```bash
python3 main.py
```

Yönetici kullanıcı adı ve şifresi `data/admin.json` dosyasındadır; şifre düz metin değil, tuzlu hash olarak saklanır (ayrıntı ve şifre değiştirme komutu için aşağıdaki `data/admin.json` bölümüne bakın).

## Örnek veri (demo)

Sunum için gerçekçi örnek oda ve rezervasyon verisi üretmek için:

```bash
python3 seed_data.py          # mevcut veri varsa onay ister
python3 seed_data.py --evet   # onay sormadan devam eder
```

20 oda ve 25 rezervasyon yazar. Mevcut `rooms.json` ve `reservations.json` dosyaları değiştirilmeden önce `data/yedek/` altına zaman damgalı olarak yedeklenir (`admin.json`'a dokunulmaz). Rezervasyon tarihleri script'in çalıştırıldığı güne göre ayarlanır; bu yüzden sunumdan hemen önce çalıştırmak yeterlidir.

## Testler

```bash
python3 -m unittest discover -s tests
```

Testler (`tests/test_hotel.py`, `tests/test_save_errors.py`) geçici bir klasör kullanır; gerçek `data/` dosyalarına dokunmaz.

## Proje yapısı

```
recepapp/
├── main.py              # Uygulamanın giriş noktası
├── models.py            # Veri modelleri (Room, Reservation) ve tarih yardımcıları
├── hotel.py             # Hotel sınıfı: iş mantığı (rezervasyon, iptal, arama, filtre, fiyat, istatistik)
├── storage.py           # data/ altındaki JSON dosyalarını okuma/yazma
├── validators.py        # Girdi doğrulama (tarih, isim, telefon, oda numarası vb.)
├── seed_data.py         # Demo verisi üretir (yedek alır, onay ister)
├── gui/
│   ├── app.py           # Ana pencere ve ekranlar arası geçiş
│   ├── home.py          # Ana sayfa
│   ├── customer.py      # Müşteri paneli
│   ├── admin.py         # Yönetici girişi ve paneli
│   ├── widgets.py       # Ortak arayüz parçaları (tablolar, fiyat biçimi vb.)
│   ├── date_picker.py   # Takvimden tarih seçici
│   └── charts.py        # Gelir grafiği (opsiyonel matplotlib)
├── tests/
│   ├── test_hotel.py        # İş mantığı testleri
│   └── test_save_errors.py  # Kaydetme hatası testleri
├── data/
│   ├── rooms.json           # Oda kayıtları
│   ├── reservations.json    # Rezervasyon kayıtları
│   └── admin.json           # Yönetici giriş bilgileri
└── docs/
    ├── test_senaryolari.md  # Elle test senaryoları
    ├── ekran_goruntuleri.md # Ekran görüntüsü listesi
    └── flowcharts/          # Akış şemaları (.mmd ve .png)
```

## Veri dosyaları

Tarihler `GG.AA.YYYY` biçiminde metin (string) olarak saklanır.

**`data/rooms.json`**: Oda listesi. Anahtarlar: `no`, `tip`, `kapasite`, `gecelik_fiyat`. Tipler: `tek` / `çift` / `aile` / `suit`.

```json
{"no": 101, "tip": "tek", "kapasite": 1, "gecelik_fiyat": 1000.0}
```

**`data/reservations.json`**: Rezervasyon listesi. Anahtarlar: `id`, `ad`, `soyad`, `telefon`, `oda_no`, `giris`, `cikis`, `kisi_sayisi`, `toplam_ucret`, `durum`, `indirim`. `toplam_ucret`, indirim düşüldükten sonraki tutardır; `indirim` rezervasyon anında uygulanan indirim tutarıdır (alanı olmayan eski kayıtlarda 0 sayılır). JSON'da `durum` yalnızca `aktif` veya `iptal` olur; "tamamlandı" durumu kaydedilmez, ekranda çıkış tarihinden türetilir.

```json
{
  "id": 1,
  "ad": "Ali",
  "soyad": "Yılmaz",
  "telefon": "05551234567",
  "oda_no": 101,
  "giris": "10.03.2027",
  "cikis": "12.03.2027",
  "kisi_sayisi": 1,
  "toplam_ucret": 2000.0,
  "durum": "aktif",
  "indirim": 0.0
}
```

**`data/admin.json`**: Tek bir nesne (liste değil). Şifrenin kendisi saklanmaz: rastgele 16 baytlık `tuz` ile PBKDF2-HMAC-SHA256 (`hashlib.pbkdf2_hmac`, 200.000 tekrar) hesaplanır ve sonuç `sifre_hash` olarak hex metin hâlinde yazılır. Girişte aynı hesap tekrarlanır ve `hmac.compare_digest` ile karşılaştırılır.

```json
{"kullanici_adi": "admin", "tuz": "<hex>", "sifre_hash": "<hex>"}
```

Kullanıcı adını veya şifreyi değiştirmek (ya da dosyayı yeniden oluşturmak) için repo kökünden:

```bash
python3 -c "import getpass, hotel; hotel.write_admin('admin', getpass.getpass('Şifre: '))"
```

Şifre ekranda görünmez ve komut geçmişine düşmez. Düz metin şifre içeren eski format (`"sifre"` alanı) kabul edilmez; giriş ekranında hata gösterilir ve dosyanın bu komutla yeniden oluşturulması gerekir.

## Kurallar

- Tarih biçimi `GG.AA.YYYY`; gece sayısı ve ücret otomatik hesaplanır, kullanıcıdan alınmaz.
- Tarih çakışması: `yeni_giris < mevcut_cikis and yeni_cikis > mevcut_giris`. Çıkış günü yeni giriş için müsaittir.
- İptal edilen rezervasyonlar çakışma kontrolünde sayılmaz.
- 7 ve üzeri gecelik konaklamada ara toplamdan %10 indirim uygulanır.

## Dokümanlar

- [Akış şemaları](docs/flowcharts/) (6 Mermaid şeması, `.mmd` ve `.png`)
- [Test senaryoları](docs/test_senaryolari.md)
- [Ekran görüntüsü listesi](docs/ekran_goruntuleri.md)
