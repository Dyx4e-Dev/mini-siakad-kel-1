"""Class Admin yang mewarisi Pengguna."""

from models.pengguna import Pengguna
from utils.cli_helper import print_menu


class Admin(Pengguna):
    """Representasi pengguna dengan hak akses Admin / BAAK."""

    def __init__(
        self,
        username: str,
        password: str,
        nama: str,
        user_id: int | None = None,
        is_active: bool = True,
    ):
        super().__init__(
            username=username,
            password=password,
            nama=nama,
            role="admin",
            user_id=user_id,
            is_active=is_active,
        )

    def tampilkan_menu(self) -> None:
        """Menampilkan daftar menu operasional Admin/BAAK."""
        print_menu(
            title="MENU ADMIN / BAAK",
            subtitle=f"Login sebagai: {self.nama} ({self.username})",
            options=[
                ("1", "Kelola Data Mahasiswa"),
                ("2", "Kelola Data Dosen"),
                ("3", "Kelola Mata Kuliah"),
                ("4", "Kelola Kelas Perkuliahan"),
                ("5", "Kelola Jadwal Perkuliahan"),
                ("6", "Lihat Data KRS Mahasiswa"),
                ("7", "Laporan Akademik"),
                ("8", "Logout"),
            ],
            border_style="blue",
        )
