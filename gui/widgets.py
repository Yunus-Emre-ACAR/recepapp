"""Müşteri ve yönetici panellerinin ortak kullandığı arayüz yardımcıları.

Burada yalnızca gösterim biçimlendirmesi ve widget kurulumu yapılır; iş mantığı yoktur.
"""

import tkinter as tk
from tkinter import messagebox, ttk

from gui.date_picker import add_calendar_button
from gui.theme import (CANCELLED_FG, DANGER, MUTED, ROW_ALT, SUCCESS, SURFACE,
                       TEXT, ZEBRA_TAGS)
from hotel import DISCOUNT_MIN_NIGHTS, DISCOUNT_RATE
from models import STATUS_ACTIVE, STATUS_CANCELLED, STATUS_COMPLETED

# Oda tablolarının sütunları: (anahtar, başlık, genişlik).
ROOM_COLUMNS = (
    ("no", "Oda No", 90),
    ("tip", "Tip", 120),
    ("kapasite", "Kapasite", 90),
    ("fiyat", "Gecelik Fiyat", 150),
)

# Rezervasyon bilgi kutusunda gösterilen alanlar: (anahtar, başlık).
DETAIL_FIELDS = (
    ("id", "Rezervasyon No"),
    ("ad_soyad", "Ad Soyad"),
    ("telefon", "Telefon"),
    ("oda_no", "Oda No"),
    ("oda_tipi", "Oda Tipi"),
    ("giris", "Giriş Tarihi"),
    ("cikis", "Çıkış Tarihi"),
    ("gece", "Gece Sayısı"),
    ("kisi_sayisi", "Kişi Sayısı"),
    ("gecelik_fiyat", "Gecelik Fiyat"),
    ("toplam_ucret", "Toplam Ücret"),
    ("durum", "Durum"),
)

# Rezervasyon durumunun ekranda okunaklı gösterimi.
STATUS_TEXTS = {
    STATUS_ACTIVE: "Aktif",
    STATUS_COMPLETED: "Tamamlandı",
    STATUS_CANCELLED: "İptal Edildi",
}

# Durum değerinin bilgi kutusundaki rengi.
STATUS_COLORS = {STATUS_ACTIVE: SUCCESS, STATUS_CANCELLED: DANGER, STATUS_COMPLETED: MUTED}

# Tabloda durum satırlarına verilen etiketler (renkleri create_table'da tanımlanır).
STATUS_TAGS = {
    STATUS_ACTIVE: "status_active",
    STATUS_COMPLETED: "status_completed",
    STATUS_CANCELLED: "status_cancelled",
}

# Sağa hizalanan (sayısal) tablo sütunlarının anahtarları.
RIGHT_ALIGNED_COLUMNS = {"kapasite", "fiyat", "ucret", "kisi", "toplam", "gelir"}

DATE_HINT = "GG.AA.YYYY"

# Oda tiplerinin kartlarda görünen uzun adları.
ROOM_TITLES = {"tek": "Tek Kişilik Oda", "çift": "Çift Kişilik Oda", "aile": "Aile Odası", "suit": "Suit Oda"}

# İndirim metinleri yalnızca gösterim içindir; indirim Hotel'de hesaplanır.
DISCOUNT_PERCENT = f"%{DISCOUNT_RATE * 100:.0f}"
DISCOUNT_NOTE = f"{DISCOUNT_MIN_NIGHTS} gece ve üzeri konaklamada {DISCOUNT_PERCENT} indirim uygulanır."

DETAIL_GRID_COLUMNS = 3  # Müşteri panelindeki rezervasyon kartında yan yana duran alan sayısı


def _to_turkish_number(text: str) -> str:
    """İngilizce ayırıcıları Türkçeye çevirir: virgül <-> nokta."""
    return text.replace(",", "#").replace(".", ",").replace("#", ".")


def format_price(value: float) -> str:
    """Fiyatı Türkçe biçimde metne çevirir (ör. 1000.0 -> '1.000,00 TL')."""
    return _to_turkish_number(f"{value:,.2f}") + " TL"


def format_price_short(value: float) -> str:
    """Fiyatı kısa gösterir: tam sayıysa ondalıksız ('1.600 TL'), değilse format_price gibi."""
    if float(value).is_integer():
        return _to_turkish_number(f"{value:,.0f}") + " TL"
    return format_price(value)


def format_percent(value: float) -> str:
    """Yüzdeyi Türkçe biçimde metne çevirir (ör. 75.0 -> '%75,0')."""
    return "%" + _to_turkish_number(f"{value:,.1f}")


def status_text(durum: str) -> str:
    """Rezervasyon durumunu okunaklı metne çevirir; bilinmeyen durum olduğu gibi döner."""
    return STATUS_TEXTS.get(durum, durum)


def room_type_text(tip: str) -> str:
    """Oda tipini ekranda gösterilecek biçime çevirir ('çift' -> 'Çift'); veri değişmez."""
    return tip.capitalize()


def room_title(tip: str) -> str:
    """Oda tipinin uzun adını döner ('çift' -> 'Çift Kişilik Oda'); bilinmeyen tipte tipin kendisini döner."""
    return ROOM_TITLES.get(tip, room_type_text(tip))


def status_tag(durum: str) -> str:
    """Durumun tablo etiketini döner; bilinmeyen durumda aktif etiketi (normal görünüm) döner."""
    return STATUS_TAGS.get(durum, STATUS_TAGS[STATUS_ACTIVE])


def set_enabled(widget, enabled: bool) -> None:
    """Butonu (veya giriş kutusunu) etkinleştirir ya da devre dışı bırakır."""
    widget.configure(state="normal" if enabled else "disabled")


def add_form_row(parent, row: int, label: str, hint: str = "", widget_class=ttk.Entry,
                 calendar: bool = False):
    """Etiket, giriş kutusu, (istenirse) takvim butonu ve (varsa) ipucundan oluşan bir form satırı ekler; giriş kutusunu döner."""
    ttk.Label(parent, text=label).grid(row=row, column=0, sticky="w", padx=5, pady=4)
    widget = widget_class(parent, width=25)
    widget.grid(row=row, column=1, sticky="w", padx=5, pady=4)
    if calendar:
        add_calendar_button(parent, widget).grid(row=row, column=2, sticky="w", padx=5)
    if hint:
        ttk.Label(parent, text=hint, style="Muted.TLabel").grid(row=row, column=3, sticky="w", padx=5)
    return widget


def create_top_bar(parent, subtitle: str, buttons) -> ttk.Frame:
    """Lacivert üst şeridi oluşturur (yerleştirmez): solda marka, sağda (metin, stil, komut) butonları."""
    bar = ttk.Frame(parent, style="Navy.TFrame", padding=(24, 12))
    ttk.Label(bar, text="Mini Otel", style="Brand.TLabel").pack(side="left")
    ttk.Label(bar, text=subtitle, style="NavyMuted.TLabel").pack(side="left", padx=(12, 0), pady=(4, 0))
    button_box = ttk.Frame(bar, style="Navy.TFrame")
    button_box.pack(side="right")
    for text, style, command in buttons:
        ttk.Button(button_box, text=text, style=style, command=command).pack(side="left", padx=(8, 0))
    return bar


def create_page_title(parent, title: str, subtitle: str) -> ttk.Frame:
    """Sayfa zemininde büyük başlık ve altında açıklama oluşturur (yerleştirmez)."""
    header = ttk.Frame(parent, style="Page.TFrame")
    ttk.Label(header, text=title, style="PageTitle.TLabel").pack(anchor="w")
    ttk.Label(header, text=subtitle, style="PageMuted.TLabel").pack(anchor="w")
    return header


def create_card(parent, title: str) -> ttk.Frame:
    """Başlıklı beyaz bir kart oluşturur (yerleştirmez); içeriği çağıran ekler."""
    card = ttk.Frame(parent, style="Card.TFrame", padding=16)
    ttk.Label(card, text=title, style="SectionTitle.TLabel").pack(anchor="w", pady=(0, 8))
    return card


def create_field(parent, label: str, widget_class=ttk.Entry, calendar: bool = False, style: str = ""):
    """Etiketi üstte, kutusu altta bir form alanı oluşturur (yerleştirmez); (çerçeve, giriş kutusu) döner."""
    field = ttk.Frame(parent)
    field.columnconfigure(0, weight=1)  # Kutu, alanın genişliğine yayılır.
    ttk.Label(field, text=label, style="FieldLabel.TLabel").grid(row=0, column=0, columnspan=2, sticky="w")
    widget = widget_class(field, style=style, width=12)
    widget.grid(row=1, column=0, sticky="ew", pady=(2, 0))
    if calendar:
        add_calendar_button(field, widget, compact=True).grid(row=1, column=1, padx=(4, 0), pady=(2, 0))
    return field, widget


def set_entry(entry, value) -> None:
    """Giriş kutusunun içeriğini değiştirir; kutu salt okunur/devre dışı olsa da çalışır."""
    old_state = str(entry.cget("state"))
    entry.configure(state="normal")
    entry.delete(0, "end")
    entry.insert(0, str(value))
    entry.configure(state=old_state)


def create_table(parent, columns, height: int = 10) -> ttk.Treeview:
    """Verilen (anahtar, başlık, genişlik) sütunlarıyla tablo ve dikey kaydırma çubuğu oluşturup tabloyu döner.

    Sayısal sütunlar sağa hizalanır; tablo boşken ortada "Kayıt bulunamadı" gösterilir (table.empty_label).
    """
    container = ttk.Frame(parent)
    container.pack(fill="both", expand=True, pady=(10, 0))
    keys = [key for key, _, _ in columns]
    table = ttk.Treeview(container, columns=keys, show="headings", height=height,
                         selectmode="browse")
    for key, title, width in columns:
        anchor = "e" if key in RIGHT_ALIGNED_COLUMNS else "center"
        table.heading(key, text=title, anchor=anchor)
        table.column(key, width=width, anchor=anchor)
    # Zebra görünüm: fill_table satırlara sırayla "even"/"odd" etiketi verir, renkleri burada atanır.
    table.tag_configure(ZEBRA_TAGS[0], background=SURFACE)
    table.tag_configure(ZEBRA_TAGS[1], background=ROW_ALT)
    # Durum etiketleri yalnızca yazı rengini değiştirir; zemin zebra renginde kalır.
    table.tag_configure(STATUS_TAGS[STATUS_COMPLETED], foreground=MUTED)
    table.tag_configure(STATUS_TAGS[STATUS_CANCELLED], foreground=CANCELLED_FG)
    # Boş tablo mesajı tablonun üstünde durur (alt yarıya yakın: başlık satırını kapatmaz).
    table.empty_label = ttk.Label(table, text="Kayıt bulunamadı", style="Muted.TLabel")
    table.empty_label.place(relx=0.5, rely=0.5, anchor="center")
    scrollbar = ttk.Scrollbar(container, orient="vertical", command=table.yview)
    table.configure(yscrollcommand=scrollbar.set)
    table.pack(side="left", fill="both", expand=True)
    scrollbar.pack(side="right", fill="y")
    return table


def fill_table(table: ttk.Treeview, rows) -> None:
    """Tabloyu temizler; (iid, değerler) veya (iid, değerler, ek_etiket) satırlarını ekler.

    Satırlar sırayla zebra renklenir; satır yoksa "boş tablo" mesajı gösterilir.
    """
    table.delete(*table.get_children())
    for index, (iid, values, *extra_tag) in enumerate(rows):
        table.insert("", "end", iid=iid, values=values,
                     tags=(ZEBRA_TAGS[index % 2], *extra_tag))
    if table.get_children():
        table.empty_label.place_forget()
    else:
        table.empty_label.place(relx=0.5, rely=0.5, anchor="center")


def room_values(room) -> tuple:
    """Odanın tablo değerlerini döner: no, tip (büyük harfli), kapasite, gecelik fiyat."""
    return room.no, room_type_text(room.tip), room.kapasite, format_price(room.gecelik_fiyat)


def fill_room_table(table: ttk.Treeview, rooms) -> None:
    """Tabloyu temizler ve verilen odaları ekler (satır kimliği oda numarasıdır)."""
    fill_table(table, [(str(room.no), room_values(room)) for room in rooms])


def selected_row_id(table: ttk.Treeview, parent, message: str) -> str | None:
    """Tabloda seçili satırın kimliğini döner; seçim yoksa uyarı gösterip None döner."""
    selection = table.selection()
    if not selection:
        messagebox.showwarning("Uyarı", message, parent=parent)
        return None
    return selection[0]


def create_details_frame(parent, text: str = "Rezervasyon Bilgileri"):
    """Rezervasyon bilgi kutusunu oluşturur (yerleştirmez); (çerçeve, {anahtar: StringVar}) döner."""
    frame = ttk.LabelFrame(parent, text=text, padding=10)
    detail_vars = {}
    for row, (key, title) in enumerate(DETAIL_FIELDS):
        ttk.Label(frame, text=f"{title}:", style="Muted.TLabel").grid(
            row=row, column=0, sticky="w", padx=5, pady=1)
        detail_vars[key] = tk.StringVar()
        value_label = ttk.Label(frame, textvariable=detail_vars[key], style="Value.TLabel")
        value_label.grid(row=row, column=1, sticky="w", padx=5)
        if key == "durum":
            _color_status_on_change(detail_vars[key], value_label)
    return frame, detail_vars


def create_details_grid(parent):
    """Rezervasyon bilgilerini etiketi üstte, değeri altta bir ızgara olarak kurar (yerleştirmez).

    create_details_frame'in yatay karşılığıdır; aynı şekilde (çerçeve, {anahtar: StringVar}) döner.
    """
    grid = ttk.Frame(parent)
    detail_vars = {}
    for index, (key, title) in enumerate(DETAIL_FIELDS):
        row, column = divmod(index, DETAIL_GRID_COLUMNS)
        grid.columnconfigure(column, weight=1, uniform="detail")
        cell = ttk.Frame(grid)
        cell.grid(row=row, column=column, sticky="w", pady=7)
        ttk.Label(cell, text=title, style="Muted.TLabel").pack(anchor="w")
        detail_vars[key] = tk.StringVar()
        value_label = ttk.Label(cell, textvariable=detail_vars[key], style="Value.TLabel")
        value_label.pack(anchor="w")
        if key == "durum":
            _color_status_on_change(detail_vars[key], value_label)
    return grid, detail_vars


def _color_status_on_change(var: tk.StringVar, label) -> None:
    """Durum metni değiştikçe etiketin rengini günceller (Aktif yeşil, İptal kırmızı, Tamamlandı gri)."""
    colors_by_text = {STATUS_TEXTS[durum]: color for durum, color in STATUS_COLORS.items()}
    var.trace_add("write", lambda *_: label.configure(
        foreground=colors_by_text.get(var.get(), TEXT)))


def format_details(details: dict) -> dict:
    """Rezervasyon bilgilerini ekranda gösterilecek metinlere çevirir (ad soyad, fiyat, durum)."""
    total = format_price(details["toplam_ucret"])
    if details.get("indirim", 0) > 0:
        total += f" ({format_price(details['indirim'])} indirim)"
    return {
        **details,
        "ad_soyad": f"{details['ad']} {details['soyad']}",
        "gecelik_fiyat": format_price(details["gecelik_fiyat"]),
        "toplam_ucret": total,
        "oda_tipi": room_type_text(details["oda_tipi"]),
        "durum": status_text(details["durum"]),
    }


def show_details(detail_vars: dict, details: dict | None) -> None:
    """Bilgi kutusunu doldurur; details None ise tüm alanları boşaltır."""
    shown = format_details(details) if details is not None else {}
    for key, var in detail_vars.items():
        var.set(shown.get(key, ""))
