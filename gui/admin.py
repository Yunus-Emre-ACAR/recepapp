"""Yönetici giriş ekranı ve yönetici paneli (dashboard, oda/rezervasyon yönetimi, müşteriler, doluluk, gelir).

Bu dosyada hiçbir hesaplama, sayma veya filtreleme yapılmaz; istatistikler, doğrulama,
uygunluk ve şifre kontrolü Hotel sınıfındadır. Burada yalnızca Hotel metotları çağrılır
ve sonuçları gösterilir.
"""

import tkinter as tk
from datetime import date
from tkinter import messagebox, ttk

from gui.charts import show_revenue_chart
from gui.theme import (
    ACCENT,
    BOLD_FONT,
    BORDER,
    CARD_VALUE_FONT,
    HEADER_FONT,
    HEADING_BG,
    LIGHT_FG,
    MENU_FONT,
    MUTED,
    SIDEBAR_BG,
    SIDEBAR_HOVER,
    SMALL_FONT,
    SURFACE,
    TEXT,
    YELLOW,
)
from gui.widgets import (
    ROOM_COLUMNS,
    add_form_row,
    create_details_frame,
    create_top_bar,
    create_table,
    fill_room_table,
    fill_table,
    format_percent,
    format_price,
    set_entry,
    room_type_text,
    selected_row_id,
    set_enabled,
    show_details,
    status_tag,
    status_text,
)
from models import ROOM_TYPES, STATUS_ACTIVE, STATUS_CANCELLED, date_to_str

# Renkler ve yazı tipleri gui/theme.py'den gelir (tek kaynak). Yönetici paneli Booking.com yönetim paneli
# gibidir: lacivert üst şerit, koyu lacivert yan menü, açık gri zemin ve beyaz kartlar. Butonlar, tablolar
# ve giriş kutuları müşteri paneliyle ortaktır.
SIDEBAR_WIDTH = 200
PAGE_PAD = 24  # Sayfa başlığı ve kartların kenar boşluğu
CARD_GAP = 6  # Özet kartları arasındaki yarım boşluk


def configure_admin_styles() -> None:
    """Yönetici ekranlarına özel ttk stillerini tanımlar; yalnızca 'Admin.' önekli stiller değişir, müşteri paneli etkilenmez."""
    # Doluluk çubuğu: ince, mavi dolgulu, açık gri oluklu.
    ttk.Style().configure("Admin.Horizontal.TProgressbar", background=ACCENT, troughcolor=HEADING_BG,
                          bordercolor=BORDER, lightcolor=ACCENT, darkcolor=ACCENT, thickness=14)


def create_menu_item(parent, text: str, command) -> tuple:
    """Yan menü satırı oluşturur: solda seçimi gösteren ince şerit ve düz bir buton. (satır, şerit, buton) döner."""
    row = tk.Frame(parent, bg=SIDEBAR_BG)
    strip = tk.Frame(row, width=4, bg=SIDEBAR_BG)
    strip.pack(side="left", fill="y")
    button = tk.Button(
        row, text=text, command=command, anchor="w", font=MENU_FONT, fg=LIGHT_FG,
        activeforeground="white", relief="flat", bd=0, padx=16, pady=10, cursor="hand2",
        highlightthickness=2, highlightcolor=YELLOW,  # Klavyeyle odaklanınca sarı çerçeve
    )
    button.pack(side="left", fill="x", expand=True)
    button.bind("<Return>", lambda event: command())  # Enter tuşu da menüyü açsın
    set_menu_item_selected(strip, button, False)
    return row, strip, button


def set_menu_item_selected(strip, button, selected: bool) -> None:
    """Seçili menü satırını mavi zemin ve sarı şeritle, diğerlerini koyu zeminle gösterir."""
    color = ACCENT if selected else SIDEBAR_BG
    strip.configure(bg=YELLOW if selected else SIDEBAR_BG)
    button.configure(bg=color, highlightbackground=color,
                     activebackground=ACCENT if selected else SIDEBAR_HOVER)


def add_button_row(parent, buttons) -> tuple:
    """(metin, komut, stil) demetlerinden yan yana butonlar içeren çerçeve oluşturur.

    (çerçeve, {metin: buton}) döner; yerleşimi çağıran yapar, sözlük buton durumlarını değiştirmek içindir.
    """
    row = ttk.Frame(parent)
    created = {}
    for text, command, style in buttons:
        created[text] = ttk.Button(row, text=text, command=command, style=style)
        created[text].pack(side="left", padx=(0, 8))
    return row, created


def add_form_columns(parent, count: int) -> list:
    """Formu yan yana 'count' sütuna böler (dikey yer kazanmak için); her sütun ayrı bir çerçevedir."""
    fields = ttk.Frame(parent)
    fields.pack(fill="x")
    columns = [ttk.Frame(fields) for _ in range(count)]
    for column in columns:
        column.pack(side="left", anchor="n", padx=(0, 16))
    return columns


# ----------------------------------------------------------------------
# Yönetici giriş ekranı
# ----------------------------------------------------------------------
class AdminLoginPage(ttk.Frame):
    """Yönetici giriş ekranı: kullanıcı adı ve şifre ister; kontrolü App/Hotel yapar."""

    def __init__(self, parent, app) -> None:
        """Lacivert üst şeridi ve açık gri zeminde ortalanmış beyaz giriş kartını oluşturur."""
        configure_admin_styles()
        super().__init__(parent, style="Page.TFrame")
        self.app = app
        self.columnconfigure(0, weight=1)
        self.rowconfigure(1, weight=1)

        create_top_bar(self, "Yönetici Girişi", [("Ana Sayfaya Dön", "NavyOutline.TButton", self._back_home)]).grid(
            row=0, column=0, sticky="ew")

        card = ttk.Frame(self, style="Card.TFrame", padding=(36, 28))
        card.grid(row=1, column=0)  # Sticky yok: kart içeriği kadar olur ve alanın ortasında durur
        card.columnconfigure(0, weight=1)
        ttk.Label(card, text="Yönetici Girişi", style="Title.TLabel").grid(row=0, column=0, sticky="w")
        ttk.Label(card, text="Yönetim paneline erişmek için giriş yapın.", style="Muted.TLabel").grid(
            row=1, column=0, sticky="w", pady=(2, 18))
        self.username_entry = self._add_field(card, 2, "Kullanıcı Adı")
        self.password_entry = self._add_field(card, 4, "Şifre", show="*")
        ttk.Button(card, text="Giriş Yap", command=self.login, style="Accent.TButton").grid(
            row=6, column=0, sticky="ew", ipady=4, pady=(22, 0))

    def _add_field(self, card, row: int, label: str, show: str = "") -> ttk.Entry:
        """Karta üstte etiketi, altında tam genişlikte giriş kutusu olan bir alan ekler; kutuda Enter girişi başlatır."""
        ttk.Label(card, text=label, style="Value.TLabel").grid(row=row, column=0, sticky="w", pady=(0, 4))
        entry = ttk.Entry(card, width=36, show=show)
        entry.grid(row=row + 1, column=0, sticky="ew", pady=(0, 12))
        entry.bind("<Return>", self.login)
        return entry

    def on_show(self) -> None:
        """Ekran her açıldığında imleci kullanıcı adı kutusuna koyar."""
        self.username_entry.focus_set()

    def login(self, event=None) -> None:
        """Bilgileri App.login_admin'e gönderir; başarısızsa şifreyi temizler (hata mesajını run_safely gösterir)."""
        if not self.app.login_admin(self.username_entry.get(), self.password_entry.get()):
            self.password_entry.delete(0, "end")
            self.password_entry.focus_set()

    def clear(self) -> None:
        """Kullanıcı adı ve şifre kutularını boşaltır (oturum kapatılınca ve ana sayfaya dönülünce çağrılır)."""
        self.username_entry.delete(0, "end")
        self.password_entry.delete(0, "end")

    def _back_home(self) -> None:
        """Yazılmış kullanıcı adı/şifreyi temizleyip ana sayfaya döner (bilgiler ekranda kalmasın)."""
        self.clear()
        self.app.show_frame("home")


# ----------------------------------------------------------------------
# Panel bölümleri
# ----------------------------------------------------------------------
class AdminSection(ttk.Frame):
    """Tüm panel bölümlerinin ortak tabanı: açık zeminde büyük sayfa başlığı ve altında içerik alanı (self.body)."""

    def __init__(self, parent, app, title: str, card: bool = True) -> None:
        """Başlığı ve içerik alanını oluşturur; card=True ise alan beyaz karttır, değilse (kendi kartları olan bölümler) gri zemindir."""
        super().__init__(parent, style="Page.TFrame")
        self.app = app
        self.title = title
        self.header = ttk.Label(self, text=title, style="PageTitle.TLabel")
        self.header.pack(anchor="w", padx=PAGE_PAD, pady=(18, 12))
        self.body = ttk.Frame(self, style="Card.TFrame" if card else "Page.TFrame",
                              padding=16 if card else 0)
        inset = PAGE_PAD if card else PAGE_PAD - CARD_GAP  # Kartların kendi dış boşluğu kadar içeri
        self.body.pack(fill="both", expand=True, padx=inset, pady=(0, PAGE_PAD))

    def on_show(self) -> None:
        """Bölüm her açıldığında çağrılır; verisi olan bölümler bunu ezip tazeler."""
        pass

    def reset(self) -> None:
        """Oturum kapatılınca çağrılır; girilmiş arama/form/tarih bilgisi olan bölümler bunu ezip temizler."""
        pass


# Özet kartları: (get_summary anahtarı, başlık, biçimlendirme fonksiyonu, alt not).
SUMMARY_CARDS = (
    ("toplam_oda", "Toplam Oda", str, ""),
    ("dolu_oda", "Bugün Dolu Oda", str, ""),
    ("bos_oda", "Bugün Boş Oda", str, ""),
    ("aktif_rezervasyon", "Aktif Rezervasyon", str, "Devam eden ve gelecekteki"),
    ("musteri_sayisi", "Otelde Konaklayan (Bugün)", str, "Bugün otelde kalan farklı müşteri"),
    ("toplam_musteri", "Toplam Müşteri", str, "Tüm zamanlar, farklı telefon (iptaller dahil)"),
    ("toplam_gelir", "Toplam Gelir", format_price, "İptaller hariç"),
)
CARD_COLUMNS = 3  # En küçük pencerede (960x640) de değerler kesilmesin diye en çok üç sütun


def create_stat_card(parent, row: int, column: int, label: str, note: str = "", columnspan: int = 1) -> tk.StringVar:
    """Başlık, büyük değer ve küçük nottan oluşan bir kart ekler; değerin StringVar'ını döner."""
    card = tk.Frame(parent, bg=SURFACE, highlightbackground=BORDER, highlightthickness=1,
                    padx=16, pady=14)
    card.grid(row=row, column=column, columnspan=columnspan, sticky="nsew", padx=CARD_GAP, pady=CARD_GAP)
    value = tk.StringVar()
    title = tk.Label(card, text=label, bg=SURFACE, fg=MUTED, font=BOLD_FONT, justify="left")
    title.pack(anchor="w")
    tk.Label(card, textvariable=value, bg=SURFACE, fg=TEXT, font=CARD_VALUE_FONT).pack(anchor="w", pady=(4, 2))
    note_label = tk.Label(card, text=note, bg=SURFACE, fg=MUTED, font=SMALL_FONT, justify="left")
    note_label.pack(anchor="w")
    # Uzun başlık ve not kart genişliğine göre alt satıra kayar; böylece dar pencerede kesilmez.
    card.bind("<Configure>", lambda event: [
        widget.configure(wraplength=event.width - 40) for widget in (title, note_label)])
    return value


def create_search_bar(parent, on_search, on_show_all, hint: str) -> ttk.Entry:
    """Arama kutusu, 'Ara' ve 'Tümünü Göster' butonlarından oluşan satırı ekler; Enter da arar. Kutuyu döner."""
    bar = ttk.Frame(parent)
    bar.pack(fill="x")
    ttk.Label(bar, text="Ara:", style="Value.TLabel").pack(side="left")
    entry = ttk.Entry(bar, width=22)
    entry.pack(side="left", padx=8)
    entry.bind("<Return>", on_search)
    ttk.Button(bar, text="Ara", command=on_search, style="Accent.TButton").pack(side="left")
    ttk.Button(bar, text="Tümünü Göster", command=on_show_all).pack(side="left", padx=8)
    ttk.Label(bar, text=hint, style="Muted.TLabel").pack(side="left")
    return entry


class SummarySection(AdminSection):
    """Özet (dashboard): otelin bugünkü durumunu kartlarla gösterir; değerler Hotel.get_summary'den gelir."""

    def __init__(self, parent, app, title: str) -> None:
        """Özet kartlarını oluşturur."""
        super().__init__(parent, app, title, card=False)
        cards = ttk.Frame(self.body, style="Page.TFrame")
        cards.pack(fill="x")
        self.card_vars = {}
        for index, (key, label, _, note) in enumerate(SUMMARY_CARDS):
            row, column = divmod(index, CARD_COLUMNS)
            # Kart sayısı tekse son kart (Toplam Gelir) satırda yalnız kalır; boşluk olmasın diye tüm satırı kaplar.
            is_last = index == len(SUMMARY_CARDS) - 1
            span = CARD_COLUMNS - column if is_last else 1
            self.card_vars[key] = create_stat_card(cards, row, column, label, note, columnspan=span)
        for column in range(CARD_COLUMNS):
            cards.columnconfigure(column, weight=1, uniform="card")

    def on_show(self) -> None:
        """Bugünün tarihini başlıkta gösterir ve kartları Hotel'den alınan güncel değerlerle doldurur."""
        today = date.today()
        self.header.configure(text=f"{self.title}  |  Bugün: {date_to_str(today)}")
        summary = self.app.run_safely(self.app.hotel.get_summary, today)
        if summary is None:
            return
        for key, _, formatter, _ in SUMMARY_CARDS:
            self.card_vars[key].set(formatter(summary[key]))


class RoomSection(AdminSection):
    """Oda Yönetimi: odaları listeler; oda ekleme, güncelleme ve silme işlemlerini Hotel'e yaptırır."""

    def __init__(self, parent, app, title: str) -> None:
        """Oda formunu (alta) ve oda tablosunu (kalan alana) yerleştirir."""
        super().__init__(parent, app, title)
        # Form önce alta yerleştirilir ki pencere küçülünce tablo küçülsün, butonlar görünür kalsın.
        self._build_form()
        self.table = create_table(self.body, ROOM_COLUMNS, height=8)
        self.table.bind("<<TreeviewSelect>>", self._on_select)

    def _build_form(self) -> None:
        """Oda No, Tip, Kapasite ve Gecelik Fiyat alanlarını ve işlem butonlarını kurar."""
        form = ttk.LabelFrame(self.body, text="Oda Bilgileri", padding=(12, 6))
        form.pack(side="bottom", fill="x", pady=(10, 0))
        # Dikey yer kazanmak için form iki sütundadır (solda Oda No ve Tip, sağda Kapasite ve Fiyat).
        left, right = add_form_columns(form, 2)
        # Sözlüğün sırası Hotel.add_room ve update_room parametre sırasıyla aynıdır.
        self.form = {
            "no": add_form_row(left, 0, "Oda No:"),
            "tip": add_form_row(left, 1, "Tip:", widget_class=ttk.Combobox),
            "kapasite": add_form_row(right, 0, "Kapasite:", "kişi"),
            "fiyat": add_form_row(right, 1, "Gecelik Fiyat:", "TL"),
        }
        self.form["tip"].configure(values=[room_type_text(tip) for tip in ROOM_TYPES], state="readonly")
        row, self.buttons = add_button_row(form, (
            ("Ekle", self._add_room, "Accent.TButton"),
            ("Güncelle", self._update_room, "TButton"),
            ("Sil", self._delete_room, "Danger.TButton"),
            ("Temizle", self._clear_form, "TButton"),
        ))
        row.pack(anchor="w", padx=5, pady=(8, 2))

    def on_show(self) -> None:
        """Oda tablosunu Hotel'den tazeler ve formu boşaltır."""
        rooms = self.app.run_safely(self.app.hotel.get_rooms)
        if rooms is not None:
            fill_room_table(self.table, rooms)
        self._clear_form()

    def _form_values(self) -> list:
        """Formdaki değerleri Hotel metotlarının parametre sırasıyla döner."""
        return [widget.get() for widget in self.form.values()]

    def _clear_form(self) -> None:
        """Formu boşaltır, Oda No'yu yeniden yazılabilir yapar, seçimi kaldırır; Güncelle ve Sil kapanır."""
        for widget in self.form.values():
            set_entry(widget, "")
        self.form["no"].configure(state="normal")
        self.table.selection_remove(*self.table.selection())
        self._set_selection_buttons(False)

    def _set_selection_buttons(self, enabled: bool) -> None:
        """Yalnızca seçili oda üzerinde çalışan Güncelle ve Sil butonlarını açar ya da kapatır."""
        set_enabled(self.buttons["Güncelle"], enabled)
        set_enabled(self.buttons["Sil"], enabled)

    def _selected_room_no(self):
        """Tabloda seçili odanın numarasını döner; seçim yoksa uyarı gösterip None döner."""
        return selected_row_id(self.table, self, "Lütfen tablodan bir oda seçin.")

    def _on_select(self, event=None) -> None:
        """Seçilen odanın bilgilerini Hotel'den alıp forma yazar; Oda No değiştirilemez olur."""
        selection = self.table.selection()
        if not selection:
            return
        room = self.app.run_safely(self.app.hotel.get_room, selection[0])
        if room is None:
            return
        set_entry(self.form["no"], room.no)
        set_entry(self.form["tip"], room_type_text(room.tip))
        set_entry(self.form["kapasite"], room.kapasite)
        set_entry(self.form["fiyat"], room.gecelik_fiyat)
        # Güncellemede oda numarası değişmez.
        self.form["no"].configure(state="readonly")
        self._set_selection_buttons(True)

    def reset(self) -> None:
        """Oturum kapatılınca oda formunu ve tablo seçimini temizler."""
        self._clear_form()

    def _add_room(self) -> None:
        """Formdaki bilgilerle yeni oda ekler (aynı numara varsa Hotel reddeder)."""
        room = self.app.run_safely(self.app.hotel.add_room, *self._form_values())
        if room is None:
            return
        messagebox.showinfo("Oda Eklendi", f"{room.no} numaralı oda eklendi.", parent=self)
        self.on_show()

    def _update_room(self) -> None:
        """Seçili odanın tipini, kapasitesini ve fiyatını günceller."""
        if self._selected_room_no() is None:
            return
        room = self.app.run_safely(self.app.hotel.update_room, *self._form_values())
        if room is None:
            return
        messagebox.showinfo("Oda Güncellendi", f"{room.no} numaralı oda güncellendi.", parent=self)
        self.on_show()

    def _delete_room(self) -> None:
        """Seçili odayı siler: önce Hotel silinebilir mi diye bakar (değilse sebebi gösterilir), sonra onay alır."""
        no = self._selected_room_no()
        if no is None:
            return
        # Silinemeyecek oda için önce "silinsin mi?" sorup sonra "silinemez" dememek için kontrol önce yapılır.
        if self.app.run_safely(self.app.hotel.check_room_deletable, no) is None:
            return
        if not messagebox.askyesno("Silme Onayı", f"{no} numaralı oda silinsin mi?", parent=self):
            return
        if self.app.run_safely(self.app.hotel.delete_room, no) is None:
            return
        messagebox.showinfo("Oda Silindi", f"{no} numaralı oda silindi.", parent=self)
        self.on_show()


# Rezervasyon tablosunun sütunları: (anahtar, başlık, genişlik).
RESERVATION_COLUMNS = (
    ("id", "No", 40),
    ("musteri", "Müşteri", 110),
    ("oda", "Oda", 45),
    ("giris", "Giriş", 80),
    ("cikis", "Çıkış", 80),
    ("kisi", "Kişi", 40),
    ("ucret", "Ücret", 100),
    ("durum", "Durum", 85),
)
# Dar pencerede (800 px) form ile bilgi kutusu yan yana sığsın diye form kutuları biraz daraltılır.
EDIT_ENTRY_WIDTH = 14


class SearchableSection(AdminSection):
    """Arama satırı olan ve rezervasyon tablosu gösteren bölümlerin ortak tabanı (arama Hotel'de yapılır)."""

    SEARCH_HINT = ""  # Arama kutusunun yanındaki gri ipucu

    def __init__(self, parent, app, title: str) -> None:
        """Arama satırını kurar; tabloyu alt sınıf oluşturur (self.table)."""
        super().__init__(parent, app, title)
        self.query = ""  # Tablo yenilenirken kullanılan son arama metni
        self.search_entry = create_search_bar(self.body, self._search, self._show_all, self.SEARCH_HINT)

    def _refresh_table(self):
        """Son arama metniyle Hotel'den rezervasyonları alıp tabloya yazar; listeyi döner (hatada None)."""
        reservations = self.app.run_safely(self.app.hotel.search_reservations, self.query)
        if reservations is None:
            return None
        fill_table(self.table, [self._table_row(rez) for rez in reservations])
        return reservations

    def _status_and_tag(self, rez) -> tuple:
        """Hotel'den türetilmiş durumu bir kez alıp (ekran metni, tablo etiketi) döner."""
        status = self.app.hotel.reservation_status(rez)
        return status_text(status), status_tag(status)

    def _table_row(self, rez):
        """Rezervasyonu tablo satırına (satır kimliği, değerler, durum etiketi) çevirir; alt sınıf yazar."""
        raise NotImplementedError

    def _clear_form(self) -> None:
        """Arama sonrası temizlenecek seçim/form varsa alt sınıf ezer."""
        pass

    def _search(self, event=None) -> None:
        """Arama kutusundaki metinle tabloyu süzdürür; sonuç boşsa bilgi verir."""
        self.query = self.search_entry.get()
        reservations = self._refresh_table()
        self._clear_form()
        if reservations is not None and not reservations:  # Arama başarılı ama sonuç boş
            messagebox.showinfo("Sonuç", "Aramaya uygun rezervasyon bulunamadı.", parent=self)

    def reset(self) -> None:
        """Arama kutusunu, son arama metnini ve seçimi/formu temizler (tablo bir sonraki açılışta tazelenir)."""
        set_entry(self.search_entry, "")
        self.query = ""
        self._clear_form()

    def _show_all(self) -> None:
        """Aramayı temizleyip tüm rezervasyonları gösterir."""
        self.reset()
        self._refresh_table()


class ReservationSection(SearchableSection):
    """Rezervasyon Yönetimi: arama, listeleme, detay, güncelleme ve iptal (kurallar Hotel'de)."""

    SEARCH_HINT = "No, ad, telefon, oda"

    def __init__(self, parent, app, title: str) -> None:
        """Arama satırı tabanda kurulur; burada düzenleme/detay alanı (alta) ve rezervasyon tablosu eklenir."""
        super().__init__(parent, app, title)
        # Düzenleme alanı tablodan önce alta yerleştirilir; tablo kalan alanı doldurur.
        self._build_edit_area()
        self.table = create_table(self.body, RESERVATION_COLUMNS, height=6)
        self.table.bind("<<TreeviewSelect>>", self._on_select)

    def _build_edit_area(self) -> None:
        """Solda düzenleme formunu, sağda rezervasyon bilgi kutusunu kurar."""
        area = ttk.Frame(self.body)
        area.pack(side="bottom", fill="x", pady=(10, 0))
        form = ttk.LabelFrame(area, text="Rezervasyonu Düzenle", padding=(8, 2))
        form.pack(side="left", fill="y")
        # Sözlüğün sırası Hotel.update_reservation parametre sırasıyla ve
        # reservation_details sözlüğünün anahtarlarıyla aynıdır.
        self.form = {
            "ad": add_form_row(form, 0, "Ad:"),
            "soyad": add_form_row(form, 1, "Soyad:"),
            "telefon": add_form_row(form, 2, "Telefon:"),
            "oda_no": add_form_row(form, 3, "Oda No:", widget_class=ttk.Combobox),
            "giris": add_form_row(form, 4, "Giriş Tarihi:", calendar=True),
            "cikis": add_form_row(form, 5, "Çıkış Tarihi:", calendar=True),
            "kisi_sayisi": add_form_row(form, 6, "Kişi Sayısı:"),
        }
        for entry in self.form.values():
            entry.configure(width=EDIT_ENTRY_WIDTH)
        row, self.buttons = add_button_row(form, (
            ("Güncelle", self._update_reservation, "Accent.TButton"),
            ("İptal Et", self._cancel_reservation, "Danger.TButton"),
        ))
        row.grid(row=7, column=0, columnspan=3, sticky="w", padx=5, pady=(6, 4))

        details, self.detail_vars = create_details_frame(area)
        details.configure(padding=(10, 2))
        details.pack(side="left", fill="both", expand=True, padx=(10, 0))

    def on_show(self) -> None:
        """Oda seçeneklerini ve tabloyu tazeler; seçimi, formu ve detayı temizler."""
        rooms = self.app.run_safely(self.app.hotel.get_rooms)
        if rooms is not None:
            self.form["oda_no"]["values"] = [str(room.no) for room in rooms]
        self._refresh_table()
        self._clear_form()

    def _table_row(self, rez):
        """Rezervasyonu tablo satırına (satır kimliği, gösterilecek değerler, durum etiketi) çevirir."""
        text, tag = self._status_and_tag(rez)
        values = (
            rez.id, f"{rez.ad} {rez.soyad}", rez.oda_no, date_to_str(rez.giris), date_to_str(rez.cikis),
            rez.kisi_sayisi, format_price(rez.toplam_ucret), text,
        )
        return str(rez.id), values, tag

    def _clear_form(self) -> None:
        """Tablo seçimini, düzenleme formunu ve bilgi kutusunu temizler; butonlar kapanır."""
        self.table.selection_remove(*self.table.selection())
        for entry in self.form.values():
            set_entry(entry, "")
        show_details(self.detail_vars, None)
        self._set_buttons(None)

    def _set_buttons(self, status) -> None:
        """Düğme durumlarını rezervasyon durumuna göre ayarlar (None: seçim yok, ikisi de kapalı).

        Güncelle iptal edilmişte, İptal Et ise yalnızca aktifte açıktır (Hotel kurallarıyla aynı).
        """
        set_enabled(self.buttons["Güncelle"], status is not None and status != STATUS_CANCELLED)
        set_enabled(self.buttons["İptal Et"], status == STATUS_ACTIVE)

    def _selected_id(self):
        """Tabloda seçili rezervasyonun numarasını döner; seçim yoksa uyarı gösterip None döner."""
        return selected_row_id(self.table, self, "Lütfen tablodan bir rezervasyon seçin.")

    def _on_select(self, event=None) -> None:
        """Seçilen rezervasyonun bilgilerini Hotel'den alıp bilgi kutusunda ve düzenleme formunda gösterir."""
        selection = self.table.selection()
        if not selection:
            return
        details = self.app.run_safely(self.app.hotel.reservation_details, selection[0])
        show_details(self.detail_vars, details)
        if details is None:
            return
        for key, entry in self.form.items():
            set_entry(entry, details[key])
        self._set_buttons(details["durum"])

    def _reload_and_select(self, rez_id: int) -> None:
        """Tabloyu son aramayla tazeler; rezervasyon listede hâlâ varsa yeniden seçer (seçim formu ve detayı tazeler)."""
        self._refresh_table()
        self._clear_form()
        if self.table.exists(str(rez_id)):
            self.table.selection_set(str(rez_id))
            self.table.see(str(rez_id))

    def _update_reservation(self) -> None:
        """Seçili rezervasyonu formdaki bilgilerle günceller; uygunluk ve çakışmayı Hotel yeniden kontrol eder."""
        rez_id = self._selected_id()
        if rez_id is None:
            return
        values = [entry.get() for entry in self.form.values()]
        rez = self.app.run_safely(self.app.hotel.update_reservation, rez_id, *values)
        if rez is None:
            return
        messagebox.showinfo(
            "Rezervasyon Güncellendi",
            f"{rez.id} numaralı rezervasyon güncellendi.\nYeni toplam ücret: {format_price(rez.toplam_ucret)}",
            parent=self,
        )
        self._reload_and_select(rez.id)

    def _cancel_reservation(self) -> None:
        """Onay alarak seçili rezervasyonu iptal eder (zaten iptal edilmişse Hotel uyarır)."""
        rez_id = self._selected_id()
        if rez_id is None:
            return
        question = f"{rez_id} numaralı rezervasyonu iptal etmek istediğinize emin misiniz?"
        if not messagebox.askyesno("İptal Onayı", question, parent=self):
            return
        rez = self.app.run_safely(self.app.hotel.cancel_reservation, rez_id)
        if rez is None:
            return
        messagebox.showinfo("İptal Edildi", f"{rez.id} numaralı rezervasyon iptal edildi.", parent=self)
        self._reload_and_select(rez.id)


# Müşteri tablosunun sütunları: (anahtar, başlık, genişlik). Her satır bir rezervasyondur.
CUSTOMER_COLUMNS = (
    ("ad", "Ad", 80),
    ("soyad", "Soyad", 80),
    ("telefon", "Telefon", 95),
    ("id", "Rez. No", 60),
    ("oda", "Oda", 45),
    ("giris", "Giriş", 80),
    ("cikis", "Çıkış", 80),
    ("durum", "Durum", 85),
)


class CustomerSection(SearchableSection):
    """Müşteriler: rezervasyon yapmış müşterileri (iptaller dahil) listeler; yalnızca görüntüleme."""

    SEARCH_HINT = "Ad, telefon, rez. no, oda"

    def __init__(self, parent, app, title: str) -> None:
        """Arama satırı tabanda kurulur; burada müşteri tablosu eklenir."""
        super().__init__(parent, app, title)
        self.table = create_table(self.body, CUSTOMER_COLUMNS, height=12)

    def on_show(self) -> None:
        """Tabloyu son arama metniyle tazeler (arama korunur)."""
        self._refresh_table()

    def _table_row(self, rez):
        """Rezervasyonu müşteri tablosu satırına çevirir."""
        text, tag = self._status_and_tag(rez)
        values = (
            rez.ad, rez.soyad, rez.telefon, rez.id, rez.oda_no,
            date_to_str(rez.giris), date_to_str(rez.cikis), text,
        )
        return str(rez.id), values, tag


# Doluluk tablolarının sütunları: (anahtar, başlık, genişlik).
OCCUPANCY_ROOM_COLUMNS = (("no", "Oda No", 70), ("tip", "Tip", 90))
GUEST_COLUMNS = (
    ("id", "Rez. No", 60),
    ("musteri", "Ad Soyad", 130),
    ("telefon", "Telefon", 95),
    ("oda", "Oda", 45),
    ("giris", "Giriş", 80),
    ("cikis", "Çıkış", 80),
)


class OccupancySection(AdminSection):
    """Doluluk: seçilen tarihteki doluluk oranını, dolu/boş odaları ve o gece kalan müşterileri gösterir."""

    def __init__(self, parent, app, title: str) -> None:
        """Tarih satırını, doluluk etiketini ve üç tabloyu kurar."""
        super().__init__(parent, app, title)
        self._build_date_bar()
        self.summary_var = tk.StringVar()
        self.table_frames = {}  # tablo -> (çerçeve, tarihsiz başlık)
        ttk.Label(self.body, textvariable=self.summary_var, font=HEADER_FONT).pack(anchor="w", pady=(8, 0))
        self.occupancy_bar = ttk.Progressbar(self.body, orient="horizontal", maximum=100,
                                             style="Admin.Horizontal.TProgressbar")
        self.occupancy_bar.pack(fill="x", pady=(4, 0))
        rooms_row = ttk.Frame(self.body)
        rooms_row.pack(fill="both", expand=True)
        self.occupied_table = self._add_table(rooms_row, "Dolu Odalar", OCCUPANCY_ROOM_COLUMNS, side="left", gap=8)
        self.empty_table = self._add_table(rooms_row, "Boş Odalar", OCCUPANCY_ROOM_COLUMNS, side="left")
        self.guest_table = self._add_table(self.body, "O Tarihte Otelde Bulunan Müşteriler", GUEST_COLUMNS)

    def _build_date_bar(self) -> None:
        """Takvim butonlu tarih kutusunu ve 'Göster' butonunu kurar; Enter da gösterir."""
        bar = ttk.Frame(self.body)
        bar.pack(fill="x")
        self.date_entry = add_form_row(bar, 0, "Tarih:", calendar=True)
        self.date_entry.bind("<Return>", self._show)
        ttk.Button(bar, text="Göster", command=self._show, style="Accent.TButton").grid(row=0, column=3, padx=5)

    def _add_table(self, parent, title: str, columns, side: str = "top", gap: int = 0) -> ttk.Treeview:
        """Başlıklı bir çerçeve içine tablo koyar; tabloyu döner (çerçeve ve başlık self.table_frames'te saklanır)."""
        frame = ttk.LabelFrame(parent, text=title, padding=(5, 0, 5, 5))
        frame.pack(side=side, fill="both", expand=True, padx=(0, gap), pady=(8, 0))
        table = create_table(frame, columns, height=4)
        self.table_frames[table] = (frame, title)
        return table

    def on_show(self) -> None:
        """İlk açılışta tarihi bugüne ayarlar; sonraki açılışlarda girilen tarihi koruyup yeniden hesaplar."""
        if not self.date_entry.get().strip():
            set_entry(self.date_entry, date_to_str(date.today()))
        self._show()

    def reset(self) -> None:
        """Tarih kutusunu boşaltır; bir sonraki açılışta on_show tarihi yeniden bugüne ayarlar."""
        set_entry(self.date_entry, "")

    def _show(self, event=None) -> None:
        """Tarihi Hotel'e doğrulatır (hatalıysa tek mesaj), sonra etiketi ve tabloları doldurur."""
        day = self.date_entry.get()
        summary = self.app.run_safely(self.app.hotel.get_summary, day)
        if summary is None:
            return
        self.summary_var.set(
            f"Doluluk Oranı: {format_percent(summary['doluluk_orani'])}  "
            f"({summary['dolu_oda']} / {summary['toplam_oda']} oda dolu)"
        )
        self.occupancy_bar.configure(value=summary["doluluk_orani"])
        self._fill_room_table(self.occupied_table, self.app.hotel.occupied_rooms_on, day)
        self._fill_room_table(self.empty_table, self.app.hotel.empty_rooms_on, day)
        guests = self.app.run_safely(self.app.hotel.guests_on, day)
        if guests is not None:
            self._set_title(self.guest_table, day)
            fill_table(self.guest_table, [self._guest_row(rez) for rez in guests])

    def _fill_room_table(self, table, hotel_method, day: str) -> None:
        """Hotel'den o tarihin odalarını alıp tabloya yazar ve çerçeve başlığına tarihi ekler."""
        rooms = self.app.run_safely(hotel_method, day)
        if rooms is None:
            return
        self._set_title(table, day)
        fill_table(table, [(str(room.no), (room.no, room_type_text(room.tip))) for room in rooms])

    def _set_title(self, table, day: str) -> None:
        """Tablonun çerçeve başlığına seçilen tarihi ekler."""
        frame, title = self.table_frames[table]
        frame.configure(text=f"{title} ({day.strip()})")

    @staticmethod
    def _guest_row(rez):
        """Rezervasyonu konuk tablosu satırına çevirir."""
        values = (
            rez.id, f"{rez.ad} {rez.soyad}", rez.telefon, rez.oda_no,
            date_to_str(rez.giris), date_to_str(rez.cikis),
        )
        return str(rez.id), values


# Gelir tablosunun sütunları ve istatistik kartları.
REVENUE_COLUMNS = (("tip", "Oda Tipi", 200), ("gelir", "Gelir", 200))
DELETED_ROOM_TEXT = "Silinmiş oda"  # revenue_by_room_type'ın "-" anahtarının ekran karşılığı


def _type_label(tip: str) -> str:
    """Gelir anahtarını ekran etiketine çevirir: '-' silinmiş odadır, diğerleri baş harfi büyük yazılır."""
    return DELETED_ROOM_TEXT if tip == "-" else room_type_text(tip)


class StatsSection(AdminSection):
    """Gelir ve İstatistik: rezervasyon sayıları, gelir, en popüler oda tipi ve oda tipine göre gelir."""

    def __init__(self, parent, app, title: str) -> None:
        """Kartları ve gelir tablosunu kurar."""
        super().__init__(parent, app, title, card=False)
        self.chart_window = None  # Açık gelir grafiği penceresi (aynı anda en fazla bir tane)
        cards = ttk.Frame(self.body, style="Page.TFrame")
        cards.pack(fill="x")
        self.total_var = create_stat_card(cards, 0, 0, "Toplam Rezervasyon", "Aktif + tamamlanan + iptal")
        self.active_var = create_stat_card(cards, 0, 1, "Aktif Rezervasyon", "Devam eden ve gelecekteki")
        self.completed_var = create_stat_card(cards, 0, 2, "Tamamlanan Rezervasyon",
                                         "Çıkış tarihi geçmiş, iptal edilmemiş")
        self.cancelled_var = create_stat_card(cards, 1, 0, "İptal Edilen Rezervasyon")
        self.revenue_var = create_stat_card(cards, 1, 1, "Toplam Gelir", "İptaller hariç")
        self.popular_var = create_stat_card(cards, 1, 2, "En Çok Tercih Edilen Oda Tipi",
                                       "İptaller hariç, rezervasyon sayısına göre")
        for column in range(CARD_COLUMNS):
            cards.columnconfigure(column, weight=1, uniform="card")
        # Gri zemin üzerinde başlıklı kutu (LabelFrame) yerine kendi başlığı olan beyaz kart kullanılır.
        revenue_frame = ttk.Frame(self.body, style="Card.TFrame", padding=14)
        revenue_frame.pack(fill="both", expand=True, padx=CARD_GAP, pady=(CARD_GAP, 0))
        ttk.Label(revenue_frame, text="Oda Tipine Göre Gelir", font=HEADER_FONT).pack(anchor="w")
        # Grafik butonu tablodan önce alta yerleştirilir; tablo kalan alanı doldurur.
        ttk.Button(revenue_frame, text="Gelir Grafiğini Göster", style="Accent.TButton",
                   command=self._show_chart).pack(side="bottom", anchor="w", pady=(5, 0))
        self.revenue_table = create_table(revenue_frame, REVENUE_COLUMNS, height=4)

    def on_show(self) -> None:
        """Kartları ve gelir tablosunu Hotel'den alınan güncel değerlerle doldurur."""
        summary = self.app.run_safely(self.app.hotel.get_summary, date.today())
        if summary is not None:
            self.total_var.set(str(summary["toplam_rezervasyon"]))
            self.active_var.set(str(summary["aktif_rezervasyon"]))
            self.completed_var.set(str(summary["tamamlanan_rezervasyon"]))
            self.cancelled_var.set(str(summary["iptal_rezervasyon"]))
            self.revenue_var.set(format_price(summary["toplam_gelir"]))
        popular = self.app.run_safely(self.app.hotel.most_popular_room_type)
        self.popular_var.set(room_type_text(popular) if popular else "-")
        revenue = self.app.run_safely(self.app.hotel.revenue_by_room_type)
        if revenue is not None:
            fill_table(self.revenue_table, [
                (tip, (_type_label(tip), format_price(amount)))
                for tip, amount in revenue.items()
            ])

    def _show_chart(self) -> None:
        """Oda tipine göre geliri Hotel'den alıp grafik penceresinde gösterir; açık eski pencere önce kapatılır."""
        revenue = self.app.run_safely(self.app.hotel.revenue_by_room_type)
        if revenue is None:
            return
        # Eski pencere yeniden çizilmek yerine kapatılıp yenisi açılır: hem tek pencere kalır hem veri günceldir.
        self.close_chart()
        labels = [_type_label(tip) for tip in revenue]
        self.chart_window = self.app.run_safely(show_revenue_chart, self, labels, list(revenue.values()))

    def close_chart(self) -> None:
        """Açık gelir grafiği penceresi varsa kapatır (kullanıcı pencereyi kendisi kapatmış olabilir)."""
        if self.chart_window is not None and self.chart_window.winfo_exists():
            self.chart_window.destroy()
        self.chart_window = None

    def reset(self) -> None:
        """Oturum kapatılınca açık grafik penceresini kapatır."""
        self.close_chart()


# Panel bölümleri: (ad, menü başlığı, sınıf). Yeni bölüm eklemek için buraya bir satır yeterli.
SECTIONS = (
    ("summary", "Özet", SummarySection),
    ("rooms", "Oda Yönetimi", RoomSection),
    ("reservations", "Rezervasyon Yönetimi", ReservationSection),
    ("customers", "Müşteriler", CustomerSection),
    ("occupancy", "Doluluk", OccupancySection),
    ("stats", "Gelir ve İstatistik", StatsSection),
)


# ----------------------------------------------------------------------
# Yönetici paneli
# ----------------------------------------------------------------------
class AdminPage(ttk.Frame):
    """Yönetici paneli: üstte lacivert şerit, solda koyu yan menü, sağda seçilen bölüm (yalnızca seçili bölüm yerleşiktir)."""

    def __init__(self, parent, app) -> None:
        """Üst şeridi, yan menüyü ve tüm bölümleri oluşturur."""
        configure_admin_styles()
        super().__init__(parent)
        self.app = app
        self.columnconfigure(1, weight=1)
        self.rowconfigure(1, weight=1)
        self.menu_items = {}  # bölüm adı -> (şerit, buton)
        self.sections = {}
        self._build_top_bar()
        self._build_sidebar()
        self._build_sections()

    def _build_top_bar(self) -> None:
        """Marka, 'Yönetim Paneli' yazısı ve sağda 'Çıkış Yap' butonu olan lacivert şeridi kurar."""
        create_top_bar(self, "Yönetim Paneli", [("Çıkış Yap", "NavyOutline.TButton", self.app.logout_admin)]).grid(
            row=0, column=0, columnspan=2, sticky="ew")

    def _build_sidebar(self) -> None:
        """Bölüm butonlarından oluşan koyu yan menüyü kurar."""
        sidebar = tk.Frame(self, bg=SIDEBAR_BG, width=SIDEBAR_WIDTH)
        sidebar.grid(row=1, column=0, sticky="ns")
        sidebar.pack_propagate(False)  # Genişlik içerikten bağımsız sabit kalsın.
        for name, title, _ in SECTIONS:
            row, strip, button = create_menu_item(sidebar, title, lambda name=name: self.show_section(name))
            row.pack(fill="x", pady=(12, 0) if name == SECTIONS[0][0] else 0)
            self.menu_items[name] = (strip, button)

    def _build_sections(self) -> None:
        """SECTIONS listesindeki her bölümü oluşturur; sağdaki içerik alanının tek hücresine seçileni show_section koyar."""
        self.content = ttk.Frame(self, style="Page.TFrame")
        self.content.grid(row=1, column=1, sticky="nsew")
        self.content.rowconfigure(0, weight=1)
        self.content.columnconfigure(0, weight=1)
        for name, title, section_class in SECTIONS:
            # Bölümler burada yerleştirilmez; show_section yalnızca seçileni yerleştirir.
            self.sections[name] = section_class(self.content, self.app, title)

    def on_show(self) -> None:
        """Panel her açıldığında (girişten sonra) Özet bölümünü gösterir."""
        self.show_section("summary")

    def reset(self) -> None:
        """Oturum kapatılınca tüm bölümlerin arama/form/tarih bilgisini ve açık grafik penceresini temizler."""
        for section in self.sections.values():
            section.reset()

    def show_section(self, name: str) -> None:
        """Bölümün verisini tazeler, gösterir ve menüdeki butonunu vurgular.

        Diğer bölümler yerleşimden kaldırılır; böylece gizli bölümlerin butonlarına Tab ile ulaşılamaz.
        """
        for other in self.sections.values():
            other.grid_remove()
        section = self.sections[name]
        section.grid(row=0, column=0, sticky="nsew")
        section.on_show()
        for key, (strip, button) in self.menu_items.items():
            set_menu_item_selected(strip, button, key == name)
