"""Ana Tkinter penceresi ve ekranlar (Frame) arası geçiş."""

import tkinter as tk
from tkinter import messagebox, ttk

from gui.customer import CustomerPage
from gui.home import HomePage
from storage import StorageError
from validators import ValidationError


class App(tk.Tk):
    """Tek pencere; sayfalar aynı hücrede üst üste durur, biri öne çıkarılır."""

    def __init__(self, hotel):
        """Pencereyi ve tüm sayfaları kurar, ana ekranı gösterir."""
        super().__init__()
        self.hotel = hotel
        self.title("Mini Otel Rezervasyon Sistemi")
        self.geometry("900x620")
        self.minsize(800, 560)
        ttk.Style().configure("Title.TLabel", font=("Helvetica", 18, "bold"))

        container = ttk.Frame(self)
        container.pack(fill="both", expand=True)
        container.grid_rowconfigure(0, weight=1)
        container.grid_columnconfigure(0, weight=1)

        self.frames = {}
        for name, page_class in (("home", HomePage), ("customer", CustomerPage)):
            frame = page_class(container, self)
            frame.grid(row=0, column=0, sticky="nsew")
            self.frames[name] = frame

        self._build_exit_button()
        self._show_load_errors()
        self.show_frame("home")

    def _build_exit_button(self) -> None:
        """Sağ üst köşeye tüm sayfalarda görünen tek bir Çıkış butonu koyar."""
        # place: sayfa düzenini (yüksekliğini) etkilemez; container'dan sonra
        # oluşturulduğu için sayfaların üstünde kalır.
        ttk.Button(self, text="Çıkış", command=self.destroy).place(
            relx=1.0, x=-10, y=10, anchor="ne"
        )

    def show_frame(self, name: str) -> None:
        """Verilen adlı sayfanın verisini tazeler ve öne çıkarır."""
        frame = self.frames[name]
        frame.on_show()
        frame.tkraise()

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
