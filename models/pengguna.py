"""Class induk abstrak Pengguna untuk seluruh aktor sistem Mini SIAKAD."""

from abc import ABC, abstractmethod
from utils.security import verify_password
from utils.validators import validate_non_empty


class Pengguna(ABC):
    """Class induk abstrak yang merepresentasikan pengguna sistem."""

    def __init__(
        self,
        username: str,
        password: str,
        nama: str,
        role: str,
        user_id: int | None = None,
        is_active: bool = True,
    ):
        self._user_id = user_id
        self._username = validate_non_empty(username, "Username")
        self.__password_hash = password or ""
        self._nama = validate_non_empty(nama, "Nama")
        self._role = validate_non_empty(role, "Role").lower()
        self._is_active = bool(is_active)
        self._is_logged_in = False

    @property
    def user_id(self) -> int | None:
        return self._user_id

    @property
    def username(self) -> str:
        return self._username

    @property
    def password(self) -> str:
        """Mengembalikan password hash (bukan plaintext) untuk keperluan enkapsulasi."""
        return self.__password_hash

    @password.setter
    def password(self, new_password_hash: str) -> None:
        self.__password_hash = validate_non_empty(new_password_hash, "Password")

    @property
    def nama(self) -> str:
        return self._nama

    @nama.setter
    def nama(self, value: str) -> None:
        self._nama = validate_non_empty(value, "Nama")

    @property
    def role(self) -> str:
        return self._role

    @property
    def is_active(self) -> bool:
        return self._is_active

    @property
    def is_logged_in(self) -> bool:
        return self._is_logged_in

    def login(self, password_input: str) -> bool:
        """Memverifikasi kredensial password terhadap hash pengguna."""
        if not self._is_active:
            return False
        if verify_password(password_input, self.__password_hash):
            self._is_logged_in = True
            return True
        return False

    def logout(self) -> None:
        """Mengakhiri sesi login pengguna."""
        self._is_logged_in = False

    def get_info_profil(self) -> dict:
        """Mengembalikan ringkasan profil dasar pengguna (dapat dioverride oleh subclass)."""
        return {
            "user_id": self._user_id,
            "username": self._username,
            "nama": self._nama,
            "role": self._role,
        }

    @abstractmethod
    def tampilkan_menu(self) -> None:
        """Menampilkan menu khusus sesuai role pengguna (polimorfisme)."""
