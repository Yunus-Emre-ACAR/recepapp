"""Arayüzün ortak görünümü: renk paleti, yazı tipleri ve ttk stilleri.

Yalnızca tkinter/ttk kullanılır (ek paket, resim veya .tcl dosyası yok). Temel olarak
her platformda bulunan "clam" teması seçilir ve renkleri burada değiştirilir; böylece
Windows ve Linux'ta aynı görünür. Renkler ve yazı tipleri tek kaynak olarak bu dosyadadır.
"""

import tkinter as tk
from tkinter import font as tkfont
from tkinter import ttk

# ----------------------------------------------------------------------
# Renk paleti
# ----------------------------------------------------------------------
BG = "#f5f5f5"  # Sayfa zemini (açık gri)
SURFACE = "#ffffff"  # Kart, tablo ve giriş kutusu zemini
BORDER = "#e7e7e7"  # İnce kenarlıklar
HEADING_BG = "#f0f3f8"  # Tablo başlığı, pasif sekme, salt okunur kutu
ROW_ALT = "#fafbfc"  # Tablolarda her ikinci satırın zemini (zebra)
HOVER = "#f0f6fd"  # İkincil butonun fare üstündeki zemini
PRESSED = "#dbe9fa"  # İkincil butona basılıyken zemin
TEXT = "#1a1a1a"  # Ana yazı (koyu gri)
MUTED = "#595959"  # İkincil yazı, ipuçları
ACCENT = "#006ce4"  # Vurgu (Booking.com tarzı mavi): birincil buton, bağlantı, odaklı kutu
ACCENT_DARK = "#0057b8"  # Vurgu rengi butonun fare üstü hâli
ACCENT_PRESSED = "#003b95"  # Vurgu rengi butona basılıyken
ACCENT_LIGHT = "#e4f0fe"  # Açık vurgu: seçili satır, takvimde bugün
DANGER = "#d4111e"  # Sil, İptal Et ve Çıkış Yap
DANGER_DARK = "#a30d17"
DANGER_PRESSED = "#7d0a12"
DISABLED_BG = "#d9d9d9"  # Devre dışı birincil buton
SUCCESS = "#008234"  # Aktif rezervasyon durumu, indirim rozeti (yeşil)
CANCELLED_FG = "#c25b5b"  # İptal edilen satırların soluk kırmızı yazısı

# Üst şerit ve arama çubuğu renkleri (lacivert şerit, sarı çerçeve).
NAVY = "#003b95"  # Üst şerit ve üst menü zemini
NAVY_HOVER = "#1a4fa0"  # Şerit üstündeki sekme/butonun fare üstü ve seçili zemini
NAVY_MUTED = "#c9d8f0"  # Lacivert zemin üzerindeki ikincil yazı
YELLOW = "#ffb700"  # Arama çubuğunun çerçevesi, lacivert üstünde odak kenarlığı
INPUT_BORDER = "#868686"  # Giriş kutusu kenarlığı (BORDER'dan koyu, kontrast için)
SCROLL_THUMB = "#c4c9d1"  # Kaydırma çubuğunun tutamağı
SCROLL_THUMB_HOVER = "#a3abb7"  # Tutamağın fare üstü hâli

# Yönetici paneline özel koyu renkler (müşteri panelinden ayrı görünüm için).
SIDEBAR_BG = "#00224f"  # Yan menü (koyu lacivert)
SIDEBAR_HOVER = "#0a3a7a"  # Fare üstündeyken menü butonu
LIGHT_FG = "#f2f6fc"  # Koyu zemin üzerindeki açık yazı

# ----------------------------------------------------------------------
# Yazı tipleri
# ----------------------------------------------------------------------
# Sırayla denenir; ilk bulunan kullanılır (Windows: Segoe UI, Linux: Ubuntu/Noto Sans...).
FONT_CANDIDATES = ("Segoe UI", "Inter", "Ubuntu", "Cantarell", "Noto Sans", "Helvetica")
BASE_SIZE = 10

# Adlandırılmış yazı tipleri: widget'larda font="AppTitle" gibi adıyla kullanılır.
# Ad sabit olduğu için modül yüklenirken kullanılabilir; asıl yazı tipi apply_theme'de oluşturulur.
TITLE_FONT = "AppTitle"
HEADER_FONT = "AppHeader"
MENU_FONT = "AppMenu"
BOLD_FONT = "AppBold"
CARD_VALUE_FONT = "AppCardValue"
SMALL_FONT = "AppSmall"
HERO_FONT = "AppHero"
SUBTITLE_FONT = "AppSubtitle"
BRAND_FONT = "AppBrand"
PRICE_FONT = "AppPrice"
OLD_PRICE_FONT = "AppOldPrice"  # Üstü çizili (indirimsiz) fiyat
FONT_SPECS = {  # ad: (boyut, kalınlık)
    TITLE_FONT: (18, "bold"),
    HEADER_FONT: (13, "bold"),
    MENU_FONT: (11, "normal"),
    BOLD_FONT: (BASE_SIZE, "bold"),
    CARD_VALUE_FONT: (20, "bold"),
    SMALL_FONT: (9, "normal"),
    HERO_FONT: (26, "bold"),
    SUBTITLE_FONT: (14, "normal"),
    BRAND_FONT: (16, "bold"),
    PRICE_FONT: (16, "bold"),
}
# Tk, Python tarafında referansı kalmayan adlandırılmış yazı tipini siler; bu yüzden saklanır.
_fonts = {}

# Tablolarda çift/tek satırların etiketleri (fill_table verir, create_table renklendirir).
ZEBRA_TAGS = ("even", "odd")


def choose_font_family(root) -> str:
    """Sistemde yüklü yazı tiplerinden adaylar listesindeki ilkini döner."""
    installed = set(tkfont.families(root))
    for family in FONT_CANDIDATES:
        if family in installed:
            return family
    return "TkDefaultFont"  # Hiçbiri yoksa Tk'nin varsayılanı


def _create_fonts(root) -> None:
    """Tk'nin varsayılan yazı tiplerini ve uygulamanın adlandırılmış yazı tiplerini seçilen aileye ayarlar."""
    family = choose_font_family(root)
    for name in ("TkDefaultFont", "TkTextFont", "TkHeadingFont", "TkMenuFont", "TkCaptionFont"):
        tkfont.nametofont(name, root=root).configure(family=family, size=BASE_SIZE)
    for name, (size, weight) in FONT_SPECS.items():
        _fonts[name] = tkfont.Font(root=root, name=name, family=family, size=size, weight=weight)
    _fonts[OLD_PRICE_FONT] = tkfont.Font(root=root, name=OLD_PRICE_FONT, family=family,
                                         size=BASE_SIZE, overstrike=True)


def _configure_button(style, name: str, bg: str, fg: str, hover: str, pressed: str,
                      border: str, disabled_bg: str = HEADING_BG, focus_border: str = TEXT) -> None:
    """Düz bir buton stili tanımlar: zemin, yazı, kenarlık ve fare üstü/basılı/devre dışı renkleri."""
    # relief="solid": clam yalnızca 1 piksellik dış kenarlığı (bordercolor) çizer, kabartma olmaz.
    # width=-6: en az 6 karakter genişlik (clam'in varsayılanı -11 dar pencerede fazla yer kaplıyor).
    # focuscolor=bg: clam'in kesikli odak çizgisi gizlenir; odak yerine focus_border ile gösterilir.
    style.configure(name, background=bg, foreground=fg, bordercolor=border,
                    lightcolor=bg, darkcolor=bg, focuscolor=bg, relief="solid",
                    padding=(10, 5), width=-6, anchor="center")
    # map: widget'ın durumuna (active=fare üstünde, pressed=basılı...) göre renk değiştirir.
    # Liste sırası önemlidir: ilk eşleşen durum kullanılır.
    background = [("disabled", disabled_bg), ("pressed", pressed), ("active", hover)]
    style.map(name, background=background, lightcolor=background, darkcolor=background,
              bordercolor=[("disabled", disabled_bg), ("focus", focus_border)],
              foreground=[("disabled", MUTED)])


def _configure_buttons(style) -> None:
    """Booking.com tarzı butonlar: ikincil (TButton), birincil (Accent), tehlike, sade ve lacivert şerit butonları."""
    # İkincil: beyaz zemin, mavi yazı ve mavi kenarlık.
    _configure_button(style, "TButton", SURFACE, ACCENT, HOVER, PRESSED, ACCENT, focus_border=ACCENT_PRESSED)
    _configure_button(style, "Accent.TButton", ACCENT, "white", ACCENT_DARK, ACCENT_PRESSED,
                      ACCENT, DISABLED_BG, focus_border=ACCENT_PRESSED)
    _configure_button(style, "Danger.TButton", DANGER, "white", DANGER_DARK, DANGER_PRESSED,
                      DANGER, DISABLED_BG, focus_border=DANGER_PRESSED)
    _configure_button(style, "Link.TButton", SURFACE, ACCENT, HOVER, PRESSED, SURFACE,
                      focus_border=ACCENT)
    # Lacivert şerit üstündeki butonlar: odak kenarlığı lacivert zeminde görünsün diye sarıdır.
    _configure_button(style, "Navy.TButton", NAVY, "white", NAVY_HOVER, ACCENT_PRESSED, NAVY,
                      NAVY_HOVER, focus_border=YELLOW)
    _configure_button(style, "NavyOutline.TButton", SURFACE, ACCENT, HOVER, PRESSED, SURFACE,
                      focus_border=YELLOW)
    _configure_button(style, "Icon.TButton", SURFACE, ACCENT, HOVER, PRESSED, SURFACE,
                      focus_border=ACCENT)
    # Arama düğmesi: Accent gibi ama daha geniş iç boşluklu.
    _configure_button(style, "Search.TButton", ACCENT, "white", ACCENT_DARK, ACCENT_PRESSED,
                      ACCENT, DISABLED_BG, focus_border=ACCENT_PRESSED)
    style.configure("Accent.TButton", font=BOLD_FONT)
    style.configure("Search.TButton", font=BOLD_FONT, padding=(22, 11))
    # Kompakt simge butonu: takvim simgesi ve takvimdeki ay okları.
    style.configure("Icon.TButton", font=HEADER_FONT, padding=(5, 3))


def _configure_input(style, name: str, border: str, padding: tuple) -> None:
    """Tek bir giriş stili tanımlar: normalde 1 piksel kenarlık, odaklanınca kalın vurgu renkli kenarlık."""
    # bordercolor dış, lightcolor/darkcolor iç çizgidir: iç çizgi zemin renginde kalınca kenarlık ince görünür.
    style.configure(name, fieldbackground=SURFACE, foreground=TEXT, bordercolor=border,
                    lightcolor=SURFACE, darkcolor=SURFACE, insertcolor=TEXT, padding=padding,
                    selectbackground=ACCENT, selectforeground="white")
    style.map(name, bordercolor=[("focus", ACCENT)], lightcolor=[("focus", ACCENT)],
              darkcolor=[("focus", ACCENT)], foreground=[("disabled", MUTED)])


def _configure_inputs(style, root) -> None:
    """Giriş kutusu ve açılır liste: beyaz zemin, ince kenarlık, odaklanınca vurgu renkli kenarlık."""
    for name in ("TEntry", "TCombobox"):
        _configure_input(style, name, INPUT_BORDER, padding=(8, 5))
    # Arama çubuğundaki kutular: sarı çerçevenin içinde kenarlık görünmez, odakta mavi olur.
    _configure_input(style, "Search.TEntry", SURFACE, padding=(3, 5))
    # Salt okunur giriş kutusu (ör. güncellemede Oda No) gri görünür, değiştirilemeyeceği belli olsun.
    style.map("TEntry", fieldbackground=[("readonly", HEADING_BG), ("disabled", HEADING_BG)])
    # Açılır liste salt okunur da olsa beyaz kalır; seçili yazı açık vurgu rengiyle gösterilir.
    style.map("TCombobox", fieldbackground=[("readonly", SURFACE)],
              selectbackground=[("readonly", ACCENT_LIGHT)], selectforeground=[("readonly", TEXT)],
              background=[("active", HOVER), ("pressed", PRESSED)])
    style.configure("TCombobox", background=SURFACE, arrowcolor=MUTED, arrowsize=14)
    # Açılan listenin kendisi klasik tk Listbox'tır; seçenek veritabanıyla renklendirilir.
    root.option_add("*TCombobox*Listbox.background", SURFACE)
    root.option_add("*TCombobox*Listbox.foreground", TEXT)
    root.option_add("*TCombobox*Listbox.selectBackground", ACCENT)
    root.option_add("*TCombobox*Listbox.selectForeground", "white")


def _configure_table(style) -> None:
    """Tablo: yüksek satırlar, düz açık başlık, vurgu renkli seçili satır ve ince kaydırma çubuğu."""
    style.configure("Treeview", background=SURFACE, fieldbackground=SURFACE, foreground=TEXT,
                    bordercolor=BORDER, lightcolor=SURFACE, darkcolor=SURFACE, rowheight=30)
    style.map("Treeview", background=[("selected", ACCENT_LIGHT)], foreground=[("selected", TEXT)])
    style.configure("Treeview.Heading", background=HEADING_BG, foreground=TEXT, font=BOLD_FONT,
                    relief="flat", bordercolor=BORDER, lightcolor=HEADING_BG, darkcolor=HEADING_BG,
                    padding=(2, 4))
    style.map("Treeview.Heading", background=[("active", HOVER)])
    _configure_scrollbar(style)


def _configure_scrollbar(style) -> None:
    """Kaydırma çubuğu: oksuz, belirgin gri tutamak; kaydıracak içerik yoksa tutamak görünmez."""
    # Yerleşimden ok düğmeleri çıkarılır; yalnızca oluk (trough) ve tutamak (thumb) kalır.
    style.layout("Vertical.TScrollbar", [("Vertical.Scrollbar.trough", {"sticky": "ns", "children": [
        ("Vertical.Scrollbar.thumb", {"expand": True, "sticky": "nswe"})]})])
    style.configure("TScrollbar", background=SCROLL_THUMB, troughcolor=SURFACE, bordercolor=SURFACE,
                    lightcolor=SCROLL_THUMB, darkcolor=SCROLL_THUMB, gripcount=0)
    # ttk, içeriğin tamamı görünürken çubuğu "disabled" durumuna alır.
    colors = [("disabled", SURFACE), ("active", SCROLL_THUMB_HOVER)]
    style.map("TScrollbar", background=colors, lightcolor=colors, darkcolor=colors)
    # Gri sayfa zemininde duran çubuk (oda kartları listesi): oluğu ve boş hâli zeminle aynı renktedir.
    page_colors = [("disabled", BG), ("active", SCROLL_THUMB_HOVER)]
    style.configure("Page.Vertical.TScrollbar", troughcolor=BG, bordercolor=BG)
    style.map("Page.Vertical.TScrollbar", background=page_colors, lightcolor=page_colors,
              darkcolor=page_colors)


def _configure_containers(style) -> None:
    """Çerçeve, etiket, başlıklı kutu (LabelFrame) ve sekme (Notebook) görünümleri."""
    style.configure("TFrame", background=SURFACE)
    style.configure("Page.TFrame", background=BG)  # Sayfa zemini
    style.configure("Card.TFrame", background=SURFACE, bordercolor=BORDER, relief="solid",
                    borderwidth=1)
    style.configure("TLabel", background=SURFACE, foreground=TEXT)
    style.configure("Muted.TLabel", foreground=MUTED)
    style.configure("Title.TLabel", font=TITLE_FONT)
    style.configure("Value.TLabel", font=BOLD_FONT, foreground=TEXT)  # Bilgi kutusu değerleri
    # Ayraç öğesi, zeminden hesapladığı koyu bir gölgeyle çizilir (rengi ayarlanamaz); bu yüzden yerine
    # yalnızca zemin rengini boyayan öğe konur ve 1 piksellik açık çizgi olur.
    style.layout("Horizontal.TSeparator", [("Separator.background", {"sticky": "nswe"})])
    style.configure("TSeparator", background=BORDER)
    style.configure("TLabelframe", background=SURFACE, bordercolor=BORDER, lightcolor=SURFACE,
                    darkcolor=SURFACE, relief="solid", borderwidth=1)
    style.configure("TLabelframe.Label", background=SURFACE, foreground=TEXT, font=BOLD_FONT)
    _configure_navy(style)
    _configure_page_labels(style)
    _configure_notebook(style)


def _configure_navy(style) -> None:
    """Lacivert üst şerit çerçevesi ve üzerindeki etiketler (marka, ikincil yazı, ana sayfa başlığı)."""
    style.configure("Navy.TFrame", background=NAVY)
    style.configure("NavyMuted.TLabel", background=NAVY, foreground=NAVY_MUTED)
    style.configure("Brand.TLabel", background=NAVY, foreground="white", font=BRAND_FONT)
    style.configure("Hero.TLabel", background=NAVY, foreground="white", font=HERO_FONT)
    style.configure("HeroSub.TLabel", background=NAVY, foreground="white", font=SUBTITLE_FONT)


def _configure_page_labels(style) -> None:
    """Sayfa zemindeki (BG) ve kart içindeki (SURFACE) özel etiketler, fiyat ve rozet."""
    style.configure("PageTitle.TLabel", background=BG, foreground=TEXT, font=TITLE_FONT)
    style.configure("PageMuted.TLabel", background=BG, foreground=MUTED)
    style.configure("RoomTitle.TLabel", background=SURFACE, foreground=ACCENT, font=HEADER_FONT)
    style.configure("Price.TLabel", background=SURFACE, foreground=TEXT, font=PRICE_FONT)
    style.configure("OldPrice.TLabel", background=SURFACE, foreground=DANGER, font=OLD_PRICE_FONT)
    style.configure("FieldLabel.TLabel", background=SURFACE, foreground=TEXT, font=SMALL_FONT)
    style.configure("SectionTitle.TLabel", background=SURFACE, foreground=TEXT, font=HEADER_FONT)
    # Rezervasyon özetindeki açık mavi toplam alanı.
    style.configure("Total.TFrame", background=ACCENT_LIGHT)
    style.configure("Total.TLabel", background=ACCENT_LIGHT, foreground=TEXT, font=HEADER_FONT)
    style.configure("TotalPrice.TLabel", background=ACCENT_LIGHT, foreground=TEXT, font=CARD_VALUE_FONT)
    style.configure("Badge.TLabel", background=SUCCESS, foreground="white", font=BOLD_FONT,
                    padding=(6, 2))


def _configure_notebook(style) -> None:
    """Üst menü gibi görünen sekmeler: lacivert zemin, beyaz yazı, seçili sekme açık lacivert kutu."""
    # tabmargins=(sol, üst, sağ, alt): solda 20 piksel boşluk, altta biraz lacivert boşluk.
    # Kenarlık renkleri sayfa zeminiyle aynıdır; yoksa içeriğin çevresinde lacivert bir çerçeve görünür.
    style.configure("TNotebook", background=NAVY, bordercolor=BG, lightcolor=BG,
                    darkcolor=BG, borderwidth=0, tabmargins=(20, 4, 0, 4))
    style.configure("TNotebook.Tab", background=NAVY, foreground="white", bordercolor=NAVY,
                    lightcolor=NAVY, darkcolor=NAVY, focuscolor=NAVY, padding=(16, 9))
    # Seçili sekmenin kenarlığı beyazdır. clam seçili sekmeyi farklı iç boşlukla çizdiği için boşluk burada
    # yeniden verilir; böylece sekme seçilince boyutu değişmez.
    style.map("TNotebook.Tab",
              background=[("selected", NAVY_HOVER), ("active", NAVY_HOVER)],
              lightcolor=[("selected", NAVY_HOVER), ("active", NAVY_HOVER)],
              darkcolor=[("selected", NAVY_HOVER), ("active", NAVY_HOVER)],
              bordercolor=[("selected", "white")],
              foreground=[("selected", "white"), ("active", "white")],
              padding=[("selected", (16, 9))])


def apply_theme(root: tk.Tk) -> None:
    """clam temasını seçer, yazı tiplerini ayarlar ve tüm ortak ttk stillerini tanımlar (bir kez çağrılır)."""
    _create_fonts(root)
    root.configure(bg=BG)
    style = ttk.Style(root)
    style.theme_use("clam")
    # "." tüm stillerin atasıdır: burada verilen değerler her widget'a varsayılan olur.
    style.configure(".", background=SURFACE, foreground=TEXT, font="TkDefaultFont",
                    selectbackground=ACCENT, selectforeground="white", troughcolor=BG)
    _configure_containers(style)
    _configure_buttons(style)
    _configure_inputs(style, root)
    _configure_table(style)
