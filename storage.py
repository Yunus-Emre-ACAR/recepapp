"""JSON dosyalarından oda ve rezervasyon okuma/yazma işlemleri."""

import json
from pathlib import Path

from models import Reservation, Room

DATA_DIR = Path(__file__).parent / "data"
ROOMS_FILE = DATA_DIR / "rooms.json"
RESERVATIONS_FILE = DATA_DIR / "reservations.json"

_SUFFIX = "Boş liste ile devam ediliyor."


class StorageError(Exception):
    """Dosyaya yazılamadığında fırlatılır; mesajı Türkçe ve kullanıcıya gösterilebilir."""


def _read_json_list(path: Path, from_dict) -> tuple[list, str | None]:
    """JSON listesini okuyup her kaydı from_dict ile nesneye çevirir; hata olursa ([], mesaj) döner."""
    ad = path.name
    try:
        text = path.read_text(encoding="utf-8")
    except FileNotFoundError:
        return [], f"{ad} dosyası bulunamadı. {_SUFFIX}"
    except (OSError, UnicodeDecodeError) as hata:
        return [], f"{ad} dosyası okunamadı ({hata}). {_SUFFIX}"
    try:
        data = json.loads(text)
    except ValueError:
        return [], f"{ad} dosyası bozuk (geçersiz JSON). {_SUFFIX}"
    if not isinstance(data, list):
        return [], f"{ad} dosyası bozuk (kök eleman liste olmalıdır). {_SUFFIX}"
    try:
        return [from_dict(kayit) for kayit in data], None
    except (KeyError, ValueError, TypeError, AttributeError):
        return [], f"{ad} dosyasındaki kayıtlar bozuk (eksik veya hatalı alan). {_SUFFIX}"


def _write_json_list(items: list, path: Path) -> None:
    """Nesnelerin to_dict listesini JSON olarak yazar; OSError olursa StorageError fırlatır."""
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        text = json.dumps([item.to_dict() for item in items], ensure_ascii=False, indent=4)
        path.write_text(text, encoding="utf-8")
    except OSError as hata:
        raise StorageError(f"{path.name} dosyasına kaydedilemedi: {hata}") from hata


def load_rooms(path: Path = ROOMS_FILE) -> tuple[list[Room], str | None]:
    """Odaları dosyadan okur; (oda listesi, hata mesajı veya None) döner."""
    return _read_json_list(path, Room.from_dict)


def load_reservations(path: Path = RESERVATIONS_FILE) -> tuple[list[Reservation], str | None]:
    """Rezervasyonları dosyadan okur; (rezervasyon listesi, hata mesajı veya None) döner."""
    return _read_json_list(path, Reservation.from_dict)


def save_rooms(rooms: list[Room], path: Path = ROOMS_FILE) -> None:
    """Odaları JSON dosyasına yazar; yazılamazsa StorageError fırlatır."""
    _write_json_list(rooms, path)


def save_reservations(reservations: list[Reservation], path: Path = RESERVATIONS_FILE) -> None:
    """Rezervasyonları JSON dosyasına yazar; yazılamazsa StorageError fırlatır."""
    _write_json_list(reservations, path)
