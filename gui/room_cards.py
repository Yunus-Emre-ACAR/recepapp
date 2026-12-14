"""Uygun oda arama sonuçlarını kart olarak gösteren, dikey kaydırılabilir liste.

Kartlardaki gece sayısı ve fiyatlar Hotel.price_breakdown'dan hazır gelir; burada hesap yapılmaz.
"""

import tkinter as tk
from tkinter import ttk

from gui.room_art import create_room_art
from gui.theme import BG
from gui.widgets import DISCOUNT_PERCENT, format_price, room_title

CARD_GAP = 10  # Kartlar arasındaki dikey boşluk (piksel)


class RoomCardList(ttk.Frame):
    """Oda kartlarının kaydırılabilir listesi; kart yokken ortada bir mesaj gösterir."""

    def __init__(self, parent, on_select) -> None:
        """Kaydırma alanını kurar; bir kartın butonuna basılınca on_select(oda_no) çağrılır."""
        super().__init__(parent, style="Page.TFrame")
        self.on_select = on_select
        self._build_scroll_area()
        self.message = ttk.Label(self, style="PageMuted.TLabel", justify="center", anchor="center")

    def _build_scroll_area(self) -> None:
        """Canvas içine kartların duracağı çerçeveyi koyar (Tkinter'da Frame tek başına kaydırılamaz)."""
        self.canvas = tk.Canvas(self, bg=BG, highlightthickness=0)
        scrollbar = ttk.Scrollbar(self, orient="vertical", command=self.canvas.yview,
                                  style="Page.Vertical.TScrollbar")
        self.canvas.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y", padx=(6, 0))
        self.canvas.pack(side="left", fill="both", expand=True)

        self.cards = ttk.Frame(self.canvas, style="Page.TFrame")
        window = self.canvas.create_window(0, 0, window=self.cards, anchor="nw")
        # Kartlar Canvas genişliğine uyar; kartların toplam boyu değişince kaydırma sınırı güncellenir.
        self.canvas.bind("<Configure>", lambda event: self.canvas.itemconfigure(window, width=event.width))
        self.cards.bind("<Configure>", lambda _event: self.canvas.configure(
            scrollregion=self.canvas.bbox("all")))
        # Tekerlek olayı fare altındaki widget'a gider (kartın içindeki bir etiket olabilir); bu yüzden
        # tüm uygulamada dinlenir ve _on_wheel farenin listenin üzerinde olup olmadığına bakar.
        for event_name in ("<MouseWheel>", "<Button-4>", "<Button-5>"):  # Windows; Linux yukarı, aşağı
            self.bind_all(event_name, self._on_wheel, add="+")

    def _on_wheel(self, event) -> None:
        """Fare listenin üzerindeyse ve içerik sığmıyorsa listeyi kaydırır."""
        hovered = str(self.tk.call("winfo", "containing", event.x_root, event.y_root))
        if hovered.startswith(str(self.canvas)) and self.canvas.yview() != (0.0, 1.0):
            up = event.num == 4 or event.delta > 0
            self.canvas.yview_scroll(-2 if up else 2, "units")

    def _scroll_to(self, card) -> None:
        """Kart tamamen görünmüyorsa listeyi kartın başına kaydırır (Tab ile gezerken)."""
        top, bottom = card.winfo_y(), card.winfo_y() + card.winfo_height()
        visible_top = self.canvas.canvasy(0)
        if top < visible_top or bottom > visible_top + self.canvas.winfo_height():
            self.canvas.yview_moveto(top / self.cards.winfo_height())

    def show_message(self, text: str) -> None:
        """Kartları siler ve listenin ortasında verilen mesajı gösterir."""
        self._clear()
        self.message.configure(text=text)
        self.message.place(relx=0.5, rely=0.4, anchor="center")

    def show_rooms(self, results, guests: str) -> None:
        """Her (oda, ücret dökümü) için bir kart gösterir; guests aranan kişi sayısıdır."""
        self._clear()
        for room, price in results:
            self._add_card(room, price, guests)

    def _clear(self) -> None:
        """Kartları ve mesajı kaldırır, listeyi başa sarar."""
        self.message.place_forget()
        for card in self.cards.winfo_children():
            card.destroy()
        self.cards.configure(height=1)  # Boş çerçeve eski boyunu korur; küçültülmezse kaydırma çubuğu kalırdı.
        self.canvas.yview_moveto(0)

    def _add_card(self, room, price: dict, guests: str) -> None:
        """Listeye bir oda kartı ekler: solda resim, ortada oda bilgisi, sağda fiyat ve seçim butonu."""
        card = ttk.Frame(self.cards, style="Card.TFrame", padding=12)
        card.pack(fill="x", pady=(0, CARD_GAP))
        create_room_art(card, room.tip).pack(side="left", anchor="n")
        self._build_price(card, room, price, guests).pack(side="right", fill="y")
        self._build_info(card, room, price).pack(side="left", fill="both", expand=True, padx=14)

    def _build_info(self, card, room, price: dict) -> ttk.Frame:
        """Kartın orta bölümünü kurar (yerleştirmez): başlık, kapasite ve indirim rozeti."""
        info = ttk.Frame(card)
        ttk.Label(info, text=f"{room_title(room.tip)} · {room.no}", style="RoomTitle.TLabel").pack(anchor="w")
        ttk.Label(info, text=f"Kapasite: {room.kapasite} kişi").pack(anchor="w", pady=(4, 8))
        if price["indirim"] > 0:
            ttk.Label(info, text=f"{DISCOUNT_PERCENT} uzun konaklama indirimi", style="Badge.TLabel").pack(
                anchor="w")
        return info

    def _build_price(self, card, room, price: dict, guests: str) -> ttk.Frame:
        """Kartın sağ bölümünü kurar (yerleştirmez): gece/kişi, toplam ücret, gecelik fiyat ve 'Odayı seç' butonu."""
        box = ttk.Frame(card)
        ttk.Label(box, text=f"{price['gece']} gece, {guests} kişi", style="Muted.TLabel").pack(anchor="e")
        if price["indirim"] > 0:
            ttk.Label(box, text=format_price(price["ara_toplam"]), style="OldPrice.TLabel").pack(anchor="e")
        ttk.Label(box, text=format_price(price["toplam_ucret"]), style="Price.TLabel").pack(anchor="e")
        ttk.Label(box, text=f"Gecelik {format_price(price['gecelik_fiyat'])}", style="Muted.TLabel").pack(
            anchor="e")
        button = ttk.Button(box, text="Odayı seç", style="Accent.TButton",
                            command=lambda: self.on_select(room.no))
        button.pack(side="bottom", anchor="e", pady=(6, 0))
        # <<TraverseIn>> yalnızca Tab ile gelindiğinde oluşur; fareyle tıklarken liste kaymaz.
        button.bind("<<TraverseIn>>", lambda _event: self._scroll_to(card))
        return box
