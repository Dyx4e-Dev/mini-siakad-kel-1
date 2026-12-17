"""Class utama SIAKAD untuk mengelola alur aplikasi Mini SIAKAD."""

import getpass
import sys
from cli.admin_cli import AdminCLI
from cli.dosen_cli import DosenCLI
from cli.mahasiswa_cli import MahasiswaCLI
from database import DatabaseError
from models.pengguna import Pengguna
from services.auth_service import AuthService, AuthenticationError
from utils.cli_helper import (
    print_error,
    print_info,
    print_menu,
    print_success,
    print_warning,
    prompt_text,
    refresh_screen,
)


class SIAKAD:
    """Orkestrator utama alur autentikasi dan menu berbasis role."""

    def __init__(self):
        self._pengguna_aktif: Pengguna | None = None

    @property
    def pengguna_aktif(self) -> Pengguna | None:
        return self._pengguna_aktif

    @pengguna_aktif.setter
    def pengguna_aktif(self, pengguna: Pengguna | None) -> None:
        if pengguna is not None and not isinstance(pengguna, Pengguna):
            raise TypeError("pengguna_aktif harus berupa turunan Pengguna atau None.")
        self._pengguna_aktif = pengguna

    @staticmethod
    def cek_akses_role(pengguna: Pengguna | None, role_dibutuhkan: str) -> bool:
        """Memastikan pengguna sedang login dan memiliki role yang sesuai."""
        if pengguna is None or not pengguna.is_logged_in:
            return False
        return pengguna.role == role_dibutuhkan.strip().lower()

    def pastikan_akses_role(self, role_dibutuhkan: str) -> Pengguna:
        """Mengembalikan pengguna aktif jika sesuai role, atau menolak akses."""
        if not self.cek_akses_role(self._pengguna_aktif, role_dibutuhkan):
            raise PermissionError(
                f"Akses ditolak! Menu ini hanya dapat diakses oleh role '{role_dibutuhkan}'."
            )
        return self._pengguna_aktif

    def login_pengguna(self, username: str, password: str) -> Pengguna:
        """Melakukan autentikasi ke database dan menyimpan sesi pengguna aktif."""
        pengguna = AuthService.authenticate(username, password)
        self._pengguna_aktif = pengguna
        return pengguna

    def tampilkan_menu_aktif(self) -> None:
        """Memanggil tampilkan_menu() secara polimorfik sesuai role pengguna aktif."""
        if self._pengguna_aktif is None or not self._pengguna_aktif.is_logged_in:
            raise PermissionError("Belum ada pengguna yang login.")
        self._pengguna_aktif.tampilkan_menu()

    def logout_pengguna(self) -> None:
        """Melakukan logout pengguna aktif."""
        if self._pengguna_aktif is not None:
            self._pengguna_aktif.logout()
            self._pengguna_aktif = None

    @staticmethod
    def _input_password(prompt: str = "Password: ") -> str:
        """Membaca password dari terminal (tersembunyi di TTY, standar input saat non-TTY)."""
        if sys.stdin is not None and sys.stdin.isatty():
            return getpass.getpass(prompt)
        return input(prompt)

    def _arahkan_ke_menu_role(self) -> None:
        """Mengarahkan pengguna aktif ke handler menu sesuai rolenya."""
        if self._pengguna_aktif is None:
            return
        role = self._pengguna_aktif.role
        if role == "admin":
            self._menu_admin()
        elif role == "dosen":
            self._menu_dosen()
        elif role == "mahasiswa":
            self._menu_mahasiswa()
        else:
            refresh_screen()
            print_error(f"Role '{role}' tidak dikenali.", tag="AKSES DITOLAK")
            self.logout_pengguna()

    def _menu_admin(self) -> None:
        """Handler loop menu Admin (akses dijaga ketat untuk role admin)."""
        self.pastikan_akses_role("admin")
        while self._pengguna_aktif is not None and self._pengguna_aktif.is_logged_in:
            self.tampilkan_menu_aktif()
            pilihan = prompt_text("Pilih menu (1-8): ").strip()
            if pilihan == "8":
                nama = self._pengguna_aktif.nama
                self.logout_pengguna()
                refresh_screen()
                print_info(f"Logout berhasil. Sampai jumpa, {nama}.")
                break
            if pilihan in {"1", "2", "3", "4", "5", "6", "7"}:
                AdminCLI.tangani_pilihan(pilihan)
            else:
                refresh_screen()
                print_warning("Pilihan menu tidak valid.")

    def _menu_mahasiswa(self) -> None:
        """Handler loop menu Mahasiswa (akses dijaga ketat untuk role mahasiswa)."""
        mahasiswa = self.pastikan_akses_role("mahasiswa")
        while self._pengguna_aktif is not None and self._pengguna_aktif.is_logged_in:
            self.tampilkan_menu_aktif()
            pilihan = prompt_text("Pilih menu (1-8): ").strip()
            if pilihan == "8":
                nama = self._pengguna_aktif.nama
                self.logout_pengguna()
                refresh_screen()
                print_info(f"Logout berhasil. Sampai jumpa, {nama}.")
                break
            if pilihan in {"1", "2", "3", "4", "5", "6", "7"}:
                MahasiswaCLI.tangani_pilihan(mahasiswa, pilihan)
            else:
                refresh_screen()
                print_warning("Pilihan menu tidak valid.")

    def _menu_dosen(self) -> None:
        """Handler loop menu Dosen (akses dijaga ketat untuk role dosen)."""
        dosen = self.pastikan_akses_role("dosen")
        while self._pengguna_aktif is not None and self._pengguna_aktif.is_logged_in:
            self.tampilkan_menu_aktif()
            pilihan = prompt_text("Pilih menu (1-7): ").strip()
            if pilihan == "7":
                nama = self._pengguna_aktif.nama
                self.logout_pengguna()
                refresh_screen()
                print_info(f"Logout berhasil. Sampai jumpa, {nama}.")
                break
            if pilihan in {"1", "2", "3", "4", "5", "6"}:
                DosenCLI.tangani_pilihan(dosen, pilihan)
            else:
                refresh_screen()
                print_warning("Pilihan menu tidak valid.")

    def jalankan(self) -> None:
        """Menjalankan loop utama aplikasi CLI Mini SIAKAD."""
        try:
            refresh_screen()
            while True:
                print_menu(
                    title="MENU UTAMA",
                    options=[
                        ("1", "Login"),
                        ("2", "Keluar"),
                    ],
                    border_style="cyan",
                )
                pilihan = prompt_text("Pilih menu (1-2): ").strip()

                if pilihan == "1":
                    username = prompt_text("Username: ").strip()
                    password = self._input_password("Password: ")
                    try:
                        pengguna = self.login_pengguna(username, password)
                        refresh_screen()
                        print_success(
                            f"Login berhasil! Selamat datang, {pengguna.nama} ({pengguna.role.upper()})."
                        )
                        self._arahkan_ke_menu_role()
                    except AuthenticationError as err:
                        refresh_screen()
                        print_error(str(err), tag="GAGAL")
                    except DatabaseError as err:
                        refresh_screen()
                        print_error(f"Terjadi gangguan database: {err}", tag="ERROR DB")
                    except PermissionError as err:
                        refresh_screen()
                        print_error(str(err), tag="AKSES DITOLAK")
                        self.logout_pengguna()
                elif pilihan == "2":
                    refresh_screen()
                    print_info("Terima kasih telah menggunakan Mini SIAKAD.")
                    break
                else:
                    refresh_screen()
                    print_warning("Pilihan tidak valid. Silakan pilih 1 atau 2.")
        except (KeyboardInterrupt, EOFError):
            print()
            print_warning("Aplikasi dihentikan oleh pengguna.")
            self.logout_pengguna()

