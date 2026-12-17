"""Handler menu interaktif CLI berbasis Rich untuk role Admin / BAAK."""

from database import DatabaseError
from services.admin_service import AdminService, HARI_VALID, SEMESTER_VALID
from utils.cli_helper import (
    create_table,
    format_jam,
    input_int,
    input_optional_int,
    print_error,
    print_header,
    print_info,
    print_menu,
    print_success,
    print_table,
    print_warning,
    prompt_text,
    refresh_screen,
)


class AdminCLI:
    """Menangani seluruh submenu operasional Admin/BAAK."""

    @classmethod
    def tangani_pilihan(cls, pilihan: str) -> bool:
        """Menjalankan aksi sesuai pilihan menu Admin."""
        aksi = {
            "1": cls._kelola_mahasiswa,
            "2": cls._kelola_dosen,
            "3": cls._kelola_mata_kuliah,
            "4": cls._kelola_kelas,
            "5": cls._kelola_jadwal,
            "6": cls._lihat_krs_mahasiswa,
            "7": cls._laporan_akademik,
        }
        handler = aksi.get(pilihan)
        if handler is None:
            refresh_screen()
            print_warning("Pilihan menu tidak valid.")
            return True

        try:
            handler()
        except (ValueError, TypeError) as err:
            refresh_screen()
            print_error(str(err), tag="VALIDASI")
        except DatabaseError as err:
            refresh_screen()
            print_error(str(err), tag="ERROR DB")
        return True

    # ----------------------------------------------------------
    # 1. Kelola Data Mahasiswa
    # ----------------------------------------------------------
    @staticmethod
    def _tampilkan_mahasiswa() -> list[dict]:
        rows = AdminService.daftar_mahasiswa()
        if not rows:
            print_info("Belum ada data mahasiswa.")
            return rows

        table = create_table("DAFTAR MAHASISWA")
        table.add_column("ID", justify="right", style="bold cyan", no_wrap=True)
        table.add_column("NIM", style="cyan", no_wrap=True)
        table.add_column("Nama", style="white")
        table.add_column("Program Studi", style="white")
        table.add_column("Angkatan", justify="center", no_wrap=True)
        table.add_column("Username", style="green")
        for r in rows:
            table.add_row(
                str(r["id"]),
                r["nim"],
                r["nama"],
                r["prodi"],
                str(r["angkatan"]),
                r["username"],
            )
        print_table(table)
        return rows

    @classmethod
    def _kelola_mahasiswa(cls) -> None:
        refresh_screen()
        while True:
            print_menu(
                title="KELOLA DATA MAHASISWA",
                options=[
                    ("1", "Tampilkan Mahasiswa"),
                    ("2", "Tambah Mahasiswa"),
                    ("3", "Ubah Data Mahasiswa"),
                    ("4", "Hapus Mahasiswa"),
                    ("0", "Kembali"),
                ],
                border_style="blue",
            )
            sub = prompt_text("Pilih (0-4): ").strip()
            if sub == "0":
                refresh_screen()
                break
            try:
                if sub == "1":
                    refresh_screen()
                    cls._tampilkan_mahasiswa()
                elif sub == "2":
                    refresh_screen()
                    print_header("TAMBAH DATA MAHASISWA", border_style="blue")
                    username = prompt_text("Username akun: ")
                    password = prompt_text("Password akun: ")
                    nim = prompt_text("NIM: ")
                    nama = prompt_text("Nama lengkap: ")
                    prodi = prompt_text("Program Studi: ")
                    angkatan = input_int("Angkatan (misal 2024): ")
                    mhs_id = AdminService.tambah_mahasiswa(
                        username, password, nim, nama, prodi, angkatan
                    )
                    refresh_screen()
                    print_success(f"Mahasiswa berhasil ditambahkan (ID: {mhs_id}).")
                elif sub == "3":
                    refresh_screen()
                    if not cls._tampilkan_mahasiswa():
                        continue
                    mhs_id = input_int("ID Mahasiswa yang diubah: ")
                    nim = prompt_text("NIM baru: ")
                    nama = prompt_text("Nama baru: ")
                    prodi = prompt_text("Prodi baru: ")
                    angkatan = input_int("Angkatan baru: ")
                    AdminService.ubah_mahasiswa(mhs_id, nim, nama, prodi, angkatan)
                    refresh_screen()
                    print_success("Data mahasiswa berhasil diperbarui.")
                elif sub == "4":
                    refresh_screen()
                    if not cls._tampilkan_mahasiswa():
                        continue
                    mhs_id = input_int("ID Mahasiswa yang dihapus: ")
                    AdminService.hapus_mahasiswa(mhs_id)
                    refresh_screen()
                    print_success("Mahasiswa berhasil dihapus.")
                else:
                    refresh_screen()
                    print_warning("Pilihan tidak valid.")
            except (ValueError, DatabaseError) as err:
                refresh_screen()
                print_error(str(err), tag="GAGAL")

    # ----------------------------------------------------------
    # 2. Kelola Data Dosen
    # ----------------------------------------------------------
    @staticmethod
    def _tampilkan_dosen() -> list[dict]:
        rows = AdminService.daftar_dosen()
        if not rows:
            print_info("Belum ada data dosen.")
            return rows

        table = create_table("DAFTAR DOSEN")
        table.add_column("ID", justify="right", style="bold cyan", no_wrap=True)
        table.add_column("NIDN", style="cyan", no_wrap=True)
        table.add_column("Nama", style="white")
        table.add_column("Program Studi", style="white")
        table.add_column("Username", style="green")
        for r in rows:
            table.add_row(
                str(r["id"]),
                r["nidn"],
                r["nama"],
                r["prodi"],
                r["username"],
            )
        print_table(table)
        return rows

    @classmethod
    def _kelola_dosen(cls) -> None:
        refresh_screen()
        while True:
            print_menu(
                title="KELOLA DATA DOSEN",
                options=[
                    ("1", "Tampilkan Dosen"),
                    ("2", "Tambah Dosen"),
                    ("3", "Ubah Data Dosen"),
                    ("4", "Hapus Dosen"),
                    ("0", "Kembali"),
                ],
                border_style="blue",
            )
            sub = prompt_text("Pilih (0-4): ").strip()
            if sub == "0":
                refresh_screen()
                break
            try:
                if sub == "1":
                    refresh_screen()
                    cls._tampilkan_dosen()
                elif sub == "2":
                    refresh_screen()
                    print_header("TAMBAH DATA DOSEN", border_style="blue")
                    username = prompt_text("Username akun: ")
                    password = prompt_text("Password akun: ")
                    nidn = prompt_text("NIDN: ")
                    nama = prompt_text("Nama lengkap & gelar: ")
                    prodi = prompt_text("Program Studi: ")
                    dsn_id = AdminService.tambah_dosen(username, password, nidn, nama, prodi)
                    refresh_screen()
                    print_success(f"Dosen berhasil ditambahkan (ID: {dsn_id}).")
                elif sub == "3":
                    refresh_screen()
                    if not cls._tampilkan_dosen():
                        continue
                    dsn_id = input_int("ID Dosen yang diubah: ")
                    nidn = prompt_text("NIDN baru: ")
                    nama = prompt_text("Nama baru: ")
                    prodi = prompt_text("Prodi baru: ")
                    AdminService.ubah_dosen(dsn_id, nidn, nama, prodi)
                    refresh_screen()
                    print_success("Data dosen berhasil diperbarui.")
                elif sub == "4":
                    refresh_screen()
                    if not cls._tampilkan_dosen():
                        continue
                    dsn_id = input_int("ID Dosen yang dihapus: ")
                    AdminService.hapus_dosen(dsn_id)
                    refresh_screen()
                    print_success("Dosen berhasil dihapus.")
                else:
                    refresh_screen()
                    print_warning("Pilihan tidak valid.")
            except (ValueError, DatabaseError) as err:
                refresh_screen()
                print_error(str(err), tag="GAGAL")

    # ----------------------------------------------------------
    # 3. Kelola Mata Kuliah
    # ----------------------------------------------------------
    @staticmethod
    def _tampilkan_mata_kuliah() -> list[dict]:
        rows = AdminService.daftar_mata_kuliah()
        if not rows:
            print_info("Belum ada data mata kuliah.")
            return rows

        table = create_table("DAFTAR MATA KULIAH")
        table.add_column("ID", justify="right", style="bold cyan", no_wrap=True)
        table.add_column("Kode MK", style="cyan", no_wrap=True)
        table.add_column("Nama Mata Kuliah", style="white")
        table.add_column("SKS", justify="center", style="bold green", no_wrap=True)
        for r in rows:
            table.add_row(str(r["id"]), r["kode_mk"], r["nama_mk"], str(r["sks"]))
        print_table(table)
        return rows

    @classmethod
    def _kelola_mata_kuliah(cls) -> None:
        refresh_screen()
        while True:
            print_menu(
                title="KELOLA MATA KULIAH",
                options=[
                    ("1", "Tampilkan Mata Kuliah"),
                    ("2", "Tambah Mata Kuliah"),
                    ("3", "Ubah Mata Kuliah"),
                    ("4", "Hapus Mata Kuliah"),
                    ("0", "Kembali"),
                ],
                border_style="blue",
            )
            sub = prompt_text("Pilih (0-4): ").strip()
            if sub == "0":
                refresh_screen()
                break
            try:
                if sub == "1":
                    refresh_screen()
                    cls._tampilkan_mata_kuliah()
                elif sub == "2":
                    refresh_screen()
                    print_header("TAMBAH MATA KULIAH", border_style="blue")
                    kode = prompt_text("Kode MK: ")
                    nama = prompt_text("Nama MK: ")
                    sks = input_int("SKS: ")
                    mk_id = AdminService.tambah_mata_kuliah(kode, nama, sks)
                    refresh_screen()
                    print_success(f"Mata kuliah berhasil ditambahkan (ID: {mk_id}).")
                elif sub == "3":
                    refresh_screen()
                    if not cls._tampilkan_mata_kuliah():
                        continue
                    mk_id = input_int("ID Mata Kuliah yang diubah: ")
                    kode = prompt_text("Kode MK baru: ")
                    nama = prompt_text("Nama MK baru: ")
                    sks = input_int("SKS baru: ")
                    AdminService.ubah_mata_kuliah(mk_id, kode, nama, sks)
                    refresh_screen()
                    print_success("Mata kuliah berhasil diperbarui.")
                elif sub == "4":
                    refresh_screen()
                    if not cls._tampilkan_mata_kuliah():
                        continue
                    mk_id = input_int("ID Mata Kuliah yang dihapus: ")
                    AdminService.hapus_mata_kuliah(mk_id)
                    refresh_screen()
                    print_success("Mata kuliah berhasil dihapus.")
                else:
                    refresh_screen()
                    print_warning("Pilihan tidak valid.")
            except (ValueError, DatabaseError) as err:
                refresh_screen()
                print_error(str(err), tag="GAGAL")

    # ----------------------------------------------------------
    # 4. Kelola Kelas Perkuliahan
    # ----------------------------------------------------------
    @staticmethod
    def _tampilkan_kelas() -> list[dict]:
        rows = AdminService.daftar_kelas()
        if not rows:
            print_info("Belum ada kelas perkuliahan.")
            return rows

        table = create_table("DAFTAR KELAS PERKULIAHAN")
        table.add_column("ID", justify="right", style="bold cyan", no_wrap=True)
        table.add_column("Kode", style="cyan", no_wrap=True)
        table.add_column("Mata Kuliah", style="white")
        table.add_column("Dosen Pengampu", style="white")
        table.add_column("Periode", style="yellow", no_wrap=True)
        table.add_column("Kuota", justify="center", style="bold green", no_wrap=True)
        for r in rows:
            periode = f"{r['semester']} {r['tahun_ajaran']}"
            kuota = f"{r['jumlah_peserta']}/{r['kapasitas']}"
            table.add_row(
                str(r["id"]),
                r["kode_kelas"],
                r["nama_mk"],
                r["nama_dosen"],
                periode,
                kuota,
            )
        print_table(table)
        return rows

    @classmethod
    def _kelola_kelas(cls) -> None:
        refresh_screen()
        while True:
            print_menu(
                title="KELOLA KELAS PERKULIAHAN",
                options=[
                    ("1", "Tampilkan Kelas"),
                    ("2", "Tambah Kelas"),
                    ("3", "Ubah Kelas"),
                    ("4", "Hapus Kelas"),
                    ("0", "Kembali"),
                ],
                border_style="blue",
            )
            sub = prompt_text("Pilih (0-4): ").strip()
            if sub == "0":
                refresh_screen()
                break
            try:
                if sub == "1":
                    refresh_screen()
                    cls._tampilkan_kelas()
                elif sub == "2":
                    refresh_screen()
                    print_header("TAMBAH KELAS PERKULIAHAN", border_style="blue")
                    if not cls._tampilkan_mata_kuliah():
                        continue
                    mk_id = input_int("Pilih ID Mata Kuliah: ")
                    if not cls._tampilkan_dosen():
                        continue
                    dsn_id = input_int("Pilih ID Dosen Pengampu: ")
                    kode_kelas = prompt_text("Kode Kelas (misal IF101-A): ")
                    nama_kelas = prompt_text("Nama Kelas (misal Kelas A): ")
                    semester = prompt_text(f"Semester ({'/'.join(SEMESTER_VALID)}): ")
                    tahun_ajaran = prompt_text("Tahun Ajaran (misal 2026/2027): ")
                    kapasitas = input_int("Kapasitas Kelas: ")
                    kls_id = AdminService.tambah_kelas(
                        kode_kelas, nama_kelas, mk_id, dsn_id, semester, tahun_ajaran, kapasitas
                    )
                    refresh_screen()
                    print_success(f"Kelas perkuliahan berhasil dibuat (ID: {kls_id}).")
                elif sub == "3":
                    refresh_screen()
                    if not cls._tampilkan_kelas():
                        continue
                    kls_id = input_int("ID Kelas yang diubah: ")
                    if not cls._tampilkan_dosen():
                        continue
                    dsn_id = input_int("ID Dosen Pengampu baru: ")
                    nama_kelas = prompt_text("Nama Kelas baru: ")
                    kapasitas = input_int("Kapasitas baru: ")
                    AdminService.ubah_kelas(kls_id, dsn_id, nama_kelas, kapasitas)
                    refresh_screen()
                    print_success("Kelas perkuliahan berhasil diperbarui.")
                elif sub == "4":
                    refresh_screen()
                    if not cls._tampilkan_kelas():
                        continue
                    kls_id = input_int("ID Kelas yang dihapus: ")
                    AdminService.hapus_kelas(kls_id)
                    refresh_screen()
                    print_success("Kelas perkuliahan berhasil dihapus.")
                else:
                    refresh_screen()
                    print_warning("Pilihan tidak valid.")
            except (ValueError, DatabaseError) as err:
                refresh_screen()
                print_error(str(err), tag="GAGAL")

    # ----------------------------------------------------------
    # 5. Kelola Jadwal Perkuliahan
    # ----------------------------------------------------------
    @staticmethod
    def _tampilkan_jadwal() -> list[dict]:
        rows = AdminService.daftar_jadwal()
        if not rows:
            print_info("Belum ada jadwal perkuliahan.")
            return rows

        table = create_table("DAFTAR JADWAL PERKULIAHAN")
        table.add_column("ID", justify="right", style="bold cyan", no_wrap=True)
        table.add_column("Kelas", style="cyan", no_wrap=True)
        table.add_column("Mata Kuliah", style="white")
        table.add_column("Hari", style="yellow", no_wrap=True)
        table.add_column("Jam", justify="center", style="green", no_wrap=True)
        table.add_column("Ruangan", style="white", no_wrap=True)
        table.add_column("Dosen", style="white")
        for r in rows:
            jam = f"{format_jam(r['jam_mulai'])}-{format_jam(r['jam_selesai'])}"
            table.add_row(
                str(r["id"]),
                r["kode_kelas"],
                r["nama_mk"],
                r["hari"],
                jam,
                r["ruangan"],
                r["nama_dosen"],
            )
        print_table(table)
        return rows

    @classmethod
    def _kelola_jadwal(cls) -> None:
        refresh_screen()
        while True:
            print_menu(
                title="KELOLA JADWAL PERKULIAHAN",
                options=[
                    ("1", "Tampilkan Jadwal"),
                    ("2", "Tambah Jadwal Kelas"),
                    ("3", "Hapus Jadwal"),
                    ("0", "Kembali"),
                ],
                border_style="blue",
            )
            sub = prompt_text("Pilih (0-3): ").strip()
            if sub == "0":
                refresh_screen()
                break
            try:
                if sub == "1":
                    refresh_screen()
                    cls._tampilkan_jadwal()
                elif sub == "2":
                    refresh_screen()
                    print_header("TAMBAH JADWAL PERKULIAHAN", border_style="blue")
                    if not cls._tampilkan_kelas():
                        continue
                    kls_id = input_int("Pilih ID Kelas: ")
                    hari = prompt_text(f"Hari ({'/'.join(HARI_VALID)}): ")
                    jam_mulai = prompt_text("Jam Mulai (HH:MM): ")
                    jam_selesai = prompt_text("Jam Selesai (HH:MM): ")
                    ruangan = prompt_text("Ruangan: ")
                    jdw_id = AdminService.tambah_jadwal(
                        kls_id, hari, jam_mulai, jam_selesai, ruangan
                    )
                    refresh_screen()
                    print_success(f"Jadwal perkuliahan berhasil ditambahkan (ID: {jdw_id}).")
                elif sub == "3":
                    refresh_screen()
                    if not cls._tampilkan_jadwal():
                        continue
                    jdw_id = input_int("ID Jadwal yang dihapus: ")
                    AdminService.hapus_jadwal(jdw_id)
                    refresh_screen()
                    print_success("Jadwal berhasil dihapus.")
                else:
                    refresh_screen()
                    print_warning("Pilihan tidak valid.")
            except (ValueError, DatabaseError) as err:
                refresh_screen()
                print_error(str(err), tag="GAGAL")

    # ----------------------------------------------------------
    # 6. Lihat Data KRS Mahasiswa
    # ----------------------------------------------------------
    @classmethod
    def _lihat_krs_mahasiswa(cls) -> None:
        refresh_screen()
        cls._tampilkan_kelas()
        kelas_id = input_optional_int("Filter ID Kelas (kosongkan untuk tampilkan semua): ")
        rows = AdminService.lihat_krs_per_kelas(kelas_id)
        refresh_screen()
        if not rows:
            print_info("Belum ada mahasiswa yang mengambil KRS pada filter ini.")
            return

        table = create_table("DATA KRS MAHASISWA")
        table.add_column("Kelas", style="cyan", no_wrap=True)
        table.add_column("Mata Kuliah", style="white")
        table.add_column("SKS", justify="center", style="green", no_wrap=True)
        table.add_column("NIM", style="cyan", no_wrap=True)
        table.add_column("Mahasiswa", style="white")
        table.add_column("Dosen", style="white")
        for r in rows:
            table.add_row(
                r["kode_kelas"],
                r["nama_mk"],
                str(r["sks"]),
                r["nim"],
                r["nama_mahasiswa"],
                r["nama_dosen"],
            )
        print_table(table)

    # ----------------------------------------------------------
    # 7. Laporan Akademik
    # ----------------------------------------------------------
    @staticmethod
    def _laporan_akademik() -> None:
        refresh_screen()
        print_header("LAPORAN AKADEMIK", "Ringkasan Data Sistem Mini SIAKAD", border_style="blue")

        rekap_mhs = AdminService.laporan_rekap_mahasiswa()
        t_mhs = create_table(f"1. Rekap Mahasiswa (Total: {rekap_mhs['total']})")
        t_mhs.add_column("Program Studi", style="white")
        t_mhs.add_column("Angkatan", justify="center", style="cyan", no_wrap=True)
        t_mhs.add_column("Jumlah", justify="right", style="bold green", no_wrap=True)
        if rekap_mhs["rincian"]:
            for item in rekap_mhs["rincian"]:
                t_mhs.add_row(item["prodi"], str(item["angkatan"]), str(item["jumlah"]))
        else:
            t_mhs.add_row("Belum ada data", "-", "0")
        print_table(t_mhs)

        rekap_kls = AdminService.laporan_rekap_kelas()
        t_kls = create_table(f"2. Rekap Kelas Perkuliahan (Total: {len(rekap_kls)})")
        t_kls.add_column("Kode Kelas", style="cyan", no_wrap=True)
        t_kls.add_column("Mata Kuliah", style="white")
        t_kls.add_column("Dosen Pengampu", style="white")
        t_kls.add_column("Peserta", justify="center", style="bold green", no_wrap=True)
        if rekap_kls:
            for k in rekap_kls:
                t_kls.add_row(
                    k["kode_kelas"],
                    k["nama_mk"],
                    k["nama_dosen"],
                    f"{k['jumlah_peserta']}/{k['kapasitas']}",
                )
        else:
            t_kls.add_row("-", "Belum ada kelas", "-", "0/0")
        print_table(t_kls)

        rekap_krs = AdminService.laporan_rekap_krs()
        t_krs = create_table("3. Rekap KRS Mahasiswa")
        t_krs.add_column("NIM", style="cyan", no_wrap=True)
        t_krs.add_column("Nama Mahasiswa", style="white")
        t_krs.add_column("Jumlah Kelas", justify="center", style="white", no_wrap=True)
        t_krs.add_column("Total SKS", justify="center", style="bold green", no_wrap=True)
        if rekap_krs:
            for r in rekap_krs:
                t_krs.add_row(
                    r["nim"],
                    r["nama"],
                    str(r["jumlah_kelas"]),
                    f"{r['total_sks']} SKS",
                )
        else:
            t_krs.add_row("-", "Belum ada data", "0", "0 SKS")
        print_table(t_krs)

        rekap_nilai = AdminService.laporan_rekap_nilai()
        t_nilai = create_table(f"4. Rekap Nilai (Total entri: {len(rekap_nilai)})")
        t_nilai.add_column("Kelas", style="cyan", no_wrap=True)
        t_nilai.add_column("NIM", style="cyan", no_wrap=True)
        t_nilai.add_column("Mahasiswa", style="white")
        t_nilai.add_column("Nilai Akhir", justify="right", style="white", no_wrap=True)
        t_nilai.add_column("Huruf", justify="center", style="bold green", no_wrap=True)
        if rekap_nilai:
            for n in rekap_nilai:
                t_nilai.add_row(
                    n["kode_kelas"],
                    n["nim"],
                    n["nama_mahasiswa"],
                    f"{float(n['nilai_akhir']):.2f}",
                    n["nilai_huruf"] or "-",
                )
        else:
            t_nilai.add_row("-", "-", "Belum ada nilai", "-", "-")
        print_table(t_nilai)
