"""Pengujian integrasi autentikasi dan kontrol akses role terhadap database mini_siakad."""

import pytest
from models import Admin, Dosen, Mahasiswa
from services.admin_service import AdminService
from services.auth_service import AuthService, AuthenticationError
from siakad import SIAKAD


def test_login_berhasil_tiga_role_dari_database():
    mhs_id = AdminService.tambah_mahasiswa(
        "auth_test_mhs", "mhs123", "2026991001", "Mahasiswa Auth Test", "TI", 2025
    )
    try:
        admin = AuthService.authenticate("admin", "admin123")
        assert isinstance(admin, Admin)
        assert admin.is_logged_in
        assert admin.nama == "Administrator BAAK"

        dosen = AuthService.authenticate("dosen1", "dosen123")
        assert isinstance(dosen, Dosen)
        assert dosen.is_logged_in
        assert dosen.nidn == "0101018501"

        mhs = AuthService.authenticate("auth_test_mhs", "mhs123")
        assert isinstance(mhs, Mahasiswa)
        assert mhs.is_logged_in
        assert mhs.nim == "2026991001"
    finally:
        AdminService.hapus_mahasiswa(mhs_id)


def test_login_gagal_kredensial_salah_atau_kosong():
    with pytest.raises(AuthenticationError):
        AuthService.authenticate("tidak_ada", "admin123")

    with pytest.raises(AuthenticationError):
        AuthService.authenticate("admin", "password_salah")

    with pytest.raises(AuthenticationError):
        AuthService.authenticate("", "")


def test_pembatasan_hak_akses_antar_role():
    mhs_id = AdminService.tambah_mahasiswa(
        "auth_role_mhs", "mhs123", "2026991002", "Mahasiswa Role Test", "TI", 2025
    )
    try:
        app = SIAKAD()

        # Belum login: tidak boleh masuk menu mana pun
        with pytest.raises(PermissionError):
            app.pastikan_akses_role("admin")

        # Login sebagai Mahasiswa -> ditolak masuk menu Admin & Dosen
        app.login_pengguna("auth_role_mhs", "mhs123")
        assert app.cek_akses_role(app.pengguna_aktif, "mahasiswa")
        with pytest.raises(PermissionError):
            app._menu_admin()
        with pytest.raises(PermissionError):
            app._menu_dosen()
        app.logout_pengguna()
        assert app.pengguna_aktif is None

        # Login sebagai Dosen -> ditolak masuk menu Admin & Mahasiswa
        app.login_pengguna("dosen1", "dosen123")
        with pytest.raises(PermissionError):
            app._menu_admin()
        with pytest.raises(PermissionError):
            app._menu_mahasiswa()
        app.logout_pengguna()

        # Login sebagai Admin -> ditolak masuk menu Dosen & Mahasiswa
        app.login_pengguna("admin", "admin123")
        with pytest.raises(PermissionError):
            app._menu_dosen()
        with pytest.raises(PermissionError):
            app._menu_mahasiswa()
        app.logout_pengguna()
    finally:
        AdminService.hapus_mahasiswa(mhs_id)


def test_cli_login_routing_dan_logout(monkeypatch, capsys):
    mhs_id = AdminService.tambah_mahasiswa(
        "auth_cli_mhs", "mhs123", "2026991003", "Mahasiswa CLI Test", "TI", 2025
    )
    try:
        inputs = iter(
            [
                "1",
                "admin",
                "salah",
                "1",
                "admin",
                "admin123",
                "8",
                "1",
                "dosen1",
                "dosen123",
                "7",
                "1",
                "auth_cli_mhs",
                "mhs123",
                "8",
                "2",
            ]
        )
        monkeypatch.setattr("builtins.input", lambda _prompt="": next(inputs))
        monkeypatch.setattr(SIAKAD, "_input_password", staticmethod(lambda _prompt="": next(inputs)))

        app = SIAKAD()
        app.jalankan()

        out = capsys.readouterr().out
        assert "[GAGAL] Username atau password salah." in out
        assert "MENU ADMIN / BAAK" in out
        assert "MENU DOSEN" in out
        assert "MENU MAHASISWA" in out
        assert "Terima kasih telah menggunakan Mini SIAKAD." in out
        assert app.pengguna_aktif is None
    finally:
        AdminService.hapus_mahasiswa(mhs_id)
