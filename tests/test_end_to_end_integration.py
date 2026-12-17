"""Pengujian integrasi end-to-end 12 langkah sistem Mini SIAKAD (Fase 8)."""

from database import Database
from services.admin_service import AdminService
from services.auth_service import AuthService
from services.dosen_service import DosenService
from services.mahasiswa_service import MahasiswaService
from siakad import SIAKAD


def test_integrasi_penuh_cli_dan_persistensi(monkeypatch, capsys):
    """
    Menguji alur integrasi lengkap 12 langkah melalui antarmuka CLI SIAKAD
    dan memverifikasi persistensi data antar sesi aplikasi berbeda.
    """
    # Ambil id data hasil uji di blok finally untuk pembersihan rapi
    created_ids = {}
    try:
        # Sesi 1 (Aplikasi dibuka pertama kali):
        # Admin login -> tambah mahasiswa, dosen, 2 mata kuliah, 2 kelas, 2 jadwal -> logout -> keluar
        inputs_sesi_1 = iter(
            [
                "1", "admin", "admin123",
                # Menu 1: Kelola Mahasiswa -> Tambah
                "1", "2", "e2e_mhs", "mhs_pw", "2026000101", "Rina Saputri", "Informatika", "2025", "0",
                # Menu 2: Kelola Dosen -> Tambah
                "2", "2", "e2e_dsn", "dsn_pw", "8801019001", "Dr. Sari Wijaya", "Informatika", "0",
                # Menu 3: Kelola Mata Kuliah -> Tambah 2 MK
                "3", "2", "E2E101", "Pemrograman Berorientasi Objek", "3",
                "2", "E2E102", "Sistem Basis Data", "3", "0",
            ]
        )
        # Cari ID yang baru dibuat setelah selesai sub-sesi input MK, atau jalankan lewat CLI bertahap:
        # Agar ID dinamis akurat pada DB yang sudah ada, kita jalankan Sesi 1a (master data) lalu Sesi 1b (kelas & jadwal)
        inputs_sesi_1a = iter(list(inputs_sesi_1) + ["8", "2"])
        monkeypatch.setattr("builtins.input", lambda _p="": next(inputs_sesi_1a))
        monkeypatch.setattr(SIAKAD, "_input_password", staticmethod(lambda _p="": next(inputs_sesi_1a)))
        SIAKAD().jalankan()

        mhs_row = [m for m in AdminService.daftar_mahasiswa() if m["nim"] == "2026000101"][0]
        dsn_row = [d for d in AdminService.daftar_dosen() if d["nidn"] == "8801019001"][0]
        mk1_row = [m for m in AdminService.daftar_mata_kuliah() if m["kode_mk"] == "E2E101"][0]
        mk2_row = [m for m in AdminService.daftar_mata_kuliah() if m["kode_mk"] == "E2E102"][0]
        created_ids["mhs_id"] = mhs_row["id"]
        created_ids["dsn_id"] = dsn_row["id"]
        created_ids["mk1_id"] = mk1_row["id"]
        created_ids["mk2_id"] = mk2_row["id"]

        # Sesi 1b: Admin login -> buat 2 kelas & atur 2 jadwal -> logout
        inputs_sesi_1b = iter(
            [
                "1", "admin", "admin123",
                "4",
                "2", str(mk1_row["id"]), str(dsn_row["id"]), "E2E101-A", "Kelas A", "Ganjil", "2026/2027", "30",
                "2", str(mk2_row["id"]), str(dsn_row["id"]), "E2E102-A", "Kelas A", "Ganjil", "2026/2027", "30",
                "0",
                "8", "2",
            ]
        )
        monkeypatch.setattr("builtins.input", lambda _p="": next(inputs_sesi_1b))
        monkeypatch.setattr(SIAKAD, "_input_password", staticmethod(lambda _p="": next(inputs_sesi_1b)))
        SIAKAD().jalankan()

        kls1_row = [k for k in AdminService.daftar_kelas() if k["kode_kelas"] == "E2E101-A"][0]
        kls2_row = [k for k in AdminService.daftar_kelas() if k["kode_kelas"] == "E2E102-A"][0]
        created_ids["kls1_id"] = kls1_row["id"]
        created_ids["kls2_id"] = kls2_row["id"]

        inputs_sesi_1c = iter(
            [
                "1", "admin", "admin123",
                "5",
                "2", str(kls1_row["id"]), "Senin", "08:00", "10:30", "R.101",
                "2", str(kls2_row["id"]), "Selasa", "08:00", "10:30", "R.102",
                "0",
                "8", "2",
            ]
        )
        monkeypatch.setattr("builtins.input", lambda _p="": next(inputs_sesi_1c))
        monkeypatch.setattr(SIAKAD, "_input_password", staticmethod(lambda _p="": next(inputs_sesi_1c)))
        SIAKAD().jalankan()

        jdw_ids = [
            j["id"]
            for j in AdminService.daftar_jadwal()
            if j["kelas_id"] in (kls1_row["id"], kls2_row["id"])
        ]
        created_ids["jdw_ids"] = jdw_ids

        # Sesi 2 (Aplikasi baru): Mahasiswa login -> lihat MK & kelas -> isi KRS 2 kelas -> lihat KRS & jadwal -> logout
        inputs_sesi_2 = iter(
            [
                "1", "e2e_mhs", "mhs_pw",
                "1",  # Profil mahasiswa
                "2",  # Lihat mata kuliah & kelas
                "3",  # Pengisian KRS
                "1", str(kls1_row["id"]),
                "1", str(kls2_row["id"]),
                "0",
                "4",  # Lihat KRS saya (total 6 SKS)
                "5",  # Jadwal perkuliahan
                "8", "2",
            ]
        )
        monkeypatch.setattr("builtins.input", lambda _p="": next(inputs_sesi_2))
        monkeypatch.setattr(SIAKAD, "_input_password", staticmethod(lambda _p="": next(inputs_sesi_2)))
        SIAKAD().jalankan()

        mhs_obj = AuthService.authenticate("e2e_mhs", "mhs_pw")
        krs_items = MahasiswaService.lihat_krs_saya(mhs_obj)["items"]
        krs1_id = [i["krs_id"] for i in krs_items if i["kelas_id"] == kls1_row["id"]][0]
        krs2_id = [i["krs_id"] for i in krs_items if i["kelas_id"] == kls2_row["id"]][0]

        # Sesi 3 (Aplikasi baru): Dosen login -> lihat jadwal -> daftar mahasiswa -> input nilai -> rekap nilai -> logout
        inputs_sesi_3 = iter(
            [
                "1", "e2e_dsn", "dsn_pw",
                "1",  # Profil dosen
                "2",  # Jadwal mengajar
                "3", str(kls1_row["id"]),  # Lihat daftar mahasiswa kelas 1
                "4", str(kls1_row["id"]), str(krs1_id), "100", "90", "85", "90",  # NA=89.5 -> A (4.0)
                "4", str(kls2_row["id"]), str(krs2_id), "80", "75", "70", "65",   # NA=70.0 -> B (3.0)
                "6", "",  # Rekap semua kelas
                "7", "2",
            ]
        )
        monkeypatch.setattr("builtins.input", lambda _p="": next(inputs_sesi_3))
        monkeypatch.setattr(SIAKAD, "_input_password", staticmethod(lambda _p="": next(inputs_sesi_3)))
        SIAKAD().jalankan()

        # Sesi 4 (Aplikasi baru / uji persistensi): Mahasiswa login -> lihat nilai & transkrip IPK -> logout
        inputs_sesi_4 = iter(
            [
                "1", "e2e_mhs", "mhs_pw",
                "6",  # Lihat nilai
                "7",  # Transkrip & IPK -> (4.0*3 + 3.0*3)/6 = 3.50
                "8", "2",
            ]
        )
        monkeypatch.setattr("builtins.input", lambda _p="": next(inputs_sesi_4))
        monkeypatch.setattr(SIAKAD, "_input_password", staticmethod(lambda _p="": next(inputs_sesi_4)))
        SIAKAD().jalankan()

        out = capsys.readouterr().out
        assert "Total SKS Diambil: 6 SKS" in out
        assert "89.50" in out
        assert "70.00" in out
        assert "Indeks Prestasi Kumulatif (IPK) : 3.50" in out

        # Verifikasi persistensi langsung dari DB pada instance layanan baru
        transkrip = MahasiswaService.lihat_transkrip(AuthService.authenticate("e2e_mhs", "mhs_pw"))
        assert transkrip["total_sks"] == 6
        assert transkrip["ipk"] == 3.50
        assert len(DosenService.rekap_nilai_kelas(AuthService.authenticate("e2e_dsn", "dsn_pw"))) == 2
        assert any(r["nim"] == "2026000101" for r in AdminService.laporan_rekap_nilai())
    finally:
        if "mhs_id" in created_ids:
            Database.execute("DELETE FROM krs WHERE mahasiswa_id = %s", (created_ids["mhs_id"],))
        for jid in created_ids.get("jdw_ids", []):
            AdminService.hapus_jadwal(jid)
        for kkey in ("kls2_id", "kls1_id"):
            if kkey in created_ids:
                AdminService.hapus_kelas(created_ids[kkey])
        for mkey in ("mk2_id", "mk1_id"):
            if mkey in created_ids:
                AdminService.hapus_mata_kuliah(created_ids[mkey])
        if "mhs_id" in created_ids:
            AdminService.hapus_mahasiswa(created_ids["mhs_id"])
        if "dsn_id" in created_ids:
            AdminService.hapus_dosen(created_ids["dsn_id"])
