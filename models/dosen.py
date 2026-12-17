"""Class Dosen yang mewarisi Pengguna."""

from models.pengguna import Pengguna
from utils.cli_helper import print_menu
from utils.validators import validate_non_empty


class Dosen(Pengguna):
    """Representasi pengguna dengan hak akses Dosen."""

    def __init__(
        self,
        username: str,
        password: str,
        nama: str,
        nidn: str,
        prodi: str,
        user_id: int | None = None,
        dosen_id: int | None = None,
        is_active: bool = True,
    ):
        super().__init__(
            username=username,
            password=password,
            nama=nama,
            role="dosen",
            user_id=user_id,
            is_active=is_active,
        )
        self._dosen_id = dosen_id
        self._nidn = validate_non_empty(nidn, "NIDN")
        self._prodi = validate_non_empty(prodi, "Program Studi")

    @property
    def dosen_id(self) -> int | None:
        return self._dosen_id

    @property
    def nidn(self) -> str:
        return self._nidn

    @nidn.setter
    def nidn(self, value: str) -> None:
        self._nidn = validate_non_empty(value, "NIDN")

    @property
    def prodi(self) -> str:
        return self._prodi

    @prodi.setter
    def prodi(self, value: str) -> None:
        self._prodi = validate_non_empty(value, "Program Studi")

    def get_info_profil(self) -> dict:
        """Mengembalikan profil lengkap Dosen (override Pengguna)."""
        profil = super().get_info_profil()
        profil.update(
            {
                "dosen_id": self._dosen_id,
                "nidn": self._nidn,
                "prodi": self._prodi,
            }
        )
        return profil

    def tampilkan_menu(self) -> None:
        """Menampilkan daftar menu operasional Dosen."""
        print_menu(
            title="MENU DOSEN",
            subtitle=f"Login sebagai: {self.nama} (NIDN: {self.nidn})",
            options=[
                ("1", "Profil Dosen"),
                ("2", "Lihat Jadwal Mengajar"),
                ("3", "Lihat Daftar Mahasiswa"),
                ("4", "Input Nilai Mahasiswa"),
                ("5", "Ubah Nilai Mahasiswa"),
                ("6", "Rekap Nilai Perkuliahan"),
                ("7", "Logout"),
            ],
            border_style="cyan",
        )
