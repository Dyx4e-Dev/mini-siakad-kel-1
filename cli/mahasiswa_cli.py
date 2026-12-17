"""Handler menu interaktif CLI berbasis Rich untuk role Mahasiswa."""

from database import DatabaseError
from models.mahasiswa import Mahasiswa
from services.mahasiswa_service import MahasiswaService
from utils.cli_helper import (
    create_table,
    format_jam,
    format_nilai_huruf,
    input_int,
    print_error,
    print_info,
    print_info_panel,
    print_menu,
    print_success,
    print_table,
    print_warning,
    prompt_text,
    refresh_screen,
)


class MahasiswaCLI:
    """Menangani seluruh submenu akademik Mahasiswa."""

    @classmethod
    def tangani_pilihan(cls, mahasiswa: Mahasiswa, pilihan: str) -> bool:
        """Menjalankan aksi menu Mahasiswa. Mengembalikan True untuk lanjut sesi."""
        aksi = {
            "1": cls._profil_mahasiswa,
            "2": cls._lihat_mata_kuliah_dan_kelas,
            "3": cls._pengisian_krs,
            "4": cls._lihat_krs_saya,
            "5": cls._lihat_jadwal_perkuliahan,
            "6": cls._lihat_nilai,
            "7": cls._lihat_transkrip,
        }
        handler = aksi.get(pilihan)
        if handler is None:
            refresh_screen()
            print_warning("Pilihan menu tidak valid.")
            return True

        try:
            handler(mahasiswa)
        except (ValueError, TypeError) as err:
            refresh_screen()
            print_error(str(err), tag="VALIDASI")
        except DatabaseError as err:
            refresh_screen()
            print_error(str(err), tag="ERROR DB")
        return True

    # ----------------------------------------------------------
    # 1. Profil Mahasiswa
    # ----------------------------------------------------------
    @staticmethod
    def _profil_mahasiswa(mahasiswa: Mahasiswa) -> None:
        refresh_screen()
        profil = mahasiswa.get_info_profil()
        print_info_panel(
            title="PROFIL MAHASISWA",
            items=[
                ("NIM", profil["nim"]),
                ("Nama", profil["nama"]),
                ("Program Studi", profil["prodi"]),
                ("Angkatan", str(profil["angkatan"])),
                ("Username", profil["username"]),
            ],
            border_style="green",
        )

    # ----------------------------------------------------------
    # 2. Lihat Mata Kuliah & Kelas Tersedia
    # ----------------------------------------------------------
    @staticmethod
    def _lihat_mata_kuliah_dan_kelas(_mahasiswa: Mahasiswa | None = None) -> list[dict]:
        refresh_screen()
        rows = MahasiswaService.daftar_kelas_tersedia()
        if not rows:
            print_info("Belum ada kelas perkuliahan yang dibuka.")
            return rows

        table = create_table("DAFTAR MATA KULIAH & KELAS TERSEDIA", border_style="green")
        table.add_column("ID", justify="right", style="bold cyan", no_wrap=True)
        table.add_column("Kelas", style="cyan", no_wrap=True)
        table.add_column("Kode MK", style="cyan", no_wrap=True)
        table.add_column("Mata Kuliah", style="white")
        table.add_column("SKS", justify="center", style="bold green", no_wrap=True)
        table.add_column("Dosen", style="white")
        table.add_column("Kuota", justify="center", style="yellow", no_wrap=True)
        table.add_column("Jadwal", style="white")

        for r in rows:
            kuota = f"{r['jumlah_peserta']}/{r['kapasitas']}"
            if r["jadwal"]:
                jadwal_str = "; ".join(
                    f"{j['hari']} {format_jam(j['jam_mulai'])}-{format_jam(j['jam_selesai'])} ({j['ruangan']})"
                    for j in r["jadwal"]
                )
            else:
                jadwal_str = "Belum dijadwalkan"
            table.add_row(
                str(r["id"]),
                r["kode_kelas"],
                r["kode_mk"],
                r["nama_mk"],
                str(r["sks"]),
                r["nama_dosen"],
                kuota,
                jadwal_str,
            )
        print_table(table)
        return rows

    # ----------------------------------------------------------
    # 3. Pengisian KRS
    # ----------------------------------------------------------
    @classmethod
    def _pengisian_krs(cls, mahasiswa: Mahasiswa) -> None:
        refresh_screen()
        while True:
            print_menu(
                title="PENGISIAN KRS",
                options=[
                    ("1", "Ambil Kelas Perkuliahan"),
                    ("2", "Batalkan Kelas dari KRS"),
                    ("0", "Kembali"),
                ],
                border_style="green",
            )
            sub = prompt_text("Pilih (0-2): ").strip()
            if sub == "0":
                refresh_screen()
                break
            try:
                if sub == "1":
                    rows = cls._lihat_mata_kuliah_dan_kelas(mahasiswa)
                    if not rows:
                        continue
                    kelas_id = input_int("Masukkan ID Kelas yang ingin diambil: ")
                    krs_id = MahasiswaService.ambil_krs(mahasiswa, kelas_id)
                    refresh_screen()
                    print_success(f"Kelas berhasil ditambahkan ke KRS Anda (ID KRS: {krs_id}).")
                elif sub == "2":
                    refresh_screen()
                    data = MahasiswaService.lihat_krs_saya(mahasiswa)
                    if not data["items"]:
                        print_info("KRS Anda masih kosong.")
                        continue
                    table = create_table("KRS AKTIF SAAT INI", border_style="yellow")
                    table.add_column("ID KRS", justify="right", style="bold cyan", no_wrap=True)
                    table.add_column("Kelas", style="cyan", no_wrap=True)
                    table.add_column("Mata Kuliah", style="white")
                    table.add_column("SKS", justify="center", style="green", no_wrap=True)
                    for item in data["items"]:
                        table.add_row(
                            str(item["krs_id"]),
                            item["kode_kelas"],
                            item["nama_mk"],
                            str(item["sks"]),
                        )
                    print_table(table)
                    krs_id = input_int("Masukkan ID KRS yang ingin dibatalkan: ")
                    MahasiswaService.batal_krs(mahasiswa, krs_id)
                    refresh_screen()
                    print_success("Pengambilan kelas berhasil dibatalkan.")
                else:
                    refresh_screen()
                    print_warning("Pilihan tidak valid.")
            except (ValueError, DatabaseError) as err:
                refresh_screen()
                print_error(str(err), tag="GAGAL")

    # ----------------------------------------------------------
    # 4. Lihat KRS Saya
    # ----------------------------------------------------------
    @staticmethod
    def _lihat_krs_saya(mahasiswa: Mahasiswa) -> None:
        refresh_screen()
        data = MahasiswaService.lihat_krs_saya(mahasiswa)
        items = data["items"]
        if not items:
            print_info("Anda belum mengambil mata kuliah pada KRS. Total SKS: 0")
            return

        table = create_table("KRS SAYA", border_style="green")
        table.add_column("ID KRS", justify="right", style="bold cyan", no_wrap=True)
        table.add_column("Kelas", style="cyan", no_wrap=True)
        table.add_column("Kode MK", style="cyan", no_wrap=True)
        table.add_column("Mata Kuliah", style="white")
        table.add_column("SKS", justify="center", style="bold green", no_wrap=True)
        table.add_column("Periode", style="yellow", no_wrap=True)
        table.add_column("Dosen", style="white")

        for item in items:
            periode = f"{item['semester']} {item['tahun_ajaran']}"
            table.add_row(
                str(item["krs_id"]),
                item["kode_kelas"],
                item["kode_mk"],
                item["nama_mk"],
                str(item["sks"]),
                periode,
                item["nama_dosen"],
            )
        print_table(table)
        print_info(f"Total SKS Diambil: {data['total_sks']} SKS")

    # ----------------------------------------------------------
    # 5. Jadwal Perkuliahan
    # ----------------------------------------------------------
    @staticmethod
    def _lihat_jadwal_perkuliahan(mahasiswa: Mahasiswa) -> None:
        refresh_screen()
        rows = MahasiswaService.lihat_jadwal_kuliah(mahasiswa)
        if not rows:
            print_info(
                "Belum ada jadwal perkuliahan (pastikan Anda sudah mengisi KRS dan jadwal tersedia)."
            )
            return

        table = create_table("JADWAL PERKULIAHAN SAYA", border_style="green")
        table.add_column("Hari", style="yellow", no_wrap=True)
        table.add_column("Jam", justify="center", style="green", no_wrap=True)
        table.add_column("Ruangan", style="white", no_wrap=True)
        table.add_column("Kelas", style="cyan", no_wrap=True)
        table.add_column("Mata Kuliah", style="white")
        table.add_column("Dosen", style="white")

        for r in rows:
            jam = f"{format_jam(r['jam_mulai'])}-{format_jam(r['jam_selesai'])}"
            table.add_row(
                r["hari"],
                jam,
                r["ruangan"],
                r["kode_kelas"],
                r["nama_mk"],
                r["nama_dosen"],
            )
        print_table(table)

    # ----------------------------------------------------------
    # 6. Lihat Nilai
    # ----------------------------------------------------------
    @staticmethod
    def _lihat_nilai(mahasiswa: Mahasiswa) -> None:
        refresh_screen()
        rows = MahasiswaService.lihat_nilai(mahasiswa)
        if not rows:
            print_info("Anda belum mengambil mata kuliah pada KRS.")
            return

        table = create_table("DAFTAR NILAI MATA KULIAH", border_style="green")
        table.add_column("Kelas", style="cyan", no_wrap=True)
        table.add_column("Mata Kuliah", style="white")
        table.add_column("SKS", justify="center", no_wrap=True)
        table.add_column("K", justify="right", no_wrap=True)
        table.add_column("T", justify="right", no_wrap=True)
        table.add_column("UTS", justify="right", no_wrap=True)
        table.add_column("UAS", justify="right", no_wrap=True)
        table.add_column("NA", justify="right", style="bold white", no_wrap=True)
        table.add_column("Huruf", justify="center", no_wrap=True)

        for r in rows:
            if r["nilai_huruf"] is None:
                table.add_row(
                    r["kode_kelas"],
                    r["nama_mk"],
                    str(r["sks"]),
                    "-",
                    "-",
                    "-",
                    "-",
                    "-",
                    format_nilai_huruf(None),
                )
            else:
                table.add_row(
                    r["kode_kelas"],
                    r["nama_mk"],
                    str(r["sks"]),
                    f"{float(r['kehadiran']):.1f}",
                    f"{float(r['tugas']):.1f}",
                    f"{float(r['uts']):.1f}",
                    f"{float(r['uas']):.1f}",
                    f"{float(r['nilai_akhir']):.2f}",
                    format_nilai_huruf(r["nilai_huruf"]),
                )
        print_table(table)

    # ----------------------------------------------------------
    # 7. Transkrip Nilai & IPK
    # ----------------------------------------------------------
    @staticmethod
    def _lihat_transkrip(mahasiswa: Mahasiswa) -> None:
        refresh_screen()
        transkrip = MahasiswaService.lihat_transkrip(mahasiswa)
        items = transkrip["items"]

        print_info_panel(
            title="TRANSKRIP NILAI AKADEMIK",
            items=[
                ("NIM / Nama", f"{mahasiswa.nim} / {mahasiswa.nama}"),
                ("Program Studi", f"{mahasiswa.prodi} (Angkatan {mahasiswa.angkatan})"),
                ("Total SKS Bernilai", str(transkrip["total_sks"])),
                ("Indeks Prestasi Kumulatif (IPK)", f"{transkrip['ipk']:.2f}"),
            ],
            border_style="green",
        )

        if not items:
            print_info("Belum ada mata kuliah yang memiliki nilai akhir.")
            return

        table = create_table("RINCIAN MATA KULIAH TRANSKRIP", border_style="green")
        table.add_column("Kode MK", style="cyan", no_wrap=True)
        table.add_column("Mata Kuliah", style="white")
        table.add_column("SKS", justify="center", style="bold green", no_wrap=True)
        table.add_column("Nilai Akhir", justify="right", style="white", no_wrap=True)
        table.add_column("Huruf", justify="center", no_wrap=True)

        for r in items:
            table.add_row(
                r["kode_mk"],
                r["nama_mk"],
                str(r["sks"]),
                f"{float(r['nilai_akhir']):.2f}",
                format_nilai_huruf(r["nilai_huruf"]),
            )
        print_table(table)
        print_info(f"Indeks Prestasi Kumulatif (IPK) : {transkrip['ipk']:.2f}")
