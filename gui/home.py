"""Ana giriş ekranı: oda arama çubuğu, oda tipi kartları ve Müşteri Paneli / Yönetici Girişi geçişleri."""

from tkinter import ttk

from gui.room_art import create_room_art
from gui.search_bar import SearchBar
from gui.widgets import DISCOUNT_NOTE, create_top_bar, room_title
from models import ROOM_TYPES

PAGE_MARGIN = 24  # Sayfanın sol ve sağ boşluğu (piksel)
CARD_PAD = 7  # Oda tipi kartlarının iki yanındaki boşluk (piksel)


class HomePage(ttk.Frame):
    """Karşılama sayfası; arama ve oda tipi kartları müşteri panelini açar, yönetici girişi ayrı butondadır."""

    def __init__(self, parent, app) -> None:
        """Üst şeridi, lacivert karşılama alanını, arama çubuğunu ve oda tipi kartlarını oluşturur."""
        super().__init__(parent, style="Page.TFrame")
        self.app = app
        create_top_bar(self, "Rezervasyon Sistemi", (
            ("Müşteri Paneli", "NavyOutline.TButton", lambda: app.show_frame("customer")),
            ("Yönetici Girişi", "NavyOutline.TButton", lambda: app.show_frame("admin_login")),
            ("Çıkış", "Navy.TButton", app.destroy),
        )).pack(fill="x")
        hero = self._build_hero()
        hero.pack(fill="x")
        # Arama çubuğu pack yerine place ile konur ki lacivert alanın alt kenarına yarı yarıya binsin.
        self.search_bar = SearchBar(self, self._search)
        self.search_bar.place(in_=hero, x=PAGE_MARGIN, rely=1.0, anchor="w",
                              relwidth=1.0, width=-2 * PAGE_MARGIN, bordermode="outside")
        self._build_room_types().pack(fill="x", padx=PAGE_MARGIN - CARD_PAD, pady=(50, 16))
        self._build_query_strip().pack(fill="x", padx=PAGE_MARGIN)

    def on_show(self) -> None:
        """Arama kutularını boşaltır; sonraki müşteri öncekinin yazdıklarını görmez."""
        self.search_bar.clear()

    def _build_hero(self) -> ttk.Frame:
        """Büyük başlıklı lacivert karşılama alanını kurar (yerleştirmez)."""
        # Alttaki geniş boşluk, üzerine binen arama çubuğuna yer açar.
        hero = ttk.Frame(self, style="Navy.TFrame", padding=(PAGE_MARGIN, 20, PAGE_MARGIN, 64))
        ttk.Label(hero, text="Konaklayacağınız odayı bulun", style="Hero.TLabel").pack(anchor="w")
        ttk.Label(hero, text="Tarihlerinizi ve kişi sayısını girin, uygun odaları hemen görün.",
                  style="HeroSub.TLabel").pack(anchor="w", pady=(4, 0))
        return hero

    def _build_room_types(self) -> ttk.Frame:
        """'Oda tipine göre göz atın' bölümünü ve dört oda tipi kartını kurar (yerleştirmez)."""
        section = ttk.Frame(self, style="Page.TFrame")
        ttk.Label(section, text="Oda tipine göre göz atın", style="PageTitle.TLabel").grid(
            row=0, column=0, columnspan=len(ROOM_TYPES), sticky="w", padx=CARD_PAD)
        ttk.Label(section, text=DISCOUNT_NOTE, style="PageMuted.TLabel").grid(
            row=1, column=0, columnspan=len(ROOM_TYPES), sticky="w", padx=CARD_PAD, pady=(0, 10))
        for column, tip in enumerate(ROOM_TYPES):
            section.columnconfigure(column, weight=1, uniform="room_type")
            self._build_type_card(section, tip).grid(
                row=2, column=column, sticky="nsew", padx=CARD_PAD)
        return section

    def _build_type_card(self, parent, tip: str) -> ttk.Frame:
        """Oda tipinin resmini ve adını taşıyan, tıklanabilir kartı kurar (yerleştirmez)."""
        card = ttk.Frame(parent, style="Card.TFrame", padding=1)
        art = create_room_art(card, tip, height=180)
        art.configure(cursor="hand2")
        art.bind("<Button-1>", lambda _event: self._browse_type(tip))
        art.pack(fill="x")
        # Ad bir butondur; böylece karta Tab ile de ulaşılır.
        ttk.Button(card, text=room_title(tip), style="Link.TButton",
                   command=lambda: self._browse_type(tip)).pack(fill="x", padx=6, pady=6)
        return card

    def _build_query_strip(self) -> ttk.Frame:
        """Mevcut rezervasyonu olan müşteriyi sorgulama sekmesine götüren kartı kurar (yerleştirmez)."""
        strip = ttk.Frame(self, style="Card.TFrame", padding=(16, 12))
        ttk.Button(strip, text="Rezervasyonumu Sorgula",
                   command=lambda: self.app.frames["customer"].open_query_tab()).pack(side="right")
        ttk.Label(strip, text="Rezervasyonunuz mu var?", style="SectionTitle.TLabel").pack(anchor="w")
        ttk.Label(strip, text="Rezervasyon numaranızla sorgulayın veya iptal edin.",
                  style="Muted.TLabel").pack(anchor="w")
        return strip

    def _search(self) -> None:
        """Girilen bilgilerle müşteri panelinde arama yapar; hata varsa ana sayfada kalınır."""
        self.app.frames["customer"].search_from_home(self.search_bar.values())

    def _browse_type(self, tip: str) -> None:
        """Müşteri panelinin arama sekmesini bu oda tipi seçili olarak açar; yazılmış tarihler korunur."""
        self.app.frames["customer"].open_search_tab(self.search_bar.values(), tip)
