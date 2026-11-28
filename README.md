# recepapp

Python ile geliştirilen bir otel rezervasyon (resepsiyon) uygulaması. Proje şu an iskelet aşamasındadır: dosya yapısı hazır, modüllerin içi henüz yazılmadı.

## Proje yapısı

```
recepapp/
├── main.py            # Uygulamanın giriş noktası
├── models.py          # Veri modelleri (oda, rezervasyon, admin vb.)
├── hotel.py           # Otel iş mantığı (rezervasyon yapma/iptal, oda durumu)
├── storage.py         # Data/ klasöründeki JSON dosyalarını okuma/yazma
├── validators.py      # Girdi doğrulama (tarih, isim, oda numarası vb.)
├── gui/
│   ├── app.py         # Arayüzün ana penceresi ve ekranlar arası geçiş
│   ├── home.py        # Ana sayfa
│   ├── customer.py    # Müşteri ekranı
│   └── admin.py       # Admin ekranı
├── Data/
│   ├── rooms.json         # Oda kayıtları
│   ├── reservation.json   # Rezervasyon kayıtları
│   └── admin.json         # Admin kullanıcıları
└── .claude/agents/    # Claude Code agent tanımları (aşağıya bakın)
```

Dosya açıklamaları planlanan sorumlulukları gösterir; modüller yazıldıkça güncellenmelidir.

## Veri dosyaları

`Data/` altındaki JSON dosyaları boş liste (`[]`) ile başlar, böylece ilk çalıştırmada `json.load()` hata vermez. Klasör adı büyük harfle `Data`'dır; Linux'ta yol yazarken buna dikkat edin (`Data/rooms.json`).

## Çalıştırma

```bash
python3 main.py
```

## Claude Code ile geliştirme

Projede bir orkestratör ve üç alt agent tanımlıdır:

| Agent | Model | Görev |
|---|---|---|
| `orchestrator` | Opus | Görevi analiz eder, alt görevlere böler ve dağıtır, sonuçları doğrular |
| `opus-worker` | Opus | Zor/kritik alt görevler |
| `sonnet-worker-1` | Sonnet | Net tanımlı alt görevler |
| `sonnet-worker-2` | Sonnet | Net tanımlı alt görevler |

Orkestratörü ana oturum olarak başlatın (alt agent'lar başka alt agent başlatamadığı için bu gereklidir):

```bash
claude --agent orchestrator
```
