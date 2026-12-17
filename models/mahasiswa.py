"""Class Mahasiswa yang mewarisi Pengguna."""

from models.pengguna import Pengguna
from utils.cli_helper import print_menu
from utils.validators import validate_non_empty, validate_positive_int


class Mahasiswa(Pengguna):
    """Representasi pengguna dengan hak akses Mahasiswa."""

    def __init__(
        self,
        username: str,
        password: str,
        nama: str,
        nim: str,
        prodi: str,
        angkatan: int,
        user_id: int | None = None,
        mahasiswa_id: int | None = None,
        is_active: bool = True,
    ):
        super().__init__(
            username=username,
            password=password,
            nama=nama,
            role="mahasiswa",
            user_id=user_id,
            is_active=is_active,
        )
        self._mahasiswa_id = mahasiswa_id
        self._nim = validate_non_empty(nim, "NIM")
        self._prodi = validate_non_empty(prodi, "Program Studi")
        self._angkatan = validate_positive_int(angkatan, "Angkatan")

    @property
    def mahasiswa_id(self) -> int | None:
        return self._mahasiswa_id

    @property
    def nim(self) -> str:
        return self._nim

    @nim.setter
    def nim(self, value: str) -> None:
        self._nim = validate_non_empty(value, "NIM")

    @property
    def prodi(self) -> str:
        return self._prodi

    @prodi.setter
    def prodi(self, value: str) -> None:
        self._prodi = validate_non_empty(value, "Program Studi")

    @property
    def angkatan(self) -> int:
        return self._angkatan

    @angkatan.setter
    def angkatan(self, value: int) -> None:
        self._angkatan = validate_positive_int(value, "Angkatan")

    def get_info_profil(self) -> dict:
        """Mengembalikan profil lengkap Mahasiswa (override Pengguna)."""
        profil = super().get_info_profil()
        profil.update(
            {
                "mahasiswa_id": self._mahasiswa_id,
                "nim": self._nim,
                "prodi": self._prodi,
                "angkatan": self._angkatan,
            }
        )
        return profil

    def tampilkan_menu(self) -> None:
        """Menampilkan daftar menu operasional Mahasiswa."""
        print_menu(
            title="MENU MAHASISWA",
            subtitle=f"Login sebagai: {self.nama} (NIM: {self.nim})",
            options=[
                ("1", "Profil Mahasiswa"),
                ("2", "Lihat Mata Kuliah & Kelas"),
                ("3", "Pengisian KRS"),
                ("4", "Lihat KRS Saya"),
                ("5", "Jadwal Perkuliahan"),
                ("6", "Lihat Nilai"),
                ("7", "Transkrip Nilai & IPK"),
                ("8", "Logout"),
            ],
            border_style="green",
        )
