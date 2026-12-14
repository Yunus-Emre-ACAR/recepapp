"""Ana sayfa ve müşteri panelinin ortak oda arama çubuğu (giriş, çıkış, kişi sayısı, Ara)."""

import tkinter as tk
from tkinter import ttk

from gui.theme import YELLOW
from gui.widgets import DATE_HINT, create_field, set_entry

GAP = 4  # Sarı çerçevenin ve bölmeler arasındaki sarı çizgilerin kalınlığı (piksel)


class SearchBar(tk.Frame):
    """Sarı çerçeveli yatay arama çubuğu; doğrulama yapmaz, Ara'ya veya Enter'a basılınca on_search'ü çağırır."""

    def __init__(self, parent, on_search) -> None:
        """Tarih, kişi sayısı kutularını ve Ara butonunu yan yana dizer."""
        # Sarı çerçeve ve ayırıcılar, bölmelerin arasından görünen sarı zemindir.
        super().__init__(parent, bg=YELLOW, padx=GAP, pady=GAP)
        # Sıra, Hotel.find_available_rooms'un ilk üç parametresiyle aynıdır.
        self.entries = (
            self._add_cell(0, f"Giriş tarihi ({DATE_HINT})", calendar=True),
            self._add_cell(1, f"Çıkış tarihi ({DATE_HINT})", calendar=True),
            self._add_cell(2, "Kişi sayısı"),
        )
        for entry in self.entries:
            entry.bind("<Return>", lambda _event: on_search())
        ttk.Button(self, text="Ara", style="Search.TButton", command=on_search).grid(
            row=0, column=3, sticky="nsew")

    def _add_cell(self, column: int, label: str, calendar: bool = False) -> ttk.Entry:
        """Çubuğa beyaz bir bölme ekler ve içindeki giriş kutusunu döner."""
        cell, entry = create_field(self, label, calendar=calendar, style="Search.TEntry")
        cell.configure(padding=(10, 6, 8, 4))
        cell.grid(row=0, column=column, sticky="nsew", padx=(0, GAP))
        self.columnconfigure(column, weight=1)
        return entry

    def values(self) -> tuple[str, str, str]:
        """Kutulardaki (giriş, çıkış, kişi sayısı) metinlerini baştaki/sondaki boşluklar olmadan döner."""
        return tuple(entry.get().strip() for entry in self.entries)

    def set_values(self, values) -> None:
        """Kutulara verilen (giriş, çıkış, kişi sayısı) değerlerini yazar."""
        for entry, value in zip(self.entries, values):
            set_entry(entry, value)

    def clear(self) -> None:
        """Tüm kutuları boşaltır."""
        self.set_values(("", "", ""))
