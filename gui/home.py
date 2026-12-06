"""Ana giriş ekranı (Müşteri Paneli / Yönetici Girişi seçimi)."""

from tkinter import messagebox, ttk


class HomePage(ttk.Frame):
    """Karşılama sayfası; müşteri veya yönetici girişini seçtirir."""

    def __init__(self, parent, app):
        """Başlığı ve panel seçme butonlarını oluşturur."""
        super().__init__(parent)
        self.app = app

        center = ttk.Frame(self)
        center.place(relx=0.5, rely=0.5, anchor="center")
        ttk.Label(center, text="Mini Otel Rezervasyon Sistemi", style="Title.TLabel").pack(pady=(0, 8))
        ttk.Label(center, text="Devam etmek için bir panel seçin.").pack(pady=(0, 24))
        ttk.Button(center, text="Müşteri Paneli", width=24,
                   command=lambda: app.show_frame("customer")).pack(ipady=10, pady=6)
        ttk.Button(center, text="Yönetici Girişi", width=24,
                   command=self._admin_not_ready).pack(ipady=10, pady=6)

    def _admin_not_ready(self) -> None:
        """Yönetici paneli yazılana kadar bilgi mesajı gösterir."""
        messagebox.showinfo("Bilgi", "Yönetici paneli henüz hazır değil.", parent=self)

    def on_show(self) -> None:
        """Ana ekranda tazelenecek veri yoktur."""
        pass
