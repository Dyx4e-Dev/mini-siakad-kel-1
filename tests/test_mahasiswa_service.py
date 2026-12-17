"""Pengujian integrasi fitur Mahasiswa (Fase 6) terhadap database mini_siakad."""

import pytest
from database import Database
from services.admin_service import AdminService
from services.auth_service import AuthService
from services.mahasiswa_service import MahasiswaService


def test_alur_mahasiswa_krs_kapasitas_bentrok_jadwal_dan_transkrip():
    # Setup entitas akademik sementara via AdminService
    dsn_id = AdminService.tambah_dosen("dsn_mhs_t", "pw", "9903038801", "Dosen Uji Mhs", "TI")
    mhs1_id = AdminService.tambah_mahasiswa("mhs_t1", "pw1", "2026880001", "Mhs Satu", "TI", 2025)
    mhs2_id = AdminService.tambah_mahasiswa("mhs_t2", "pw2", "2026880002", "Mhs Dua", "TI", 2025)
    mk1_id = AdminService.tambah_mata_kuliah("MHS101", "Algoritma Uji", 3)
    mk2_id = AdminService.tambah_mata_kuliah("MHS102", "Struktur Data Uji", 4)
    mk3_id = AdminService.tambah_mata_kuliah("MHS103", "Basis Data Uji", 2)

    kls1_id = AdminService.tambah_kelas("MHS101-A", "A", mk1_id, dsn_id, "Ganjil", "2026/2027", 1)
    kls2_id = AdminService.tambah_kelas("MHS102-A", "A", mk2_id, dsn_id, "Ganjil", "2026/2027", 10)
    kls3_id = AdminService.tambah_kelas("MHS103-A", "A", mk3_id, dsn_id, "Ganjil", "2026/2027", 10)

    jdw1_id = AdminService.tambah_jadwal(kls1_id, "Senin", "08:00", "10:00", "R.101")
    jdw2_id = AdminService.tambah_jadwal(kls2_id, "Selasa", "08:00", "10:00", "R.102")
    # kls3_id dibuat bentrok hari & jam dengan kls1_id (dosen berbeda tidak perlu, pakai hari/jam sama)
    # Catatan: karena dosennya sama, tambah_jadwal dengan dosen sama di jam sama ditolak Admin,
    # jadi kita buat dosen kedua untuk menguji bentrok jadwal dari sisi KRS mahasiswa.
    dsn2_id = AdminService.tambah_dosen("dsn_mhs_t2", "pw", "9903038802", "Dosen Uji Dua", "TI")
    kls_bentrok_id = AdminService.tambah_kelas("MHS103-B", "B", mk3_id, dsn2_id, "Ganjil", "2026/2027", 10)
    jdw_bentrok_id = AdminService.tambah_jadwal(kls_bentrok_id, "Senin", "09:00", "11:00", "R.201")

    try:
        mhs1 = AuthService.authenticate("mhs_t1", "pw1")
        mhs2 = AuthService.authenticate("mhs_t2", "pw2")

        # 1. Lihat daftar kelas tersedia
        kelas_list = MahasiswaService.daftar_kelas_tersedia()
        assert any(k["id"] == kls1_id and len(k["jadwal"]) == 1 for k in kelas_list)

        # 2. Ambil KRS kelas 1 (kapasitas 1) oleh mhs1
        krs1_id = MahasiswaService.ambil_krs(mhs1, kls1_id)
        assert krs1_id > 0

        # 3. Duplikat kelas oleh mhs1 harus ditolak
        with pytest.raises(ValueError, match="sudah diambil"):
            MahasiswaService.ambil_krs(mhs1, kls1_id)

        # 4. Kapasitas kelas 1 penuh -> mhs2 harus ditolak
        with pytest.raises(ValueError, match="penuh"):
            MahasiswaService.ambil_krs(mhs2, kls1_id)

        # 5. Jadwal bentrok pada mhs1 -> kls_bentrok_id harus ditolak
        with pytest.raises(ValueError, match="bentrok"):
            MahasiswaService.ambil_krs(mhs1, kls_bentrok_id)

        # 6. Ambil kelas 2 (Selasa) -> berhasil, total SKS = 3 + 4 = 7
        krs2_id = MahasiswaService.ambil_krs(mhs1, kls2_id)
        krs_saya = MahasiswaService.lihat_krs_saya(mhs1)
        assert len(krs_saya["items"]) == 2
        assert krs_saya["total_sks"] == 7

        # 7. Jadwal kuliah mhs1 berisi 2 slot (Senin & Selasa)
        jadwal_mhs = MahasiswaService.lihat_jadwal_kuliah(mhs1)
        assert [j["hari"] for j in jadwal_mhs] == ["Senin", "Selasa"]

        # 8. Sebelum ada nilai -> transkrip kosong & IPK 0.0
        transkrip_awal = MahasiswaService.lihat_transkrip(mhs1)
        assert transkrip_awal["ipk"] == 0.0

        # 9. Simulasikan 1 MK sudah punya nilai (A -> 4.0) dan 1 MK belum dinilai
        Database.execute(
            """
            INSERT INTO nilai (krs_id, kehadiran, tugas, uts, uas, nilai_akhir, nilai_huruf)
            VALUES (%s, 100, 90, 85, 90, 90.00, 'A')
            """,
            (krs1_id,),
        )
        nilai_list = MahasiswaService.lihat_nilai(mhs1)
        assert len(nilai_list) == 2
        transkrip = MahasiswaService.lihat_transkrip(mhs1)
        assert transkrip["total_sks"] == 3
        assert transkrip["ipk"] == 4.0

        # 10. Batal KRS kelas yang sudah dinilai harus ditolak, kelas yang belum dinilai bisa dibatalkan
        with pytest.raises(ValueError, match="nilai sudah diinput"):
            MahasiswaService.batal_krs(mhs1, krs1_id)

        MahasiswaService.batal_krs(mhs1, krs2_id)
        assert MahasiswaService.lihat_krs_saya(mhs1)["total_sks"] == 3
    finally:
        # Bersihkan seluruh data sementara secara berurutan sesuai FK
        Database.execute("DELETE FROM krs WHERE mahasiswa_id IN (%s, %s)", (mhs1_id, mhs2_id))
        AdminService.hapus_jadwal(jdw_bentrok_id)
        AdminService.hapus_jadwal(jdw2_id)
        AdminService.hapus_jadwal(jdw1_id)
        AdminService.hapus_kelas(kls_bentrok_id)
        AdminService.hapus_kelas(kls3_id)
        AdminService.hapus_kelas(kls2_id)
        AdminService.hapus_kelas(kls1_id)
        AdminService.hapus_mata_kuliah(mk3_id)
        AdminService.hapus_mata_kuliah(mk2_id)
        AdminService.hapus_mata_kuliah(mk1_id)
        AdminService.hapus_mahasiswa(mhs2_id)
        AdminService.hapus_mahasiswa(mhs1_id)
        AdminService.hapus_dosen(dsn2_id)
        AdminService.hapus_dosen(dsn_id)
