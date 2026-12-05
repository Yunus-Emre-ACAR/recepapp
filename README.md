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
└── data/
    ├── rooms.json         # Oda kayıtları
    ├── reservation.json   # Rezervasyon kayıtları
    └── admin.json         # Admin kullanıcıları
```

Dosya açıklamaları planlanan sorumlulukları gösterir; modüller yazıldıkça güncellenmelidir.

## Veri dosyaları

`data/` altındaki JSON dosyaları boş liste (`[]`) ile başlar, böylece ilk çalıştırmada `json.load()` hata vermez.

## Çalıştırma

```bash
python3 main.py
```
