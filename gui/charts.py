"""Gelir grafiği penceresi: çubuk grafik yalnızca tkinter.Canvas ile çizilir (ek kütüphane gerekmez).

Bu dosyada iş mantığı ve istatistik hesabı yoktur; çizilecek veriyi çağıran verir, burada yalnızca piksel hesabı yapılır.
"""

import tkinter as tk

from gui.theme import ACCENT, BOLD_FONT, BORDER, HEADER_FONT, MUTED, SMALL_FONT, SURFACE, TEXT
from gui.widgets import format_price, format_price_short

CHART_WIDTH = 600  # Başlangıç tuval boyutu (piksel)
CHART_HEIGHT = 400
MIN_WIDTH = 560  # Pencere bundan küçültülemez (etiketler sıkışmasın)
MIN_HEIGHT = 320
MARGIN_LEFT = 110  # Sol eksen adı ve değer yazıları için boşluk
MARGIN_RIGHT = 20
MARGIN_TOP = 70  # Başlık ve en yüksek çubuğun değer yazısı için boşluk
MARGIN_BOTTOM = 65  # Oda tipi etiketi ve eksen adı için boşluk
SLOT_FILL = 0.6  # Çubuk, kendi payının bu oranı kadar geniş olur
GUIDE_COUNT = 4  # Yatay kılavuz çizgisi sayısı (tabanın üstünde)


def bar_height(value: float, max_value: float, plot_height: float) -> float:
    """Çubuk yüksekliğini (piksel) döner: değer / en büyük değer * çizim alanı. En büyük değer 0 ise 0 döner."""
    if max_value <= 0:
        return 0.0
    return value / max_value * plot_height


def draw_chart(canvas: tk.Canvas, labels: list[str], values: list[float]) -> None:
    """Tuvali silip çubuk grafiği tuvalin o anki boyutuna göre baştan çizer."""
    canvas.delete("all")
    width, height = canvas.winfo_width(), canvas.winfo_height()
    left, right = MARGIN_LEFT, width - MARGIN_RIGHT
    top, base = MARGIN_TOP, height - MARGIN_BOTTOM
    plot_height = base - top
    max_value = max(values, default=0)
    canvas.create_text(width / 2, 28, text="Oda Tipine Göre Gelir", font=HEADER_FONT, fill=TEXT)
    # Yatay kılavuz çizgileri ve sol taraftaki tam sayı değer yazıları; hiç gelir yoksa çizilmez (hepsi "0 TL" olurdu).
    if max_value > 0:
        for step in range(1, GUIDE_COUNT + 1):
            y = base - plot_height * step / GUIDE_COUNT
            canvas.create_line(left, y, right, y, fill=BORDER, dash=(2, 4))
            canvas.create_text(left - 8, y, text=format_price_short(round(max_value * step / GUIDE_COUNT)),
                               anchor="e", font=SMALL_FONT, fill=MUTED)
    # Her oda tipi için eşit genişlikte bir pay; çubuk payın ortasına çizilir.
    slot = (right - left) / max(len(values), 1)
    for index, (label, value) in enumerate(zip(labels, values)):
        center = left + slot * (index + 0.5)
        bar_top = base - bar_height(value, max_value, plot_height)
        canvas.create_rectangle(center - slot * SLOT_FILL / 2, bar_top, center + slot * SLOT_FILL / 2, base,
                                fill=ACCENT, width=0)
        # width=slot: sığmayan uzun yazı satıra bölünür, yan çubuğun yazısına binmez.
        canvas.create_text(center, bar_top - 5, text=format_price(value), anchor="s", width=slot,
                           justify="center", font=SMALL_FONT, fill=TEXT)
        canvas.create_text(center, base + 8, text=label, anchor="n", width=slot,
                           justify="center", font=BOLD_FONT, fill=TEXT)
    # Eksen çizgileri (çubukların üstüne çizilir) ve eksen adları.
    canvas.create_line(left, base, right, base, fill=BORDER, width=2)
    canvas.create_line(left, top, left, base, fill=BORDER, width=2)
    canvas.create_text((left + right) / 2, height - 14, text="Oda Tipi", font=SMALL_FONT, fill=MUTED)
    canvas.create_text(16, (top + base) / 2, text="Gelir (TL)", angle=90, font=SMALL_FONT, fill=MUTED)


def show_revenue_chart(parent, labels: list[str], values: list[float]) -> tk.Toplevel:
    """Oda tiplerine göre geliri çubuk grafik olarak yeni bir pencerede gösterir ve pencereyi döner.

    Pencere ana pencereye bağlıdır (transient): onunla birlikte simge durumuna küçülür ve hep üstünde durur.
    Aynı anda tek pencere olması ve çıkışta kapatılması çağıranın (StatsSection) işidir.
    """
    window = tk.Toplevel(parent)
    window.title("Oda Tipine Göre Gelir Grafiği")
    window.transient(parent.winfo_toplevel())
    window.configure(bg=SURFACE)
    window.minsize(MIN_WIDTH, MIN_HEIGHT)
    canvas = tk.Canvas(window, width=CHART_WIDTH, height=CHART_HEIGHT, bg=SURFACE, highlightthickness=0)
    canvas.pack(fill="both", expand=True)
    # Pencere boyutu değişince (ve ilk açılışta) grafik yeni boyuta göre yeniden çizilir.
    canvas.bind("<Configure>", lambda event: draw_chart(canvas, labels, values))
    return window
