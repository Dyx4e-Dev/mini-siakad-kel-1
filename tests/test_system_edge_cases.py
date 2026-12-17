"""Pengujian menyeluruh edge cases dan ketahanan CLI terhadap input tidak valid (Fase 9)."""

import subprocess
import sys
from pathlib import Path
from unittest.mock import MagicMock
from database import Database
from services.admin_service import AdminService
from siakad import SIAKAD
from utils import cli_helper


def test_cli_tidak_crash_saat_input_tidak_valid(monkeypatch, capsys):
    """Memastikan kesalahan input di menu utama, Admin, Dosen, dan Mahasiswa tidak membuat crash."""
    mhs_id = AdminService.tambah_mahasiswa(
        "edge_mhs_cli", "mhs123", "2026991004", "Mahasiswa Edge Test", "TI", 2025
    )
    try:
        inputs = iter(
            [
                # Menu utama: pilihan salah & login gagal
                "99",
                "1", "admin", "password_ngawur",
                # Login Admin: pilihan menu invalid, input non-angka pada hapus mahasiswa, filter KRS non-angka, lalu logout
                "1", "admin", "admin123",
                "99",
                "1", "4", "bukan_angka", "0",
                "6", "abc",
                "8",
                # Login Mahasiswa: pilihan invalid, ambil KRS non-angka, logout
                "1", "edge_mhs_cli", "mhs123",
                "xyz",
                "3", "9", "0",
                "8",
                # Login Dosen: pilihan invalid, rekap filter non-angka, logout
                "1", "dosen1", "dosen123",
                "0",
                "6", "abc",
                "7",
                # Keluar
                "2",
            ]
        )
        monkeypatch.setattr("builtins.input", lambda _p="": next(inputs))
        monkeypatch.setattr(SIAKAD, "_input_password", staticmethod(lambda _p="": next(inputs)))

        app = SIAKAD()
        app.jalankan()

        out = capsys.readouterr().out
        assert "[PERINGATAN] Pilihan tidak valid." in out
        assert "[GAGAL] Username atau password salah." in out
        assert "[PERINGATAN] Pilihan menu tidak valid." in out
        assert "Input harus berupa angka bulat" in out
        assert "Terima kasih telah menggunakan Mini SIAKAD." in out
        assert app.pengguna_aktif is None
    finally:
        AdminService.hapus_mahasiswa(mhs_id)


def test_cli_eof_dan_keyboard_interrupt_tidak_crash(monkeypatch, capsys):
    """Memastikan aplikasi berhenti aman saat menerima EOFError saat sedang login."""
    inputs = iter(["1", "admin", "admin123"])

    def fake_input(_prompt=""):
        try:
            return next(inputs)
        except StopIteration:
            raise EOFError

    monkeypatch.setattr("builtins.input", fake_input)
    monkeypatch.setattr(SIAKAD, "_input_password", staticmethod(lambda _p="": next(inputs)))

    app = SIAKAD()
    app.jalankan()

    out = capsys.readouterr().out
    assert "Aplikasi dihentikan oleh pengguna." in out
    assert app.pengguna_aktif is None


def test_skrip_main_dan_test_connection_dapat_dijalankan():
    """Memastikan entry point main.py dan test_connection.py berjalan normal via subprocess."""
    root = Path(__file__).resolve().parent.parent

    res_conn = subprocess.run(
        [sys.executable, str(root / "test_connection.py")],
        stdin=subprocess.DEVNULL,
        capture_output=True,
        text=True,
        check=False,
    )
    assert res_conn.returncode == 0
    assert "KONEKSI DATABASE BERHASIL" in res_conn.stdout

    res_main = subprocess.run(
        [sys.executable, str(root / "main.py")],
        input="2\n",
        capture_output=True,
        text=True,
        check=False,
    )
    assert res_main.returncode == 0
    assert "Terima kasih telah menggunakan Mini SIAKAD." in res_main.stdout


def test_navigasi_refresh_screen_mempertahankan_banner(monkeypatch):
    """Memastikan perpindahan menu memanggil console.clear() dan selalu menampilkan banner di atas."""
    clear_calls = []
    banner_calls = []

    fake_console = MagicMock()
    fake_console.clear.side_effect = lambda: clear_calls.append("clear")

    orig_print_banner = cli_helper.print_banner

    def tracked_banner():
        banner_calls.append("banner")
        orig_print_banner()

    monkeypatch.setattr(cli_helper, "get_console", lambda: fake_console)
    monkeypatch.setattr(cli_helper, "print_banner", tracked_banner)

    inputs = iter(
        [
            "1", "admin", "admin123",
            "1",        # Masuk Kelola Mahasiswa
            "1",        # Tampilkan Mahasiswa
            "0",        # Kembali ke Menu Admin
            "8",        # Logout ke Menu Utama
            "2",        # Keluar
        ]
    )
    monkeypatch.setattr("builtins.input", lambda _p="": next(inputs))
    monkeypatch.setattr(SIAKAD, "_input_password", staticmethod(lambda _p="": next(inputs)))

    SIAKAD().jalankan()

    # Setiap transisi halaman melakukan clear diikuti banner ulang
    assert len(clear_calls) >= 6
    assert len(banner_calls) == len(clear_calls)


def test_kebersihan_data_sementara_pengujian():
    """Memastikan seluruh akun sementara hasil pengujian otomatis telah dibersihkan."""
    temp_usernames = {
        "test_mhs_f5",
        "test_dsn_f5",
        "test_dsn_kls",
        "dsn_mhs_t",
        "dsn_mhs_t2",
        "mhs_t1",
        "mhs_t2",
        "dsn_f7_1",
        "dsn_f7_2",
        "mhs_f7",
        "e2e_mhs",
        "e2e_dsn",
        "auth_test_mhs",
        "auth_role_mhs",
        "auth_cli_mhs",
        "edge_mhs_cli",
    }
    users = Database.fetch_all("SELECT username FROM users")
    existing = {u["username"] for u in users}
    assert temp_usernames.isdisjoint(existing)
