# recepapp

Python ile geliştirilen bir otel rezervasyon (resepsiyon) uygulaması. Proje şu an iskelet aşamasındadır: dosya yapısı hazır, modüllerin içi henüz yazılmadı.

## Proje yapısı

```
recepapp/
├── main.py            # Uygulamanın giriş noktası
├── models.py          # Veri modelleri (oda, rezervasyon, admin vb.)
├── hotel.py           # Otel iş mantığı (rezervasyon yapma/iptal, oda durumu)
├── storage.py         # data/ klasöründeki JSON dosyalarını okuma/yazma
├── validators.py      # Girdi doğrulama (tarih, isim, oda numarası vb.)
├── gui/
│   ├── app.py         # Arayüzün ana penceresi ve ekranlar arası geçiş
│   ├── home.py        # Ana sayfa
│   ├── customer.py    # Müşteri ekranı
│   └── admin.py       # Admin ekranı
├── tests/
│   └── __init__.py    # Birim testleri
└── data/
    ├── rooms.json         # Oda kayıtları
    ├── reservations.json  # Rezervasyon kayıtları
    └── admin.json         # Admin giriş bilgileri
```

Dosya açıklamaları planlanan sorumlulukları gösterir; modüller yazıldıkça güncellenmelidir.

## Veri dosyaları

Tarihler `GG.AA.YYYY` biçiminde metin (string) olarak saklanır.

**`data/rooms.json`**: Örnek 20 odanın listesi. Anahtarlar: `no`, `tip`, `kapasite`, `gecelik_fiyat`. Tipler: `tek` / `çift` / `aile` / `suit`.

```json
{"no": 101, "tip": "tek", "kapasite": 1, "gecelik_fiyat": 1000.0}
```

**`data/reservations.json`**: Boş liste (`[]`) ile başlar. Anahtarlar: `id`, `ad`, `soyad`, `telefon`, `oda_no`, `giris`, `cikis`, `kisi_sayisi`, `toplam_ucret`, `durum`. Durum `aktif` veya `iptal` olabilir.

```json
{
  "id": 1,
  "ad": "Ali",
  "soyad": "Yılmaz",
  "telefon": "05551234567",
  "oda_no": 101,
  "giris": "10.03.2025",
  "cikis": "12.03.2025",
  "kisi_sayisi": 1,
  "toplam_ucret": 2000.0,
  "durum": "aktif"
}
```

**`data/admin.json`**: Tek bir nesne (liste değil).

```json
{"kullanici_adi": "admin", "sifre": "..."}
```

## Çalıştırma

```bash
python3 main.py
```

## Örnek veri (demo)

Sunum için gerçekçi örnek oda ve rezervasyon verisi üretmek için:

```bash
python3 seed_data.py          # mevcut veri varsa onay ister
python3 seed_data.py --evet   # onay sormadan devam eder
```

Mevcut `rooms.json` ve `reservations.json` dosyaları değiştirilmeden önce `data/yedek/` altına zaman damgalı olarak yedeklenir (`admin.json`'a dokunulmaz). Rezervasyon tarihleri script'in çalıştırıldığı güne göre ayarlanır; bu yüzden sunumdan hemen önce çalıştırmak yeterlidir.
