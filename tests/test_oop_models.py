"""Pengujian unit untuk arsitektur OOP Mini SIAKAD (Fase 3)."""

import pytest
from models import (
    Pengguna,
    Admin,
    Dosen,
    Mahasiswa,
    MataKuliah,
    KelasKuliah,
    KRS,
    Nilai,
)
from siakad import SIAKAD
from utils.security import hash_password


def test_abstraction_pengguna_tidak_bisa_diinstansiasi():
    with pytest.raises(TypeError):
        Pengguna("user", hash_password("pass"), "Nama", "admin")


def test_inheritance_polymorphism_dan_login_logout(capsys):
    pw_admin = hash_password("admin123")
    pw_dosen = hash_password("dosen123")
    pw_mhs = hash_password("mhs123")

    admin = Admin("admin", pw_admin, "Admin BAAK", user_id=1)
    dosen = Dosen("dosen1", pw_dosen, "Dr. Budi", "0101018501", "TI", user_id=2, dosen_id=1)
    mhs = Mahasiswa("mhs1", pw_mhs, "Andi", "2024010001", "TI", 2024, user_id=3, mahasiswa_id=1)

    for aktor in (admin, dosen, mhs):
        assert isinstance(aktor, Pengguna)
        assert not aktor.is_logged_in

    assert not admin.login("salah")
    assert admin.login("admin123")
    assert admin.is_logged_in

    siakad = SIAKAD()
    siakad.pengguna_aktif = admin
    assert siakad.cek_akses_role(admin, "admin")
    assert not siakad.cek_akses_role(admin, "mahasiswa")

    siakad.tampilkan_menu_aktif()
    out_admin = capsys.readouterr().out
    assert "MENU ADMIN / BAAK" in out_admin

    assert dosen.login("dosen123")
    siakad.pengguna_aktif = dosen
    siakad.tampilkan_menu_aktif()
    out_dosen = capsys.readouterr().out
    assert "MENU DOSEN" in out_dosen
    assert dosen.get_info_profil()["nidn"] == "0101018501"

    assert mhs.login("mhs123")
    siakad.pengguna_aktif = mhs
    siakad.tampilkan_menu_aktif()
    out_mhs = capsys.readouterr().out
    assert "MENU MAHASISWA" in out_mhs
    assert mhs.get_info_profil()["nim"] == "2024010001"

    siakad.logout_pengguna()
    assert not mhs.is_logged_in
    assert siakad.pengguna_aktif is None


def test_mata_kuliah_dan_kelas_kuliah_validasi():
    with pytest.raises(ValueError):
        MataKuliah("IF101", "Algo", 0)

    mk = MataKuliah("if101", "Pemrograman OOP", 3, mata_kuliah_id=1)
    assert mk.kode == "IF101"
    assert mk.sks == 3

    dosen = Dosen("d1", hash_password("123"), "Pak Budi", "0101", "TI", dosen_id=1)
    kelas = KelasKuliah("IF101-A", "Kelas A", mk, dosen, kapasitas=30, kelas_id=1)
    kelas.tambah_jadwal("Senin", "08:00", "10:30", "R.301")

    with pytest.raises(ValueError):
        kelas.tambah_jadwal("Senin", "10:00", "09:00", "R.301")


def test_krs_validasi_duplikat_kapasitas_bentrok_dan_total_sks():
    dosen = Dosen("d1", hash_password("123"), "Pak Budi", "0101", "TI", dosen_id=1)
    mhs = Mahasiswa("m1", hash_password("123"), "Andi", "202401", "TI", 2024, mahasiswa_id=1)

    mk1 = MataKuliah("IF101", "OOP 1", 3, mata_kuliah_id=1)
    mk2 = MataKuliah("IF102", "Basis Data", 4, mata_kuliah_id=2)
    mk3 = MataKuliah("IF103", "Jaringan", 2, mata_kuliah_id=3)

    kelas1 = KelasKuliah("IF101-A", "A", mk1, dosen, kapasitas=2, kelas_id=1)
    kelas1.tambah_jadwal("Senin", "08:00", "10:00", "R.101")

    kelas_bentrok = KelasKuliah("IF102-A", "A", mk2, dosen, kapasitas=20, kelas_id=2)
    kelas_bentrok.tambah_jadwal("Senin", "09:30", "11:30", "R.102")

    kelas_penuh = KelasKuliah("IF103-A", "A", mk3, dosen, kapasitas=1, kelas_id=3)
    kelas_penuh.tambah_jadwal("Selasa", "08:00", "10:00", "R.103")

    kelas_ok = KelasKuliah("IF102-B", "B", mk2, dosen, kapasitas=20, kelas_id=4)
    kelas_ok.tambah_jadwal("Rabu", "08:00", "10:00", "R.104")

    krs = KRS(mahasiswa=mhs)
    krs.tambah_kelas(kelas1, jumlah_peserta_saat_ini=1)
    assert krs.hitung_total_sks() == 3

    # Duplikat kelas
    with pytest.raises(ValueError, match="sudah diambil"):
        krs.tambah_kelas(kelas1, jumlah_peserta_saat_ini=1)

    # Jadwal bentrok
    with pytest.raises(ValueError, match="bentrok"):
        krs.tambah_kelas(kelas_bentrok, jumlah_peserta_saat_ini=0)

    # Kapasitas penuh
    with pytest.raises(ValueError, match="penuh"):
        krs.tambah_kelas(kelas_penuh, jumlah_peserta_saat_ini=1)

    # Kelas valid kedua
    krs.tambah_kelas(kelas_ok, jumlah_peserta_saat_ini=5)
    assert krs.hitung_total_sks() == 7


def test_nilai_perhitungan_konversi_dan_ipk():
    n = Nilai(kehadiran=100, tugas=80, uts=80, uas=90)
    # 0.1*100 + 0.2*80 + 0.3*80 + 0.4*90 = 10 + 16 + 24 + 36 = 86.0
    assert n.hitung_nilai_akhir() == 86.0
    assert n.konversi_nilai_huruf() == "A"
    assert n.bobot_ipk() == 4.0

    assert Nilai.konversi_huruf_dari_angka(85) == "A"
    assert Nilai.konversi_huruf_dari_angka(70) == "B"
    assert Nilai.konversi_huruf_dari_angka(55) == "C"
    assert Nilai.konversi_huruf_dari_angka(40) == "D"
    assert Nilai.konversi_huruf_dari_angka(39.99) == "E"

    with pytest.raises(ValueError):
        Nilai(kehadiran=101, tugas=80, uts=80, uas=80)
    with pytest.raises(ValueError):
        n.uts = -1

    ipk = Nilai.hitung_ipk([("A", 3), ("B", 4)])
    # (4*3 + 3*4) / 7 = 24 / 7 = 3.43
    assert ipk == 3.43
    assert Nilai.hitung_ipk([]) == 0.0


def test_regresi_validasi_nan_bool_jam_dan_hapus_krs():
    with pytest.raises(ValueError):
        Nilai(kehadiran=float("nan"), tugas=80, uts=80, uas=80)
    with pytest.raises(ValueError):
        Nilai(kehadiran=True, tugas=80, uts=80, uas=80)
    with pytest.raises(ValueError):
        Nilai.konversi_huruf_dari_angka(float("nan"))
    assert Nilai.hitung_ipk([("A", 0), ("B", -3), ("A", 3)]) == 4.0

    with pytest.raises(ValueError):
        MataKuliah("IF999", "Uji Bool", True)

    dosen = Dosen("d1", hash_password("123"), "Pak Budi", "0101", "TI", dosen_id=1)
    mk = MataKuliah("IF101", "OOP", 3, mata_kuliah_id=1)
    kelas = KelasKuliah("IF101-A", "A", mk, dosen, kapasitas=20, kelas_id=1)
    with pytest.raises(ValueError, match="Format jam"):
        kelas.tambah_jadwal("Senin", "25:99", "26:00", "R.101")
    with pytest.raises(ValueError, match="Format jam"):
        kelas.tambah_jadwal("Senin", "ab:cd", "10:00", "R.101")

    krs = KRS()
    assert krs.hapus_kelas(None) is False
    assert krs.hapus_kelas("") is False
