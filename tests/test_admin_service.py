"""Pengujian integrasi fitur Admin (Fase 5) terhadap database mini_siakad."""

import pytest
from services.admin_service import AdminService


def test_crud_mahasiswa_dan_validasi_duplikat():
    mhs_id = AdminService.tambah_mahasiswa(
        username="test_mhs_f5",
        password="pw123",
        nim="2026990001",
        nama="Mahasiswa Uji",
        prodi="Sistem Informasi",
        angkatan=2025,
    )
    try:
        daftar = AdminService.daftar_mahasiswa()
        assert any(m["id"] == mhs_id and m["nim"] == "2026990001" for m in daftar)

        # Duplikat username & NIM harus ditolak
        with pytest.raises(ValueError, match="Username"):
            AdminService.tambah_mahasiswa("test_mhs_f5", "pw", "2026990002", "Lain", "SI", 2025)
        with pytest.raises(ValueError, match="NIM"):
            AdminService.tambah_mahasiswa("test_mhs_f5_2", "pw", "2026990001", "Lain", "SI", 2025)

        AdminService.ubah_mahasiswa(mhs_id, "2026990009", "Mahasiswa Edit", "TI", 2026)
        updated = [m for m in AdminService.daftar_mahasiswa() if m["id"] == mhs_id][0]
        assert updated["nim"] == "2026990009"
        assert updated["nama"] == "Mahasiswa Edit"
    finally:
        AdminService.hapus_mahasiswa(mhs_id)

    assert not any(m["id"] == mhs_id for m in AdminService.daftar_mahasiswa())


def test_crud_dosen_dan_validasi_duplikat():
    dsn_id = AdminService.tambah_dosen(
        username="test_dsn_f5",
        password="pw123",
        nidn="9901018801",
        nama="Dosen Uji, M.T.",
        prodi="Teknik Informatika",
    )
    try:
        assert any(d["id"] == dsn_id and d["nidn"] == "9901018801" for d in AdminService.daftar_dosen())

        with pytest.raises(ValueError, match="NIDN"):
            AdminService.tambah_dosen("test_dsn_f5_2", "pw", "9901018801", "Lain", "TI")

        AdminService.ubah_dosen(dsn_id, "9901018802", "Dosen Edit, Ph.D.", "SI")
        updated = [d for d in AdminService.daftar_dosen() if d["id"] == dsn_id][0]
        assert updated["nidn"] == "9901018802"
        assert updated["prodi"] == "SI"
    finally:
        AdminService.hapus_dosen(dsn_id)


def test_crud_mk_kelas_jadwal_bentrok_dan_laporan():
    dsn_id = AdminService.tambah_dosen("test_dsn_kls", "pw", "9902028801", "Dosen Kelas", "TI")
    mk1_id = AdminService.tambah_mata_kuliah("TST101", "Pemrograman Uji", 3)
    mk2_id = AdminService.tambah_mata_kuliah("TST102", "Basis Data Uji", 3)
    kls1_id = None
    kls2_id = None
    jdw1_id = None
    try:
        with pytest.raises(ValueError, match="Kode mata kuliah"):
            AdminService.tambah_mata_kuliah("TST101", "Duplikat", 2)

        AdminService.ubah_mata_kuliah(mk1_id, "TST101", "Pemrograman Uji Revisi", 4)
        mk_row = [m for m in AdminService.daftar_mata_kuliah() if m["id"] == mk1_id][0]
        assert mk_row["sks"] == 4

        # Format tahun ajaran salah harus ditolak sebelum menyentuh DB
        with pytest.raises(ValueError, match="YYYY/YYYY"):
            AdminService.tambah_kelas("TST999-A", "Kelas A", mk1_id, dsn_id, "Ganjil", "2026-20270", 30)

        kls1_id = AdminService.tambah_kelas("TST101-A", "Kelas A", mk1_id, dsn_id, "Ganjil", "2026/2027", 30)
        kls2_id = AdminService.tambah_kelas("TST102-A", "Kelas A", mk2_id, dsn_id, "Ganjil", "2026/2027", 25)

        jdw1_id = AdminService.tambah_jadwal(kls1_id, "Senin", "08:00", "10:00", "R.301")

        # Bentrok di kelas yang sama
        with pytest.raises(ValueError, match="bentrok"):
            AdminService.tambah_jadwal(kls1_id, "Senin", "09:00", "11:00", "R.302")

        # Bentrok di dosen yang sama (format jam bersih HH:MM-HH:MM)
        with pytest.raises(ValueError, match=r"08:00-10:00"):
            AdminService.tambah_jadwal(kls2_id, "Senin", "09:30", "11:00", "R.305")

        # Jam selesai <= jam mulai
        with pytest.raises(ValueError, match="Jam selesai"):
            AdminService.tambah_jadwal(kls2_id, "Selasa", "10:00", "09:00", "R.305")

        # Laporan & KRS view berjalan tanpa error
        rekap_mhs = AdminService.laporan_rekap_mahasiswa()
        assert rekap_mhs["total"] >= 1
        assert len(AdminService.laporan_rekap_kelas()) >= 2
        assert isinstance(AdminService.laporan_rekap_krs(), list)
        assert isinstance(AdminService.laporan_rekap_nilai(), list)
        assert isinstance(AdminService.lihat_krs_per_kelas(kls1_id), list)
    finally:
        if jdw1_id:
            AdminService.hapus_jadwal(jdw1_id)
        if kls1_id:
            AdminService.hapus_kelas(kls1_id)
        if kls2_id:
            AdminService.hapus_kelas(kls2_id)
        AdminService.hapus_mata_kuliah(mk1_id)
        AdminService.hapus_mata_kuliah(mk2_id)
        AdminService.hapus_dosen(dsn_id)
