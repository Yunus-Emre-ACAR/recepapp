"""Oda illüstrasyonları: oda tiplerinin Tkinter Canvas ile çizilen basit resimleri.

Resim dosyası kullanılmaz. Her sahne 160x100 birimlik sanal bir alana çizilir, sonra
Canvas'ın gerçek boyutuna ölçeklenir; böylece aynı çizim her boyutta kullanılabilir.
"""

import tkinter as tk

SCENE_WIDTH, SCENE_HEIGHT = 160, 100  # Sanal çizim alanı
FLOOR_Y = 74  # Duvarın bitip zeminin başladığı yükseklik

# Yalnızca çizimde kullanılan renkler (arayüz paleti gui/theme.py'dedir).
WOOD, WOOD_DARK = "#a9744a", "#875a38"
LINEN, PILLOW = "#ffffff", "#e3e8ef"
SKY, CURTAIN = "#bfe0fb", "#f7f4ee"
LAMP_SHADE = "#ffd166"
FLOOR = "#d8bd98"


def _draw_window(canvas, x: int, width: int = 34) -> None:
    """Çerçeveli, perdeli bir pencere çizer."""
    canvas.create_rectangle(x, 12, x + width, 48, fill=LINEN, outline="")
    canvas.create_rectangle(x + 2, 14, x + width - 2, 46, fill=SKY, outline="")
    canvas.create_rectangle(x + width / 2 - 1, 14, x + width / 2 + 1, 46, fill=LINEN, outline="")
    for curtain_x in (x - 5, x + width - 4):
        canvas.create_rectangle(curtain_x, 10, curtain_x + 9, 54, fill=CURTAIN, outline="")
    canvas.create_rectangle(x - 7, 8, x + width + 7, 10, fill=WOOD_DARK, outline="")


def _draw_lamp(canvas, x: int) -> None:
    """Komodin ve üzerindeki abajuru çizer."""
    canvas.create_rectangle(x, 66, x + 16, 84, fill=WOOD, outline="")
    canvas.create_rectangle(x + 3, 73, x + 13, 75, fill=WOOD_DARK, outline="")
    canvas.create_rectangle(x + 7, 56, x + 9, 66, fill=WOOD_DARK, outline="")
    canvas.create_polygon(x + 4, 47, x + 12, 47, x + 15, 57, x + 1, 57, fill=LAMP_SHADE, outline="")


def _draw_bed(canvas, x: int, width: int, pillows: int, blanket: str) -> None:
    """Önden görünen bir yatak çizer: başlık, yastıklar, nevresim ve örtü."""
    canvas.create_rectangle(x - 2, 42, x + width + 2, 78, fill=WOOD, outline="")
    for leg_x in (x, x + width - 4):
        canvas.create_rectangle(leg_x, 88, leg_x + 4, 94, fill=WOOD_DARK, outline="")
    canvas.create_rectangle(x, 60, x + width, 90, fill=LINEN, outline="")
    slot = width / pillows  # Her yastığa düşen genişlik
    for index in range(pillows):
        left = x + index * slot
        canvas.create_rectangle(left + 4, 52, left + slot - 4, 65, fill=PILLOW, outline="")
    canvas.create_rectangle(x, 70, x + width, 90, fill=blanket, outline="")
    canvas.create_rectangle(x, 70, x + width, 73, fill=LINEN, outline="")


def _draw_sofa(canvas, x: int, color: str, dark: str) -> None:
    """İki kişilik bir koltuk çizer (suit odanın oturma köşesi)."""
    canvas.create_rectangle(x + 4, 56, x + 46, 80, fill=dark, outline="")  # Sırtlık
    for seat_x in (x + 6, x + 26):
        canvas.create_rectangle(seat_x, 70, seat_x + 18, 78, fill=color, outline="")  # Minderler
    canvas.create_rectangle(x + 4, 78, x + 46, 86, fill=color, outline="")
    for side_x in (x, x + 43):
        canvas.create_rectangle(side_x, 66, side_x + 7, 88, fill=dark, outline="")  # Kolçaklar


# Oda tipi -> (duvar rengi, sahnedeki eşyalar). Her eşya: (çizen fonksiyon, parametreleri).
SCENES = {
    "tek": ("#dfeaf5", ((_draw_window, 100), (_draw_lamp, 72), (_draw_bed, 18, 46, 1, "#2f7fd6"))),
    "çift": ("#f3e6da", ((_draw_window, 112), (_draw_lamp, 96), (_draw_bed, 14, 76, 2, "#c8553d"))),
    "aile": ("#e2efe3", ((_draw_window, 82, 22), (_draw_bed, 8, 70, 2, "#3f8f5f"),
                         (_draw_lamp, 85), (_draw_bed, 108, 42, 1, "#e0a030"))),
    "suit": ("#e7e2f2", ((_draw_window, 100, 44), (_draw_lamp, 82), (_draw_bed, 8, 70, 2, "#5b4b9a"),
                         (_draw_sofa, 104, "#a79ad6", "#8273bd"))),
}
DEFAULT_SCENE = SCENES["çift"]  # Tipi bilinmeyen oda için (ör. rezervasyonun odası silinmişse)


def draw_room(canvas: tk.Canvas, tip: str, width: int, height: int) -> None:
    """Canvas'ı temizleyip oda tipinin sahnesini verilen boyuta ölçekleyerek çizer."""
    wall, items = SCENES.get(tip, DEFAULT_SCENE)
    canvas.delete("all")
    canvas.create_rectangle(0, 0, SCENE_WIDTH, FLOOR_Y, fill=wall, outline="")
    canvas.create_rectangle(0, FLOOR_Y, SCENE_WIDTH, SCENE_HEIGHT, fill=FLOOR, outline="")
    for draw, *args in items:
        draw(canvas, *args)
    canvas.scale("all", 0, 0, width / SCENE_WIDTH, height / SCENE_HEIGHT)


def create_room_art(parent, tip: str, width: int = 160, height: int = 100) -> tk.Canvas:
    """Oda tipinin resmini gösteren Canvas'ı oluşturup döner; boyutu değişince resim yeniden çizilir."""
    canvas = tk.Canvas(parent, width=width, height=height, highlightthickness=0, bd=0)
    canvas.bind("<Configure>", lambda event: draw_room(canvas, tip, event.width, event.height))
    return canvas
