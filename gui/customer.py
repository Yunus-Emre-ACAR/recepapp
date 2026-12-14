"""Müşteri paneli: oda görüntüleme, uygun oda arama, rezervasyon oluşturma, sorgulama ve iptal.

Bu dosyada hiçbir hesaplama yapılmaz; gece sayısı, ücret, uygunluk ve doğrulama
Hotel sınıfında yapılır. Burada yalnızca Hotel metotları çağrılır ve sonuçlar gösterilir.
"""

import tkinter as tk
from tkinter import messagebox, ttk

from gui.room_cards import RoomCardList
from gui.search_bar import SearchBar
from gui.theme import SUCCESS, TEXT
from gui.widgets import (
    DATE_HINT, DISCOUNT_NOTE, DISCOUNT_PERCENT, ROOM_COLUMNS, create_card, create_details_grid,
    create_field, create_page_title, create_table, create_top_bar, fill_room_table, format_price,
    format_price_short, room_type_text, set_enabled, set_entry, show_details,
)
from hotel import DISCOUNT_MIN_NIGHTS
from models import ALL_ROOM_TYPES, ROOM_TYPES, STATUS_ACTIVE
from storage import StorageError
from validators import ValidationError

# Uygun oda listesinde, arama yapılmadan önce ve sonuç çıkmadığında gösterilen mesajlar.
SEARCH_HINT = "Giriş ve çıkış tarihi ile kişi sayısını girip Ara'ya basın."
NO_RESULT_TEXT = "Bu kriterlere uygun oda bulunamadı.\nTarihleri veya filtreleri değiştirip yeniden deneyin."
QUERY_HINT = "Rezervasyon numaranızı girip Sorgula'ya basın; bilgiler burada görünür."

# Rezervasyon özeti kartının satırları: (anahtar, başlık). Toplam ayrıca, altta mavi alanda gösterilir.
SUMMARY_FIELDS = (
    ("oda", "Oda"),
    ("tip", "Tip"),
    ("gece", "Gece Sayısı"),
    ("gecelik_fiyat", "Gecelik Fiyat"),
    ("ara_toplam", "Ara Toplam"),
    ("indirim", "İndirim"),
)
NO_VALUE = "—"  # Henüz bilinmeyen (eksik/geçersiz girişe bağlı) değer
NO_DISCOUNT_TEXT = "Yok"
SIDE_WIDTH = 220  # Filtre kutusunun genişliği (piksel)
SUMMARY_WIDTH = 300  # Rezervasyon özeti kartının genişliği (piksel)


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

        create_top_bar(self, "Müşteri Paneli", (
            ("Ana Sayfaya Dön", "NavyOutline.TButton", self.go_home),
        )).pack(fill="x")
        # Sekmeler lacivert şeridin devamı gibi görünsün diye boşluk bırakılmadan yerleştirilir.
        self.notebook = ttk.Notebook(self)
        self.notebook.pack(fill="both", expand=True)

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
        self.search_bar.clear()
        self._reset_filters()
        self.last_search = None
        self._reset_search_results()
        self.notebook.select(0)
        self.app.show_frame("home")

    # ------------------------------------------------------------------
    # Sekmelerin oluşturulması
    # ------------------------------------------------------------------
    def _add_tab(self, title: str) -> ttk.Frame:
        """Notebook'a yeni bir sekme ekler ve sekmenin çerçevesini döner."""
        tab = ttk.Frame(self.notebook, style="Page.TFrame", padding=(24, 16))
        self.notebook.add(tab, text=title)
        return tab

    def _build_rooms_tab(self) -> None:
        """Oteldeki tüm odaları gösteren 'Odalar' sekmesini kurar."""
        tab = self._add_tab("Odalar")
        create_page_title(tab, "Odalarımız", "Oteldeki tüm odalar, kapasiteleri ve gecelik fiyatları").pack(anchor="w")
        self.rooms_table = create_table(tab, ROOM_COLUMNS)

    def _build_search_tab(self) -> None:
        """Uygun oda arama sekmesini kurar: üstte arama çubuğu, solda filtreler, sağda sonuç kartları."""
        self.search_tab = self._add_tab("Uygun Oda Ara")
        self.search_tab.configure(padding=(24, 16, 24, 0))  # Kart listesi pencerenin altına kadar uzar.
        self.search_bar = SearchBar(self.search_tab, self._search_rooms)
        self.search_bar.pack(fill="x", pady=(0, 14))
        self._build_filter_box(self.search_tab).pack(side="left", anchor="n", padx=(0, 16))

        results = ttk.Frame(self.search_tab, style="Page.TFrame")
        results.pack(side="left", fill="both", expand=True)
        self.result_title, self.result_info = tk.StringVar(), tk.StringVar()
        ttk.Label(results, textvariable=self.result_title, style="PageTitle.TLabel").pack(anchor="w")
        ttk.Label(results, textvariable=self.result_info, style="PageMuted.TLabel").pack(anchor="w", pady=(0, 8))
        self.card_list = RoomCardList(results, self._select_room)
        self.card_list.pack(fill="both", expand=True)

    def _build_filter_box(self, parent) -> ttk.Frame:
        """Oda tipi ve gecelik fiyat aralığı filtrelerinin kutusunu kurar (yerleştirmez)."""
        box = create_card(parent, "Filtreler")
        ttk.Frame(box, width=SIDE_WIDTH).pack()  # Kutunun en az genişliğini belirleyen boş satır
        self.filter_tip = self._add_filter(box, "Oda tipi", ttk.Combobox)
        # Tipler büyük harfle gösterilir ("Çift"); Hotel filtreyi küçük harfe çevirerek doğrular.
        room_types = tuple(room_type_text(tip) for tip in ROOM_TYPES)
        self.filter_tip.configure(values=(ALL_ROOM_TYPES,) + room_types, state="readonly")
        self.filter_min = self._add_filter(box, "En düşük gecelik fiyat (TL)")
        self.filter_max = self._add_filter(box, "En yüksek gecelik fiyat (TL)")
        for entry in (self.filter_min, self.filter_max):
            entry.bind("<Return>", lambda _event: self._search_rooms())
        self._reset_filters()
        ttk.Button(box, text="Uygula", command=self._search_rooms).pack(fill="x", pady=(4, 0))
        return box

    @staticmethod
    def _add_filter(box, label: str, widget_class=ttk.Entry):
        """Filtre kutusuna bir alan ekler ve giriş kutusunu döner."""
        field, widget = create_field(box, label, widget_class)
        field.pack(fill="x", pady=(0, 10))
        return widget

    def _build_booking_tab(self) -> None:
        """Müşteri ve konaklama bilgileriyle rezervasyon yapma sekmesini kurar."""
        self.booking_tab = self._add_tab("Rezervasyon Yap")
        # Solda form, sağda sabit genişlikte canlı özet kartı; form kalan genişliği doldurur.
        self.booking_tab.columnconfigure(0, weight=1)
        self._build_booking_form(self.booking_tab).grid(row=0, column=0, sticky="new")
        self._build_summary_card(self.booking_tab).grid(row=0, column=1, sticky="n", padx=(16, 0))
        self._watch_booking_fields()
        self._update_summary()

    def _build_booking_form(self, parent) -> ttk.Frame:
        """Müşteri ve konaklama kartlarından ve altındaki butonlardan oluşan formu kurar (yerleştirmez)."""
        form = ttk.Frame(parent, style="Page.TFrame")
        # Alanlar Tab sırasıyla oluşturulur: kişi sayısı, oda listesini daralttığı için odadan öncedir.
        guest = self._add_section(form, "Müşteri Bilgileri")
        self.booking = {
            "ad": self._add_booking_field(guest, 0, 0, "Ad"),
            "soyad": self._add_booking_field(guest, 0, 1, "Soyad"),
            "telefon": self._add_booking_field(guest, 1, 0, "Telefon (05XXXXXXXXX)"),
        }
        stay = self._add_section(form, "Konaklama Bilgileri")
        self.booking.update({
            "giris": self._add_booking_field(stay, 0, 0, f"Giriş tarihi ({DATE_HINT})", calendar=True),
            "cikis": self._add_booking_field(stay, 0, 1, f"Çıkış tarihi ({DATE_HINT})", calendar=True),
            "kisi_sayisi": self._add_booking_field(stay, 1, 0, "Kişi sayısı"),
            "oda_no": self._add_booking_field(stay, 1, 1, "Oda No", widget_class=ttk.Combobox),
        })
        buttons = ttk.Frame(form, style="Page.TFrame")
        buttons.pack(anchor="w")
        ttk.Button(buttons, text="Rezervasyon Yap", style="Accent.TButton",
                   command=self._make_reservation).pack(side="left", ipady=3)
        ttk.Button(buttons, text="Temizle", command=self._clear_booking_form).pack(
            side="left", padx=(8, 0), ipady=3)
        return form

    @staticmethod
    def _add_section(parent, title: str) -> ttk.Frame:
        """Forma başlıklı beyaz bir kart ekler; alanların dizileceği iki sütunlu ızgarayı döner."""
        card = create_card(parent, title)
        card.pack(fill="x", pady=(0, 14))
        grid = ttk.Frame(card)
        grid.pack(fill="x")
        for column in (0, 1):
            grid.columnconfigure(column, weight=1, uniform="booking")
        return grid

    @staticmethod
    def _add_booking_field(grid, row: int, column: int, label: str, **options):
        """Izgaranın verilen hücresine bir form alanı ekler ve giriş kutusunu döner."""
        field, widget = create_field(grid, label, **options)
        field.grid(row=row, column=column, sticky="ew", padx=(0, 8) if column == 0 else (8, 0), pady=4)
        return widget

    def _build_summary_card(self, parent) -> ttk.Frame:
        """Seçilen oda ve tarihlere göre kendiliğinden güncellenen 'Rezervasyon Özeti' kartını kurar (yerleştirmez)."""
        card = create_card(parent, "Rezervasyon Özeti")
        rows = ttk.Frame(card)
        rows.pack(fill="x")
        rows.columnconfigure(1, weight=1, minsize=SUMMARY_WIDTH // 2)
        self.summary_vars = {}
        for row, (key, title) in enumerate(SUMMARY_FIELDS):
            ttk.Label(rows, text=title, style="Muted.TLabel").grid(row=row, column=0, sticky="w", pady=3)
            self.summary_vars[key] = tk.StringVar()
            value = ttk.Label(rows, textvariable=self.summary_vars[key], style="Value.TLabel")
            value.grid(row=row, column=1, sticky="e", pady=3)
            if key == "indirim":
                self.discount_label = value  # İndirim varsa yeşil gösterilir.
        self._build_total_box(card).pack(fill="x", pady=(10, 10))
        ttk.Label(card, text=DISCOUNT_NOTE, style="Muted.TLabel", wraplength=SUMMARY_WIDTH - 40).pack(anchor="w")
        return card

    def _build_total_box(self, card) -> ttk.Frame:
        """Özet kartının açık mavi zeminli, büyük yazılı toplam alanını kurar (yerleştirmez)."""
        box = ttk.Frame(card, style="Total.TFrame", padding=12)
        self.summary_vars["toplam"] = tk.StringVar()
        ttk.Label(box, text="Toplam", style="Total.TLabel").pack(anchor="w")
        ttk.Label(box, textvariable=self.summary_vars["toplam"], style="TotalPrice.TLabel").pack(anchor="e")
        return box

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
        tab = self.query_tab = self._add_tab("Rezervasyon Sorgula / İptal")
        search = create_card(tab, "Rezervasyonunuzu sorgulayın")
        search.pack(fill="x", pady=(0, 14))
        field, self.query_entry = create_field(search, "Rezervasyon No")
        field.pack(side="left")
        self.query_entry.configure(width=24)
        self.query_entry.bind("<Return>", lambda _event: self._query_reservation())
        ttk.Button(search, text="Sorgula", style="Accent.TButton", command=self._query_reservation).pack(
            side="left", anchor="s", padx=(10, 0))

        self.query_message = ttk.Label(tab, text=QUERY_HINT, style="PageMuted.TLabel")
        self._build_reservation_card(tab)
        self._clear_details()

    def _build_reservation_card(self, parent) -> None:
        """Sorgulanan rezervasyonun kartını kurar; kart yalnızca bir rezervasyon gösterilirken yerleştirilir."""
        self.reservation_card = create_card(parent, "Rezervasyon Bilgileri")
        details, self.detail_vars = create_details_grid(self.reservation_card)
        details.pack(fill="x")
        ttk.Separator(self.reservation_card).pack(fill="x", pady=12)
        # Yalnızca aktif bir rezervasyon sorgulandığında etkinleşir (bkz. _show_details).
        self.cancel_button = ttk.Button(self.reservation_card, text="Rezervasyonu İptal Et",
                                        style="Danger.TButton", command=self._cancel_reservation)
        self.cancel_button.pack(anchor="w")

    # ------------------------------------------------------------------
    # Uygun oda arama
    # ------------------------------------------------------------------
    def open_search_tab(self, values, tip: str = ALL_ROOM_TYPES) -> None:
        """Paneli arama sekmesinde açar; çubuğa verilen değerleri, filtreye verilen oda tipini yazar."""
        self.app.show_frame("customer")  # on_show eski sonuçları temizler.
        self.search_bar.set_values(values)
        self.filter_tip.set(room_type_text(tip))
        self.notebook.select(self.search_tab)

    def search_from_home(self, values) -> None:
        """Ana sayfadaki aramayı yapar; başarılıysa paneli sonuçlarla açar, hatada ana sayfada kalınır."""
        rooms = self.app.run_safely(self.app.hotel.find_available_rooms, *values)
        if rooms is None:
            return
        # Panel sonuçlardan önce açılır; aksi hâlde on_show yeni sonuçları da temizlerdi.
        self.open_search_tab(values)
        self._show_results(values, rooms)

    def _search_rooms(self) -> None:
        """Arama çubuğundaki bilgilere ve filtrelere uygun odaları Hotel'den alıp kart olarak gösterir."""
        values = self.search_bar.values()
        filters = (self.filter_tip.get(), self.filter_min.get(), self.filter_max.get())
        rooms = self.app.run_safely(self.app.hotel.find_available_rooms, *values, *filters)
        if rooms is not None:  # None ise hata mesajı run_safely tarafından gösterildi.
            self._show_results(values, rooms)

    def _show_results(self, values, rooms) -> None:
        """Başarılı aramanın değerlerini saklar, sonuç başlığını ve oda kartlarını gösterir."""
        self.last_search = values  # Oda seçilince rezervasyon formuna bu değerler aktarılır.
        giris, cikis, kisi_sayisi = values
        self.result_title.set(f"{len(rooms)} uygun oda bulundu")
        self.result_info.set(f"{giris} – {cikis} · {kisi_sayisi} kişi")
        if rooms:
            # Fiyatlar aranan tarihler için Hotel'den alınır.
            results = [(room, self.app.hotel.price_breakdown(room.no, giris, cikis)) for room in rooms]
            self.card_list.show_rooms(results, kisi_sayisi)
        else:
            self.card_list.show_message(NO_RESULT_TEXT)

    def _reset_search_results(self) -> None:
        """Arama sonuçlarını temizler ve arama yapılmasını isteyen mesajı gösterir."""
        self.result_title.set("Uygun odalar")
        self.result_info.set("")
        self.card_list.show_message(SEARCH_HINT)

    def _reset_filters(self) -> None:
        """Filtreleri 'Tümü' ve boş fiyat aralığına döndürür."""
        self.filter_tip.set(ALL_ROOM_TYPES)
        self.filter_min.delete(0, "end")
        self.filter_max.delete(0, "end")

    def _select_room(self, room_no: int) -> None:
        """Seçilen odayı ve son aramanın bilgilerini rezervasyon formuna aktarıp o sekmeye geçer."""
        giris, cikis, kisi_sayisi = self.last_search
        self._clear_booking_form()  # Önceki müşterinin bilgileri yeni seçime karışmasın.
        set_entry(self.booking["oda_no"], self._room_choice_for(str(room_no)))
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
        return [values["ad"], values["soyad"], values["telefon"], self._selected_room_no(),
                values["giris"], values["cikis"], values["kisi_sayisi"]]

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
        """Hotel'in ücret dökümünü özet kartındaki gece, ara toplam, indirim ve toplam metinlerine çevirir."""
        discount = breakdown["indirim"]
        return {
            "gece": str(breakdown["gece"]),
            "ara_toplam": format_price(breakdown["ara_toplam"]),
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
    def open_query_tab(self) -> None:
        """Paneli sorgulama sekmesinde açar ve imleci rezervasyon no kutusuna koyar."""
        self.app.show_frame("customer")
        self.notebook.select(self.query_tab)
        self.query_entry.focus_set()

    def _query_reservation(self) -> None:
        """Girilen numaradaki rezervasyonun bilgilerini gösterir."""
        self._show_details(self.query_entry.get())

    def _show_details(self, rez_id) -> None:
        """Önceki bilgileri temizler, rezervasyonu Hotel'den alıp rezervasyon kartında gösterir."""
        self._clear_details()
        details = self.app.run_safely(self.app.hotel.reservation_details, rez_id)
        if details is None:
            return
        self.queried_id = details["id"]
        show_details(self.detail_vars, details)
        # İptal yalnızca aktif rezervasyonda mümkündür (iptal edilmiş/tamamlanmışı Hotel reddeder).
        set_enabled(self.cancel_button, details["durum"] == STATUS_ACTIVE)
        self.query_message.pack_forget()
        self.reservation_card.pack(fill="x")

    def _clear_details(self) -> None:
        """Rezervasyon bilgilerini ve sorgulanan numarayı temizler; kart yerine yönlendirme mesajı görünür."""
        self.queried_id = None
        show_details(self.detail_vars, None)
        set_enabled(self.cancel_button, False)
        self.reservation_card.pack_forget()
        self.query_message.pack(anchor="w")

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
