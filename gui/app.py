"""Ana Tkinter penceresi ve ekranlar (Frame) arası geçiş."""

import tkinter as tk
from tkinter import messagebox, ttk

from gui.admin import AdminLoginPage, AdminPage
from gui.customer import CustomerPage
from gui.home import HomePage
from gui.theme import apply_theme
from storage import StorageError
from validators import ValidationError


# Yalnızca giriş yapmış yöneticinin görebileceği sayfalar.
PROTECTED_FRAMES = {"admin"}


class App(tk.Tk):
    """Tek pencere; sayfalar aynı hücreyi paylaşır, aynı anda yalnızca biri yerleştirilir."""

    def __init__(self, hotel):
        """Pencereyi ve tüm sayfaları kurar, ana ekranı gösterir."""
        super().__init__()
        self.hotel = hotel
        self.admin_logged_in = False  # Yönetici oturumu açık mı?
        self.title("Mini Otel Rezervasyon Sistemi")
        self.geometry("1100x740")
        self.minsize(960, 640)
        apply_theme(self)  # Stiller sayfalar kurulmadan önce tanımlanmalı.

        container = ttk.Frame(self, style="Page.TFrame")
        container.pack(fill="both", expand=True)
        container.grid_rowconfigure(0, weight=1)
        container.grid_columnconfigure(0, weight=1)

        self.frames = {}
        pages = (
            ("home", HomePage),
            ("customer", CustomerPage),
            ("admin_login", AdminLoginPage),
            ("admin", AdminPage),
        )
        for name, page_class in pages:
            self.frames[name] = page_class(container, self)

        self._show_load_errors()
        self.show_frame("home")

    def show_frame(self, name: str) -> None:
        """Verilen adlı sayfanın verisini tazeler ve gösterir; korumalı sayfada oturum yoksa giriş sayfasını açar."""
        if name in PROTECTED_FRAMES and not self.admin_logged_in:
            name = "admin_login"
        # Diğer sayfalar üst üste bırakılmaz, kaldırılır: alttaki sayfanın (ör. yönetici paneli) butonlarına
        # Tab tuşuyla ulaşılamasın.
        for other in self.frames.values():
            other.grid_remove()
        frame = self.frames[name]
        frame.grid(row=0, column=0, sticky="nsew")
        frame.focus_set()  # Tab sırası yeni sayfanın başından başlar; on_show isterse bir kutuya odaklanır.
        frame.on_show()

    def login_admin(self, kullanici_adi: str, sifre: str) -> bool:
        """Bilgileri Hotel'e doğrulatır; doğruysa oturumu açıp yönetici panelini gösterir."""
        if not self.run_safely(self.hotel.check_admin, kullanici_adi, sifre):
            return False  # Hata mesajı run_safely tarafından gösterildi.
        self.admin_logged_in = True
        self.show_frame("admin")
        return True

    def logout_admin(self) -> None:
        """Yönetici oturumunu kapatır; paneli (arama, form, grafik penceresi) ve giriş formunu temizleyip ana ekrana döner."""
        self.admin_logged_in = False
        self.frames["admin"].reset()
        self.frames["admin_login"].clear()
        self.show_frame("home")

    def run_safely(self, func, *args):
        """func(*args) çağırır; hata olursa mesaj gösterip None döner."""
        try:
            return func(*args)
        except (ValidationError, StorageError) as hata:
            messagebox.showerror("Hata", str(hata), parent=self)
        except Exception as hata:
            messagebox.showerror(
                "Beklenmeyen Hata", f"Beklenmeyen bir hata oluştu: {hata}", parent=self
            )
        return None

    def report_callback_exception(self, exc, val, tb):
        """Güvenlik ağı: callback'te yakalanmamış hata programı çökertmesin."""
        messagebox.showerror(
            "Beklenmeyen Hata", f"Beklenmeyen bir hata oluştu: {val}", parent=self
        )

    def _show_load_errors(self) -> None:
        """Veri yüklenirken oluşan hatalar varsa tek uyarıda gösterir."""
        if self.hotel.load_errors:
            messagebox.showwarning(
                "Veri Yükleme Uyarısı", "\n".join(self.hotel.load_errors), parent=self
            )
