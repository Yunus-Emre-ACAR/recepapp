"""Müşteri paneli: oda görüntüleme, uygun oda arama, rezervasyon oluşturma, sorgulama ve iptal.

Bu dosyada hiçbir hesaplama yapılmaz; gece sayısı, ücret, uygunluk ve doğrulama
Hotel sınıfında yapılır. Burada yalnızca Hotel metotları çağrılır ve sonuçlar gösterilir.
"""

import tkinter as tk
from tkinter import messagebox, ttk

from gui.date_picker import add_calendar_button
from models import STATUS_ACTIVE, STATUS_CANCELLED

# Oda tablolarının sütunları: (anahtar, başlık, genişlik).
ROOM_COLUMNS = (
    ("no", "Oda No", 90),
    ("tip", "Tip", 120),
    ("kapasite", "Kapasite", 90),
    ("fiyat", "Gecelik Fiyat", 150),
)

# Sorgulama sekmesinde gösterilen rezervasyon bilgileri: (anahtar, başlık).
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
STATUS_TEXTS = {STATUS_ACTIVE: "Aktif", STATUS_CANCELLED: "İptal Edildi"}

DATE_HINT = "GG.AA.YYYY"


def format_price(value: float) -> str:
    """Fiyatı Türkçe biçimde metne çevirir (ör. 1000.0 -> '1.000,00 TL')."""
    text = f"{value:,.2f}"  # 1,000.00
    # İngilizce ayırıcıları Türkçeye çevir: virgül <-> nokta.
    return text.replace(",", "#").replace(".", ",").replace("#", ".") + " TL"


class CustomerPage(ttk.Frame):
    """Müşteri paneli ekranı: odalar, uygun oda arama, rezervasyon yapma ve sorgulama/iptal sekmeleri."""

    def __init__(self, parent, app) -> None:
        """Başlığı, sekmeleri ve ana sayfaya dönüş butonunu oluşturur."""
        super().__init__(parent, padding=10)
        self.app = app
        self.last_search = None  # Son başarılı aramanın (giriş, çıkış, kişi sayısı) değerleri
        self.queried_id = None  # Son sorgulanan rezervasyonun numarası

        ttk.Label(self, text="Müşteri Paneli", style="Title.TLabel").pack(pady=(0, 10))
        # Buton önce alta yerleştirilir ki pencere küçülse de görünür kalsın.
        ttk.Button(self, text="Ana Sayfaya Dön", command=lambda: app.show_frame("home")).pack(
            side="bottom", pady=(10, 0)
        )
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
        self._fill_room_table(self.rooms_table, rooms)
        self._refresh_room_choices()
        self._fill_room_table(self.result_table, [])

    # ------------------------------------------------------------------
    # Sekmelerin oluşturulması
    # ------------------------------------------------------------------
    def _add_tab(self, title: str) -> ttk.Frame:
        """Notebook'a yeni bir sekme ekler ve sekmenin çerçevesini döner."""
        tab = ttk.Frame(self.notebook, padding=10)
        self.notebook.add(tab, text=title)
        return tab

    def _build_rooms_tab(self) -> None:
        """Oteldeki tüm odaları gösteren 'Odalar' sekmesini kurar."""
        tab = self._add_tab("Odalar")
        self.rooms_table = self._create_room_table(tab)

    def _build_search_tab(self) -> None:
        """Tarih ve kişi sayısına göre uygun oda arama sekmesini kurar."""
        tab = self._add_tab("Uygun Oda Ara")
        form = ttk.Frame(tab)
        form.pack(anchor="w")
        self.search_giris = self._add_form_row(form, 0, "Giriş Tarihi:", DATE_HINT, calendar=True)
        self.search_cikis = self._add_form_row(form, 1, "Çıkış Tarihi:", DATE_HINT, calendar=True)
        self.search_kisi = self._add_form_row(form, 2, "Kişi Sayısı:")
        ttk.Button(form, text="Ara", command=self._search_rooms).grid(row=3, column=1, sticky="w", padx=5, pady=5)

        # Seçim butonu tablodan önce alta yerleştirilir; tablo kalan alanı doldurur.
        ttk.Button(tab, text="Bu Odayı Seç", command=self._select_room).pack(side="bottom", pady=(5, 0))
        self.result_table = self._create_room_table(tab)
        self.result_table.bind("<Double-1>", self._select_room)

    def _build_booking_tab(self) -> None:
        """Müşteri ve konaklama bilgileriyle rezervasyon yapma sekmesini kurar."""
        self.booking_tab = self._add_tab("Rezervasyon Yap")
        form = ttk.Frame(self.booking_tab)
        form.pack(anchor="w")
        # Sözlüğün sırası Hotel metotlarının parametre sırasıyla aynıdır.
        self.booking = {
            "ad": self._add_form_row(form, 0, "Ad:"),
            "soyad": self._add_form_row(form, 1, "Soyad:"),
            "telefon": self._add_form_row(form, 2, "Telefon:", "05XXXXXXXXX"),
            "oda_no": self._add_form_row(form, 3, "Oda No:", widget_class=ttk.Combobox),
            "giris": self._add_form_row(form, 4, "Giriş Tarihi:", DATE_HINT, calendar=True),
            "cikis": self._add_form_row(form, 5, "Çıkış Tarihi:", DATE_HINT, calendar=True),
            "kisi_sayisi": self._add_form_row(form, 6, "Kişi Sayısı:"),
        }
        # Kişi sayısı kutusu bir StringVar'a bağlanır; kutu her değiştiğinde (yazma, yapıştırma,
        # programla doldurma) oda no seçenekleri yenilenir. İzleme, self.booking hazır olduktan
        # sonra eklenir ki kurulum sırasında tetiklenip hata vermesin.
        self.guest_count = tk.StringVar()
        self.booking["kisi_sayisi"].configure(textvariable=self.guest_count)
        self.guest_count.trace_add("write", lambda *_: self._refresh_room_choices())

        buttons = ttk.Frame(form)
        buttons.grid(row=7, column=1, sticky="w", padx=5, pady=10)
        ttk.Button(buttons, text="Rezervasyon Yap", command=self._make_reservation).pack(side="left")
        ttk.Button(buttons, text="Temizle", command=self._clear_booking_form).pack(side="left", padx=(5, 0))

    def _build_query_tab(self) -> None:
        """Rezervasyon numarasıyla sorgulama ve iptal sekmesini kurar."""
        tab = self._add_tab("Rezervasyon Sorgula / İptal")
        form = ttk.Frame(tab)
        form.pack(anchor="w")
        self.query_entry = self._add_form_row(form, 0, "Rezervasyon No:")
        ttk.Button(form, text="Sorgula", command=self._query_reservation).grid(row=0, column=2, padx=5)

        # Her bilgi için bir başlık etiketi ve değeri gösteren bir StringVar oluşturulur.
        details = ttk.LabelFrame(tab, text="Rezervasyon Bilgileri", padding=10)
        details.pack(anchor="w", fill="x", pady=10)
        self.detail_vars = {}
        for row, (key, title) in enumerate(DETAIL_FIELDS):
            ttk.Label(details, text=f"{title}:").grid(row=row, column=0, sticky="w", padx=5, pady=2)
            self.detail_vars[key] = tk.StringVar()
            ttk.Label(details, textvariable=self.detail_vars[key]).grid(row=row, column=1, sticky="w", padx=5)

        ttk.Button(tab, text="Rezervasyonu İptal Et", command=self._cancel_reservation).pack(anchor="w")

    # ------------------------------------------------------------------
    # Ortak arayüz yardımcıları
    # ------------------------------------------------------------------
    @staticmethod
    def _add_form_row(parent, row: int, label: str, hint: str = "", widget_class=ttk.Entry,
                      calendar: bool = False):
        """Etiket, giriş kutusu, (istenirse) takvim butonu ve (varsa) ipucundan oluşan bir form satırı ekler; giriş kutusunu döner."""
        ttk.Label(parent, text=label).grid(row=row, column=0, sticky="w", padx=5, pady=4)
        widget = widget_class(parent, width=25)
        widget.grid(row=row, column=1, sticky="w", padx=5, pady=4)
        if calendar:
            add_calendar_button(parent, widget).grid(row=row, column=2, sticky="w", padx=5)
        if hint:
            ttk.Label(parent, text=hint, foreground="gray").grid(row=row, column=3, sticky="w", padx=5)
        return widget

    @staticmethod
    def _set_entry(entry, value) -> None:
        """Giriş kutusunun içeriğini verilen değerle değiştirir."""
        entry.delete(0, "end")
        entry.insert(0, str(value))

    @staticmethod
    def _create_room_table(parent) -> ttk.Treeview:
        """Oda sütunlarına sahip bir tablo ve dikey kaydırma çubuğu oluşturup tabloyu döner."""
        container = ttk.Frame(parent)
        container.pack(fill="both", expand=True, pady=(10, 0))
        columns = [key for key, _, _ in ROOM_COLUMNS]
        table = ttk.Treeview(container, columns=columns, show="headings", height=10, selectmode="browse")
        for key, title, width in ROOM_COLUMNS:
            table.heading(key, text=title)
            table.column(key, width=width, anchor="center")
        scrollbar = ttk.Scrollbar(container, orient="vertical", command=table.yview)
        table.configure(yscrollcommand=scrollbar.set)
        table.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        return table

    @staticmethod
    def _fill_room_table(table: ttk.Treeview, rooms) -> None:
        """Tabloyu temizler ve verilen odaları satır olarak ekler (satır kimliği oda numarasıdır)."""
        table.delete(*table.get_children())
        for room in rooms:
            values = (room.no, room.tip, room.kapasite, format_price(room.gecelik_fiyat))
            table.insert("", "end", iid=str(room.no), values=values)

    # ------------------------------------------------------------------
    # Uygun oda arama
    # ------------------------------------------------------------------
    def _search_rooms(self) -> None:
        """Girilen tarih ve kişi sayısına uygun odaları Hotel'den alıp tabloda gösterir."""
        values = (self.search_giris.get(), self.search_cikis.get(), self.search_kisi.get())
        rooms = self.app.run_safely(self.app.hotel.find_available_rooms, *values)
        if rooms is None:  # Hata mesajı run_safely tarafından gösterildi.
            return
        self.last_search = values  # Oda seçilince rezervasyon formuna bu değerler aktarılır.
        self._fill_room_table(self.result_table, rooms)
        if not rooms:
            messagebox.showinfo("Sonuç", "Bu kriterlere uygun oda bulunamadı.", parent=self)

    def _select_room(self, event=None) -> None:
        """Seçili odayı ve son aramanın bilgilerini rezervasyon formuna aktarıp o sekmeye geçer."""
        selection = self.result_table.selection()
        if not selection:
            messagebox.showwarning("Uyarı", "Lütfen tablodan bir oda seçin.", parent=self)
            return
        giris, cikis, kisi_sayisi = self.last_search
        self._clear_booking_form()  # Önceki müşterinin bilgileri yeni seçime karışmasın.
        self._set_entry(self.booking["oda_no"], selection[0])
        self._set_entry(self.booking["giris"], giris)
        self._set_entry(self.booking["cikis"], cikis)
        self._set_entry(self.booking["kisi_sayisi"], kisi_sayisi)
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
        self.booking["oda_no"]["values"] = [str(room.no) for room in rooms]

    def _clear_booking_form(self) -> None:
        """Rezervasyon formundaki tüm alanları boşaltır.

        Kişi sayısı boşalınca StringVar izlemesi oda no listesini kendiliğinden tüm odalara döndürür.
        """
        for entry in self.booking.values():
            entry.delete(0, "end")

    def _make_reservation(self) -> None:
        """Önce özeti gösterip onay alır, onaylanırsa rezervasyonu oluşturur."""
        values = [entry.get() for entry in self.booking.values()]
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
        return (
            "Aşağıdaki bilgilerle rezervasyon oluşturulsun mu?\n\n"
            f"Müşteri: {summary['ad']} {summary['soyad']}\n"
            f"Telefon: {summary['telefon']}\n"
            f"Oda: {summary['oda_no']} ({summary['oda_tipi']})\n"
            f"Giriş Tarihi: {summary['giris']}\n"
            f"Çıkış Tarihi: {summary['cikis']}\n"
            f"Kişi Sayısı: {summary['kisi_sayisi']}\n"
            f"Gece Sayısı: {summary['gece']}\n"
            f"Gecelik Fiyat: {format_price(summary['gecelik_fiyat'])}\n"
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
        shown = self._format_details(details)
        for key, var in self.detail_vars.items():
            var.set(shown[key])

    def _clear_details(self) -> None:
        """Gösterilen rezervasyon bilgilerini ve sorgulanan numarayı temizler."""
        self.queried_id = None
        for var in self.detail_vars.values():
            var.set("")

    @staticmethod
    def _format_details(details: dict) -> dict:
        """Rezervasyon bilgilerini ekranda gösterilecek metinlere çevirir (ad soyad, fiyat, durum)."""
        return {
            **details,
            "ad_soyad": f"{details['ad']} {details['soyad']}",
            "gecelik_fiyat": format_price(details["gecelik_fiyat"]),
            "toplam_ucret": format_price(details["toplam_ucret"]),
            "durum": STATUS_TEXTS.get(details["durum"], details["durum"]),
        }

    def _cancel_reservation(self) -> None:
        """Sorgulanan rezervasyonu onay alarak iptal eder ve güncel durumunu gösterir."""
        if self.queried_id is None:
            messagebox.showwarning("Uyarı", "Önce bir rezervasyon sorgulayın.", parent=self)
            return
        question = f"{self.queried_id} numaralı rezervasyonu iptal etmek istediğinize emin misiniz?"
        if not messagebox.askyesno("İptal Onayı", question, parent=self):
            return
        # Zaten iptal edilmişse Hotel hata verir; mesajı run_safely gösterir.
        rez = self.app.run_safely(self.app.hotel.cancel_reservation, self.queried_id)
        if rez is None:
            return
        messagebox.showinfo("İptal Edildi", f"{rez.id} numaralı rezervasyon iptal edildi.", parent=self)
        self._show_details(rez.id)  # Durumun "İptal Edildi" olarak görünmesi için yeniden sorgulanır.
        self.on_show()
