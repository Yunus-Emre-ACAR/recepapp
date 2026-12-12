"""Müşteri paneli: oda görüntüleme, uygun oda arama, rezervasyon oluşturma, sorgulama ve iptal.

Bu dosyada hiçbir hesaplama yapılmaz; gece sayısı, ücret, uygunluk ve doğrulama
Hotel sınıfında yapılır. Burada yalnızca Hotel metotları çağrılır ve sonuçlar gösterilir.
"""

import tkinter as tk
from tkinter import messagebox, ttk

from gui.theme import HEADER_FONT, SUCCESS, TEXT
from gui.widgets import (
    DATE_HINT, ROOM_COLUMNS, add_form_row, create_details_frame, create_table,
    fill_room_table, fill_table, format_price, format_price_short, room_type_text,
    room_values, selected_row_id, set_empty_text, set_enabled, set_entry, show_details,
)
from hotel import DISCOUNT_MIN_NIGHTS, DISCOUNT_RATE
from models import ALL_ROOM_TYPES, ROOM_TYPES, STATUS_ACTIVE
from storage import StorageError
from validators import ValidationError

# Uygun oda tablosunda, arama yapılmadan önce ve sonuç çıkmadığında gösterilen mesajlar.
SEARCH_HINT = "Arama yapmak için tarihleri girip Ara'ya basın"
NO_RESULT_TEXT = "Kayıt bulunamadı"
# Uygun oda tablosu: oda sütunlarına ek olarak aranan tarihlerin toplam ücreti ("toplam" sağa hizalanır).
SEARCH_COLUMNS = ROOM_COLUMNS + (("toplam", "Toplam Ücret", 150),)

# Rezervasyon özeti kartının satırları: (anahtar, başlık). Toplam ayrıca, çizginin altına eklenir.
SUMMARY_FIELDS = (
    ("oda", "Oda"),
    ("tip", "Tip"),
    ("gece", "Gece Sayısı"),
    ("gecelik_fiyat", "Gecelik Fiyat"),
    ("indirim", "İndirim"),
)
NO_VALUE = "—"  # Henüz bilinmeyen (eksik/geçersiz girişe bağlı) değer
NO_DISCOUNT_TEXT = "Yok"
DISCOUNT_PERCENT = f"%{DISCOUNT_RATE * 100:.0f}"  # Yalnızca etiket metni; hesap Hotel'de yapılır.
LABEL_COLUMN_WIDTH = 90  # Form bölümlerinde etiket sütununun genişliği (piksel)
BOOKING_ENTRY_WIDTH = 20  # Rezervasyon formu kutuları (karakter); dar tutulur ki özet kartı sığsın.
ROOM_CHOICE_WIDTH = 24  # Oda No açılır listesi: "203 – Çift · 2 kişi · 1.600 TL" sığacak en az genişlik


def _room_choice_text(room) -> str:
    """Oda No listesindeki seçenek metnini üretir (ör. '203 – Çift · 2 kişi · 1.600 TL'); yalnızca gösterim."""
    return (f"{room.no} – {room_type_text(room.tip)} · {room.kapasite} kişi · "
            f"{format_price_short(room.gecelik_fiyat)}")


class CustomerPage(ttk.Frame):
    """Müşteri paneli ekranı: odalar, uygun oda arama, rezervasyon yapma ve sorgulama/iptal sekmeleri."""

    def __init__(self, parent, app) -> None:
        """Başlığı, sekmeleri ve ana sayfaya dönüş butonunu oluşturur."""
        super().__init__(parent, style="Page.TFrame")
        self.app = app
        self.last_search = None  # Son başarılı aramanın (giriş, çıkış, kişi sayısı) değerleri
        self.queried_id = None  # Son sorgulanan rezervasyonun numarası
        self.room_labels = {}  # Oda No listesindeki seçenek metni -> oda numarası

        # Üstte beyaz başlık şeridi: solda başlık, sağda ana sayfaya dönüş butonu.
        header = ttk.Frame(self, padding=(20, 10))
        header.pack(fill="x")
        # Buton başlıktan önce sağa yerleştirilir ki pencere daralsa da görünür kalsın.
        ttk.Button(header, text="Ana Sayfaya Dön", command=self.go_home).pack(side="right")
        ttk.Label(header, text="Müşteri Paneli", style="Title.TLabel").pack(side="left")
        ttk.Separator(self).pack(fill="x")
        self.notebook = ttk.Notebook(self)
        self.notebook.pack(fill="both", expand=True, padx=16, pady=(12, 16))

        self._build_rooms_tab()
        self._build_search_tab()
        self._build_booking_tab()
        self._build_query_tab()

    def on_show(self) -> None:
        """Sayfa her gösterildiğinde odaları tazeler ve eskimiş arama sonuçlarını temizler."""
        rooms = self.app.run_safely(self.app.hotel.get_rooms)
        if rooms is None:
            return
        fill_room_table(self.rooms_table, rooms)
        # Tüm odaların etiketleri tutulur: liste kişi sayısına göre daralsa da kutudaki etiket çözülebilsin.
        self.room_labels = {_room_choice_text(room): str(room.no) for room in rooms}
        self._refresh_room_choices()
        self._update_summary()  # Yönetici oda fiyatını değiştirmiş olabilir.
        self._reset_search_results()

    def go_home(self) -> None:
        """Paneli temizleyip ana sayfaya döner; sonraki müşteri öncekinin verisini görmez.

        Temizlik on_show'da değil burada yapılır: on_show rezervasyon ve iptal sonrası da
        çağrılır ve iptal sonrası 'İptal Edildi' durumunun ekranda kalması gerekir.
        """
        self._clear_booking_form()
        self.query_entry.delete(0, "end")
        self._clear_details()
        for entry in (self.search_giris, self.search_cikis, self.search_kisi, self.search_min, self.search_max):
            entry.delete(0, "end")
        self.search_tip.set(ALL_ROOM_TYPES)
        self.last_search = None
        self._reset_search_results()
        self.notebook.select(0)
        self.app.show_frame("home")

    # ------------------------------------------------------------------
    # Sekmelerin oluşturulması
    # ------------------------------------------------------------------
    def _add_tab(self, title: str) -> ttk.Frame:
        """Notebook'a yeni bir sekme ekler ve sekmenin çerçevesini döner."""
        tab = ttk.Frame(self.notebook, padding=14)
        self.notebook.add(tab, text=title)
        return tab

    def _build_rooms_tab(self) -> None:
        """Oteldeki tüm odaları gösteren 'Odalar' sekmesini kurar."""
        tab = self._add_tab("Odalar")
        self.rooms_table = create_table(tab, ROOM_COLUMNS)

    def _build_search_tab(self) -> None:
        """Tarih ve kişi sayısına göre uygun oda arama sekmesini kurar."""
        tab = self._add_tab("Uygun Oda Ara")
        form = ttk.Frame(tab)
        form.pack(anchor="w")
        self.search_giris = add_form_row(form, 0, "Giriş Tarihi:", DATE_HINT, calendar=True)
        self.search_cikis = add_form_row(form, 1, "Çıkış Tarihi:", DATE_HINT, calendar=True)
        self.search_kisi = add_form_row(form, 2, "Kişi Sayısı:")
        self.search_tip = add_form_row(form, 3, "Oda Tipi:", widget_class=ttk.Combobox)
        # Tipler büyük harfle gösterilir ("Çift"); Hotel filtreyi küçük harfe çevirerek doğrular.
        room_types = tuple(room_type_text(tip) for tip in ROOM_TYPES)
        self.search_tip.configure(values=(ALL_ROOM_TYPES,) + room_types, state="readonly")
        self.search_tip.set(ALL_ROOM_TYPES)
        self.search_min = add_form_row(form, 4, "Min. Fiyat:", "TL (opsiyonel)")
        self.search_max = add_form_row(form, 5, "Maks. Fiyat:", "TL (opsiyonel)")
        ttk.Button(form, text="Ara", style="Accent.TButton", command=self._search_rooms).grid(
            row=6, column=1, sticky="w", padx=5, pady=5)

        # Seçim butonu tablodan önce alta yerleştirilir; tablo kalan alanı doldurur.
        ttk.Button(tab, text="Bu Odayı Seç", style="Accent.TButton", command=self._select_room).pack(
            side="bottom", pady=(8, 0))
        self.result_table = create_table(tab, SEARCH_COLUMNS, empty_text=SEARCH_HINT)
        self.result_table.bind("<Double-1>", self._on_result_double_click)

    def _build_booking_tab(self) -> None:
        """Müşteri ve konaklama bilgileriyle rezervasyon yapma sekmesini kurar."""
        self.booking_tab = self._add_tab("Rezervasyon Yap")
        # Solda form, sağda canlı özet kartı; kart kalan genişliği doldurur.
        self.booking_tab.columnconfigure(1, weight=1)
        self._build_booking_form(self.booking_tab).grid(row=0, column=0, sticky="nw")
        self._build_summary_card(self.booking_tab).grid(row=0, column=1, sticky="new", padx=(12, 0))
        self._watch_booking_fields()
        self._update_summary()

    def _build_booking_form(self, parent) -> ttk.Frame:
        """Müşteri ve konaklama bölümlerinden ve altındaki butonlardan oluşan formu kurar (yerleştirmez)."""
        form = ttk.Frame(parent)
        guest = self._add_section(form, "Müşteri Bilgileri")
        stay = self._add_section(form, "Konaklama Bilgileri")
        # Sözlüğün sırası Hotel metotlarının parametre sırasıyla aynıdır.
        self.booking = {
            "ad": add_form_row(guest, 0, "Ad:"),
            "soyad": add_form_row(guest, 1, "Soyad:"),
            "telefon": add_form_row(guest, 2, "Telefon:", "05XXXXXXXXX"),
            "oda_no": add_form_row(stay, 0, "Oda No:", widget_class=ttk.Combobox),
            "giris": add_form_row(stay, 1, "Giriş Tarihi:", DATE_HINT, calendar=True),
            "cikis": add_form_row(stay, 2, "Çıkış Tarihi:", DATE_HINT, calendar=True),
            "kisi_sayisi": add_form_row(stay, 3, "Kişi Sayısı:"),
        }
        for entry in self.booking.values():
            entry.configure(width=BOOKING_ENTRY_WIDTH)
        # Oda No seçenekleri uzun olduğundan kutu, takvim butonu sütununa da yayılıp onunla hizalanır.
        self.booking["oda_no"].configure(width=ROOM_CHOICE_WIDTH)
        self.booking["oda_no"].grid_configure(columnspan=2, sticky="ew")
        buttons = ttk.Frame(form)
        buttons.pack(anchor="w", pady=(10, 0))
        ttk.Button(buttons, text="Rezervasyon Yap", style="Accent.TButton",
                   command=self._make_reservation).pack(side="left")
        ttk.Button(buttons, text="Temizle", command=self._clear_booking_form).pack(side="left", padx=(5, 0))
        return form

    @staticmethod
    def _add_section(parent, title: str) -> ttk.LabelFrame:
        """Forma başlıklı bir bölüm ekler; etiket sütunu her bölümde aynı genişlikte olur ki kutular hizalansın."""
        section = ttk.LabelFrame(parent, text=title, padding=(8, 2, 8, 6))
        section.pack(fill="x", pady=(0, 8))
        section.columnconfigure(0, minsize=LABEL_COLUMN_WIDTH)
        return section

    def _build_summary_card(self, parent) -> ttk.LabelFrame:
        """Seçilen oda ve tarihlere göre kendiliğinden güncellenen 'Rezervasyon Özeti' kartını kurar (yerleştirmez)."""
        card = ttk.LabelFrame(parent, text="Rezervasyon Özeti", padding=12)
        card.columnconfigure(1, weight=1)
        self.summary_vars = {}
        values = {key: self._add_summary_row(card, key, title) for key, title in SUMMARY_FIELDS}
        self.discount_label = values["indirim"]  # İndirim varsa yeşil gösterilir.
        ttk.Separator(card).grid(row=card.grid_size()[1], column=0, columnspan=2, sticky="ew", pady=6)
        self._add_summary_row(card, "toplam", "Toplam", font=HEADER_FONT)
        note = f"{DISCOUNT_MIN_NIGHTS} gece ve üzeri konaklamada {DISCOUNT_PERCENT} indirim uygulanır."
        ttk.Label(card, text=note, style="Muted.TLabel", wraplength=190).grid(
            row=card.grid_size()[1], column=0, columnspan=2, sticky="w", pady=(10, 0))
        return card

    def _add_summary_row(self, card, key: str, title: str, font=None) -> ttk.Label:
        """Karta gri başlık ve kalın değerden oluşan bir satır ekler; değer etiketini döner."""
        row = card.grid_size()[1]  # Kartın ilk boş satırı
        ttk.Label(card, text=f"{title}:", style="Muted.TLabel").grid(row=row, column=0, sticky="w", pady=2)
        self.summary_vars[key] = tk.StringVar(value=NO_VALUE)
        value = ttk.Label(card, textvariable=self.summary_vars[key], style="Value.TLabel")
        if font:
            value.configure(font=font)
        value.grid(row=row, column=1, sticky="e", padx=(12, 0), pady=2)
        return value

    def _watch_booking_fields(self) -> None:
        """Form kutularını StringVar'a bağlayıp her değişiklikte (yazma, listeden/takvimden seçim,
        programla doldurma, Temizle) oda listesini ve özet kartını yeniler.

        İzlemeler self.booking ve kart hazır olduktan sonra eklenir ki kurulum sırasında tetiklenip hata vermesin.
        """
        # Kişi sayısı değişince oda no listesi kişi sayısına yeten odalarla yenilenir.
        self.guest_count = tk.StringVar()
        self.booking["kisi_sayisi"].configure(textvariable=self.guest_count)
        self.guest_count.trace_add("write", lambda *_: self._refresh_room_choices())
        # Oda no veya tarihler değişince özet kartı yenilenir. Değişkenler saklanır; aksi hâlde
        # Python onları silince kutularla bağlantıları kopar.
        self.summary_inputs = {key: tk.StringVar() for key in ("oda_no", "giris", "cikis")}
        for key, var in self.summary_inputs.items():
            self.booking[key].configure(textvariable=var)
            var.trace_add("write", lambda *_: self._update_summary())

    def _build_query_tab(self) -> None:
        """Rezervasyon numarasıyla sorgulama ve iptal sekmesini kurar."""
        tab = self._add_tab("Rezervasyon Sorgula / İptal")
        form = ttk.Frame(tab)
        form.pack(anchor="w")
        self.query_entry = add_form_row(form, 0, "Rezervasyon No:")
        ttk.Button(form, text="Sorgula", style="Accent.TButton", command=self._query_reservation).grid(
            row=0, column=2, padx=5)

        details, self.detail_vars = create_details_frame(tab)
        details.pack(anchor="w", fill="x", pady=10)

        # Yalnızca aktif bir rezervasyon sorgulandığında etkinleşir (bkz. _show_details).
        self.cancel_button = ttk.Button(tab, text="Rezervasyonu İptal Et", style="Danger.TButton",
                                        command=self._cancel_reservation, state="disabled")
        self.cancel_button.pack(anchor="w")

    # ------------------------------------------------------------------
    # Uygun oda arama
    # ------------------------------------------------------------------
    def _search_rooms(self) -> None:
        """Girilen tarih ve kişi sayısına uygun odaları Hotel'den alıp tabloda gösterir."""
        values = (self.search_giris.get(), self.search_cikis.get(), self.search_kisi.get())
        filters = (self.search_tip.get(), self.search_min.get(), self.search_max.get())
        rooms = self.app.run_safely(self.app.hotel.find_available_rooms, *values, *filters)
        if rooms is None:  # Hata mesajı run_safely tarafından gösterildi.
            return
        self.last_search = values  # Oda seçilince rezervasyon formuna bu değerler aktarılır.
        set_empty_text(self.result_table, NO_RESULT_TEXT)
        giris, cikis, _ = values
        fill_table(self.result_table, [self._search_row(room, giris, cikis) for room in rooms])
        if not rooms:
            messagebox.showinfo("Sonuç", "Bu kriterlere uygun oda bulunamadı.", parent=self)

    def _search_row(self, room, giris: str, cikis: str) -> tuple:
        """Arama tablosunun bir satırını döner: oda bilgileri ve aranan tarihler için Hotel'in hesapladığı toplam."""
        total = self.app.hotel.calculate_price(room.no, giris, cikis)
        return str(room.no), (*room_values(room), format_price(total))

    def _on_result_double_click(self, event) -> None:
        """Bir satıra çift tıklanınca o odayı seçer; başlığa veya boş alana tıklama yok sayılır."""
        if self.result_table.identify_row(event.y):
            self._select_room()

    def _reset_search_results(self) -> None:
        """Arama sonuçlarını temizler ve tabloda arama yapılmasını isteyen mesajı gösterir."""
        set_empty_text(self.result_table, SEARCH_HINT)
        fill_table(self.result_table, [])

    def _select_room(self) -> None:
        """Seçili odayı ve son aramanın bilgilerini rezervasyon formuna aktarıp o sekmeye geçer."""
        room_no = selected_row_id(self.result_table, self, "Lütfen tablodan bir oda seçin.")
        if room_no is None:
            return
        giris, cikis, kisi_sayisi = self.last_search
        self._clear_booking_form()  # Önceki müşterinin bilgileri yeni seçime karışmasın.
        set_entry(self.booking["oda_no"], self._room_choice_for(room_no))
        set_entry(self.booking["giris"], giris)
        set_entry(self.booking["cikis"], cikis)
        set_entry(self.booking["kisi_sayisi"], kisi_sayisi)
        self.notebook.select(self.booking_tab)

    # ------------------------------------------------------------------
    # Rezervasyon yapma
    # ------------------------------------------------------------------
    def _refresh_room_choices(self) -> None:
        """Oda no listesini kişi sayısına yeten odalarla günceller; kutudaki yazılı değere dokunmaz."""
        rooms = self.app.run_safely(self.app.hotel.rooms_for_guests, self.guest_count.get())
        if rooms is None:
            return
        # Yalnızca açılır listenin seçenekleri değişir; seçili oda no olduğu gibi kalır.
        self.booking["oda_no"]["values"] = [_room_choice_text(room) for room in rooms]

    def _selected_room_no(self) -> str:
        """Oda No kutusundaki seçenek metninden oda numarasını döner; elle yazılmışsa ("203") olduğu gibi döner."""
        text = self.booking["oda_no"].get()
        return self.room_labels.get(text, text)

    def _room_choice_for(self, room_no: str) -> str:
        """Oda numarasının listedeki seçenek metnini döner; bulunamazsa numaranın kendisini döner."""
        return next((label for label, no in self.room_labels.items() if no == room_no), room_no)

    def _booking_values(self) -> list[str]:
        """Formdaki değerleri Hotel'in parametre sırasıyla döner; Oda No yerine yalnızca oda numarası verilir."""
        values = {key: entry.get() for key, entry in self.booking.items()}
        values["oda_no"] = self._selected_room_no()
        return list(values.values())

    def _update_summary(self) -> None:
        """Özet kartını formdaki Oda No ve tarihlere göre yeniler; tüm değerler Hotel'den gelir.

        Kullanıcı yazarken değerler eksik veya geçersiz olabilir: hata penceresi açılmaz,
        hesaplanamayan alanlar '—' gösterilir. (Gece sayısının pozitifliğini de Hotel doğrular.)
        """
        shown, breakdown = {}, None
        room = self._quietly(self.app.hotel.get_room, self._selected_room_no())
        if room is not None:
            shown = {"oda": str(room.no), "tip": room_type_text(room.tip),
                     "gecelik_fiyat": format_price(room.gecelik_fiyat)}
            breakdown = self._quietly(self.app.hotel.price_breakdown, room.no,
                                      self.booking["giris"].get(), self.booking["cikis"].get())
        if breakdown is not None:
            shown.update(self._price_texts(breakdown))
        for key, var in self.summary_vars.items():
            var.set(shown.get(key, NO_VALUE))
        has_discount = breakdown is not None and breakdown["indirim"] > 0
        self.discount_label.configure(foreground=SUCCESS if has_discount else TEXT)

    @staticmethod
    def _price_texts(breakdown: dict) -> dict:
        """Hotel'in ücret dökümünü özet kartındaki gece, indirim ve toplam metinlerine çevirir."""
        discount = breakdown["indirim"]
        return {
            "gece": str(breakdown["gece"]),
            "indirim": f"-{format_price(discount)}" if discount > 0 else NO_DISCOUNT_TEXT,
            "toplam": format_price(breakdown["toplam_ucret"]),
        }

    @staticmethod
    def _quietly(func, *args):
        """func(*args) çağırır; geçersiz girişte hata penceresi açmadan None döner (canlı özet için)."""
        try:
            return func(*args)
        except (ValidationError, StorageError):
            return None

    def _clear_booking_form(self) -> None:
        """Rezervasyon formundaki tüm alanları boşaltır.

        Kişi sayısı boşalınca StringVar izlemesi oda no listesini kendiliğinden tüm odalara döndürür.
        """
        for entry in self.booking.values():
            entry.delete(0, "end")

    def _make_reservation(self) -> None:
        """Önce özeti gösterip onay alır, onaylanırsa rezervasyonu oluşturur."""
        values = self._booking_values()
        # 1) Hotel bilgileri doğrular ve kaydetmeden özet hazırlar (hatalar onaydan önce görülür).
        summary = self.app.run_safely(self.app.hotel.preview_reservation, *values)
        if summary is None:
            return
        # 2) Müşteri özeti görüp onaylar.
        if not messagebox.askyesno("Rezervasyon Onayı", self._summary_text(summary), parent=self):
            return
        # 3) Rezervasyon kaydedilir; numarası Hotel tarafından üretilir.
        rez = self.app.run_safely(self.app.hotel.create_reservation, *values)
        if rez is None:
            return
        messagebox.showinfo(
            "Rezervasyon Oluşturuldu",
            f"Rezervasyonunuz başarıyla oluşturuldu.\n\nRezervasyon numaranız: {rez.id}\n\n"
            "Sorgulama ve iptal işlemleri için bu numarayı saklayın.",
            parent=self,
        )
        self._clear_booking_form()
        self.on_show()  # Odaları tazeler, artık güncel olmayan arama sonuçlarını temizler.

    @staticmethod
    def _summary_text(summary: dict) -> str:
        """Hotel'in hazırladığı rezervasyon özetini onay penceresi metnine çevirir."""
        discount_lines = ""
        if summary["indirim"] > 0:
            discount_lines = (
                f"Ara Toplam: {format_price(summary['ara_toplam'])}\n"
                f"İndirim ({DISCOUNT_PERCENT}, {DISCOUNT_MIN_NIGHTS}+ gece): -{format_price(summary['indirim'])}\n"
            )
        return (
            "Aşağıdaki bilgilerle rezervasyon oluşturulsun mu?\n\n"
            f"Müşteri: {summary['ad']} {summary['soyad']}\n"
            f"Telefon: {summary['telefon']}\n"
            f"Oda: {summary['oda_no']} ({room_type_text(summary['oda_tipi'])})\n"
            f"Giriş Tarihi: {summary['giris']}\n"
            f"Çıkış Tarihi: {summary['cikis']}\n"
            f"Kişi Sayısı: {summary['kisi_sayisi']}\n"
            f"Gece Sayısı: {summary['gece']}\n"
            f"Gecelik Fiyat: {format_price(summary['gecelik_fiyat'])}\n"
            f"{discount_lines}"
            f"Toplam Tutar: {format_price(summary['toplam_ucret'])}"
        )

    # ------------------------------------------------------------------
    # Rezervasyon sorgulama ve iptal
    # ------------------------------------------------------------------
    def _query_reservation(self) -> None:
        """Girilen numaradaki rezervasyonun bilgilerini gösterir."""
        self._show_details(self.query_entry.get())

    def _show_details(self, rez_id) -> None:
        """Önceki bilgileri temizler, rezervasyonu Hotel'den alıp etiketlerde gösterir."""
        self._clear_details()
        details = self.app.run_safely(self.app.hotel.reservation_details, rez_id)
        if details is None:
            return
        self.queried_id = details["id"]
        show_details(self.detail_vars, details)
        # İptal yalnızca aktif rezervasyonda mümkündür (iptal edilmiş/tamamlanmışı Hotel reddeder).
        set_enabled(self.cancel_button, details["durum"] == STATUS_ACTIVE)

    def _clear_details(self) -> None:
        """Gösterilen rezervasyon bilgilerini ve sorgulanan numarayı temizler."""
        self.queried_id = None
        show_details(self.detail_vars, None)
        set_enabled(self.cancel_button, False)

    def _cancel_reservation(self) -> None:
        """Sorgulanan rezervasyonu onay alarak iptal eder ve güncel durumunu gösterir."""
        if self.queried_id is None:
            messagebox.showwarning("Uyarı", "Önce bir rezervasyon sorgulayın.", parent=self)
            return
        question = f"{self.queried_id} numaralı rezervasyonu iptal etmek istediğinize emin misiniz?"
        if not messagebox.askyesno("İptal Onayı", question, parent=self):
            return
        # Zaten iptal edilmiş veya tamamlanmışsa Hotel hata verir; mesajı run_safely gösterir.
        rez = self.app.run_safely(self.app.hotel.cancel_reservation, self.queried_id)
        if rez is None:
            return
        messagebox.showinfo("İptal Edildi", f"{rez.id} numaralı rezervasyon iptal edildi.", parent=self)
        self._show_details(rez.id)  # Durumun "İptal Edildi" olarak görünmesi için yeniden sorgulanır.
        self.on_show()
