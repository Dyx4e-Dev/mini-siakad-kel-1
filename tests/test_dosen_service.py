"""Pengujian integrasi fitur Dosen (Fase 7) terhadap database mini_siakad."""

import pytest
from database import Database
from services.admin_service import AdminService
from services.auth_service import AuthService
from services.dosen_service import DosenService
from services.mahasiswa_service import MahasiswaService


def test_fitur_dosen_penilaian_ubah_nilai_rekap_dan_kepemilikan():
    dsn1_id = AdminService.tambah_dosen("dsn_f7_1", "pw1", "9904048801", "Dosen Satu", "TI")
    dsn2_id = AdminService.tambah_dosen("dsn_f7_2", "pw2", "9904048802", "Dosen Dua", "TI")
    mhs_id = AdminService.tambah_mahasiswa("mhs_f7", "pwm", "2026770001", "Mhs Nilai", "TI", 2025)
    mk_id = AdminService.tambah_mata_kuliah("DSN101", "Pemrograman Lanjut", 3)
    kls_id = AdminService.tambah_kelas("DSN101-A", "A", mk_id, dsn1_id, "Ganjil", "2026/2027", 20)
    jdw_id = AdminService.tambah_jadwal(kls_id, "Rabu", "08:00", "10:30", "Lab 1")

    try:
        dsn1 = AuthService.authenticate("dsn_f7_1", "pw1")
        dsn2 = AuthService.authenticate("dsn_f7_2", "pw2")
        mhs = AuthService.authenticate("mhs_f7", "pwm")

        krs_id = MahasiswaService.ambil_krs(mhs, kls_id)

        # 1. Jadwal mengajar dosen 1 memuat kelas DSN101-A, dosen 2 kosong
        jadwal1 = DosenService.lihat_jadwal_mengajar(dsn1)
        assert len(jadwal1) == 1 and jadwal1[0]["kode_kelas"] == "DSN101-A"
        assert DosenService.lihat_jadwal_mengajar(dsn2) == []

        # 2. Dosen 2 dilarang melihat daftar mahasiswa atau menilai kelas dosen 1
        with pytest.raises(PermissionError):
            DosenService.daftar_mahasiswa_kelas(dsn2, kls_id)
        with pytest.raises(PermissionError):
            DosenService.input_nilai(dsn2, krs_id, 90, 90, 90, 90)

        # 3. Daftar mahasiswa di kelas dosen 1
        mhs_list = DosenService.daftar_mahasiswa_kelas(dsn1, kls_id)
        assert len(mhs_list) == 1 and mhs_list[0]["nim"] == "2026770001"

        # 4. Validasi rentang nilai 0-100
        with pytest.raises(ValueError, match="0-100"):
            DosenService.input_nilai(dsn1, krs_id, 105, 80, 80, 80)

        # 5. Input nilai awal (0.1*80 + 0.2*75 + 0.3*70 + 0.4*65 = 8 + 15 + 21 + 26 = 70.0 -> B)
        nilai_awal = DosenService.input_nilai(dsn1, krs_id, 80, 75, 70, 65)
        assert nilai_awal.hitung_nilai_akhir() == 70.0
        assert nilai_awal.konversi_nilai_huruf() == "B"

        # Input ulang pada KRS yang sudah bernilai harus diarahkan ke ubah_nilai
        with pytest.raises(ValueError, match="Ubah Nilai"):
            DosenService.input_nilai(dsn1, krs_id, 90, 90, 90, 90)

        # 6. Ubah nilai (0.1*100 + 0.2*90 + 0.3*85 + 0.4*90 = 10 + 18 + 25.5 + 36 = 89.5 -> A)
        nilai_baru = DosenService.ubah_nilai(dsn1, krs_id, 100, 90, 85, 90)
        assert nilai_baru.hitung_nilai_akhir() == 89.5
        assert nilai_baru.konversi_nilai_huruf() == "A"

        # 7. Rekap nilai oleh dosen 1
        rekap = DosenService.rekap_nilai_kelas(dsn1, kls_id)
        assert len(rekap) == 1
        assert float(rekap[0]["nilai_akhir"]) == 89.5
        assert rekap[0]["nilai_huruf"] == "A"

        # 8. Terintegrasi langsung ke MahasiswaService (lihat nilai & IPK)
        transkrip = MahasiswaService.lihat_transkrip(mhs)
        assert transkrip["ipk"] == 4.0
    finally:
        Database.execute("DELETE FROM krs WHERE mahasiswa_id = %s", (mhs_id,))
        AdminService.hapus_jadwal(jdw_id)
        AdminService.hapus_kelas(kls_id)
        AdminService.hapus_mata_kuliah(mk_id)
        AdminService.hapus_mahasiswa(mhs_id)
        AdminService.hapus_dosen(dsn2_id)
        AdminService.hapus_dosen(dsn1_id)
