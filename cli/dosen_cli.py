"""Handler menu interaktif CLI berbasis Rich untuk role Dosen."""

from database import DatabaseError
from models.dosen import Dosen
from services.dosen_service import DosenService
from utils.cli_helper import (
    create_table,
    format_jam,
    format_nilai_huruf,
    input_float,
    input_int,
    input_optional_int,
    print_error,
    print_info,
    print_info_panel,
    print_success,
    print_table,
    print_warning,
    refresh_screen,
)


class DosenCLI:
    """Menangani seluruh submenu operasional Dosen."""

    @classmethod
    def tangani_pilihan(cls, dosen: Dosen, pilihan: str) -> bool:
        """Menjalankan aksi menu Dosen. Mengembalikan True untuk lanjut sesi."""
        aksi = {
            "1": cls._profil_dosen,
            "2": cls._lihat_jadwal_mengajar,
            "3": cls._lihat_daftar_mahasiswa,
            "4": cls._input_nilai_mahasiswa,
            "5": cls._ubah_nilai_mahasiswa,
            "6": cls._rekap_nilai_perkuliahan,
        }
        handler = aksi.get(pilihan)
        if handler is None:
            refresh_screen()
            print_warning("Pilihan menu tidak valid.")
            return True

        try:
            handler(dosen)
        except (ValueError, TypeError, PermissionError) as err:
            refresh_screen()
            print_error(str(err), tag="GAGAL")
        except DatabaseError as err:
            refresh_screen()
            print_error(str(err), tag="ERROR DB")
        return True

    # ----------------------------------------------------------
    # 1. Profil Dosen
    # ----------------------------------------------------------
    @staticmethod
    def _profil_dosen(dosen: Dosen) -> None:
        refresh_screen()
        profil = dosen.get_info_profil()
        print_info_panel(
            title="PROFIL DOSEN",
            items=[
                ("NIDN", profil["nidn"]),
                ("Nama", profil["nama"]),
                ("Program Studi", profil["prodi"]),
                ("Username", profil["username"]),
            ],
            border_style="cyan",
        )

    # ----------------------------------------------------------
    # 2. Lihat Jadwal Mengajar
    # ----------------------------------------------------------
    @staticmethod
    def _lihat_jadwal_mengajar(dosen: Dosen) -> None:
        refresh_screen()
        rows = DosenService.lihat_jadwal_mengajar(dosen)
        if not rows:
            print_info("Anda belum memiliki kelas perkuliahan yang diampu.")
            return

        table = create_table("JADWAL MENGAJAR DOSEN", border_style="cyan")
        table.add_column("ID Kls", justify="right", style="bold cyan", no_wrap=True)
        table.add_column("Kelas", style="cyan", no_wrap=True)
        table.add_column("Mata Kuliah", style="white")
        table.add_column("SKS", justify="center", style="bold green", no_wrap=True)
        table.add_column("Periode", style="yellow", no_wrap=True)
        table.add_column("Hari", style="yellow", no_wrap=True)
        table.add_column("Jam", justify="center", style="green", no_wrap=True)
        table.add_column("Ruangan", style="white", no_wrap=True)

        for r in rows:
            periode = f"{r['semester']} {r['tahun_ajaran']}"
            hari = r["hari"] or "-"
            jam = (
                f"{format_jam(r['jam_mulai'])}-{format_jam(r['jam_selesai'])}"
                if r["jam_mulai"] is not None
                else "Belum diatur"
            )
            ruang = r["ruangan"] or "-"
            table.add_row(
                str(r["kelas_id"]),
                r["kode_kelas"],
                r["nama_mk"],
                str(r["sks"]),
                periode,
                hari,
                jam,
                ruang,
            )
        print_table(table)

    @staticmethod
    def _tampilkan_kelas_diampu(dosen: Dosen) -> list[dict]:
        rows = DosenService.daftar_kelas_diampu(dosen)
        if not rows:
            print_info("Belum ada kelas yang diampu.")
            return rows

        table = create_table("KELAS YANG DIAMPU", border_style="cyan")
        table.add_column("ID", justify="right", style="bold cyan", no_wrap=True)
        table.add_column("Kode", style="cyan", no_wrap=True)
        table.add_column("Mata Kuliah", style="white")
        table.add_column("Periode", style="yellow", no_wrap=True)
        table.add_column("Peserta", justify="center", style="bold green", no_wrap=True)

        for r in rows:
            periode = f"{r['semester']} {r['tahun_ajaran']}"
            table.add_row(
                str(r["id"]),
                r["kode_kelas"],
                r["nama_mk"],
                periode,
                f"{r['jumlah_peserta']}/{r['kapasitas']}",
            )
        print_table(table)
        return rows

    # ----------------------------------------------------------
    # 3. Lihat Daftar Mahasiswa
    # ----------------------------------------------------------
    @classmethod
    def _lihat_daftar_mahasiswa(cls, dosen: Dosen) -> list[dict]:
        refresh_screen()
        kelas_rows = cls._tampilkan_kelas_diampu(dosen)
        if not kelas_rows:
            return []
        kelas_id = input_int("Pilih ID Kelas: ")
        rows = DosenService.daftar_mahasiswa_kelas(dosen, kelas_id)
        refresh_screen()
        if not rows:
            print_info("Belum ada mahasiswa yang mengambil kelas ini.")
            return rows

        table = create_table("DAFTAR MAHASISWA TERDAFTAR", border_style="cyan")
        table.add_column("ID KRS", justify="right", style="bold cyan", no_wrap=True)
        table.add_column("NIM", style="cyan", no_wrap=True)
        table.add_column("Nama Mahasiswa", style="white")
        table.add_column("Program Studi", style="white")
        table.add_column("NA", justify="right", style="bold white", no_wrap=True)
        table.add_column("Huruf", justify="center", no_wrap=True)

        for r in rows:
            na = f"{float(r['nilai_akhir']):.2f}" if r["nilai_huruf"] else "-"
            table.add_row(
                str(r["krs_id"]),
                r["nim"],
                r["nama"],
                r["prodi"],
                na,
                format_nilai_huruf(r["nilai_huruf"]),
            )
        print_table(table)
        return rows

    @staticmethod
    def _input_komponen_nilai(suffix: str = "") -> tuple[float, float, float, float]:
        label_suffix = f" {suffix}" if suffix else ""
        kehadiran = input_float(f"Nilai Kehadiran{label_suffix} (0-100): ")
        tugas = input_float(f"Nilai Tugas{label_suffix} (0-100): ")
        uts = input_float(f"Nilai UTS{label_suffix} (0-100): ")
        uas = input_float(f"Nilai UAS{label_suffix} (0-100): ")
        return kehadiran, tugas, uts, uas

    # ----------------------------------------------------------
    # 4. Input Nilai Mahasiswa
    # ----------------------------------------------------------
    @classmethod
    def _input_nilai_mahasiswa(cls, dosen: Dosen) -> None:
        mhs_rows = cls._lihat_daftar_mahasiswa(dosen)
        if not mhs_rows:
            return
        krs_id = input_int("Masukkan ID KRS mahasiswa yang akan dinilai: ")
        kehadiran, tugas, uts, uas = cls._input_komponen_nilai()
        nilai_obj = DosenService.input_nilai(dosen, krs_id, kehadiran, tugas, uts, uas)
        refresh_screen()
        print_success(
            f"Nilai berhasil disimpan. NA = {nilai_obj.hitung_nilai_akhir():.2f} "
            f"(Huruf: {nilai_obj.konversi_nilai_huruf()})."
        )

    # ----------------------------------------------------------
    # 5. Ubah Nilai Mahasiswa
    # ----------------------------------------------------------
    @classmethod
    def _ubah_nilai_mahasiswa(cls, dosen: Dosen) -> None:
        mhs_rows = cls._lihat_daftar_mahasiswa(dosen)
        if not mhs_rows:
            return
        krs_id = input_int("Masukkan ID KRS mahasiswa yang nilainya akan diubah: ")
        kehadiran, tugas, uts, uas = cls._input_komponen_nilai("baru")
        nilai_obj = DosenService.ubah_nilai(dosen, krs_id, kehadiran, tugas, uts, uas)
        refresh_screen()
        print_success(
            f"Nilai berhasil diperbarui. NA = {nilai_obj.hitung_nilai_akhir():.2f} "
            f"(Huruf: {nilai_obj.konversi_nilai_huruf()})."
        )

    # ----------------------------------------------------------
    # 6. Rekap Nilai Perkuliahan
    # ----------------------------------------------------------
    @classmethod
    def _rekap_nilai_perkuliahan(cls, dosen: Dosen) -> None:
        refresh_screen()
        kelas_rows = cls._tampilkan_kelas_diampu(dosen)
        if not kelas_rows:
            return
        kelas_id = input_optional_int("Filter ID Kelas (kosongkan untuk semua kelas yang diampu): ")

        rows = DosenService.rekap_nilai_kelas(dosen, kelas_id=kelas_id)
        refresh_screen()
        if not rows:
            print_info("Belum ada mahasiswa terdaftar pada filter ini.")
            return

        table = create_table("REKAP NILAI PERKULIAHAN", border_style="cyan")
        table.add_column("Kelas", style="cyan", no_wrap=True)
        table.add_column("NIM", style="cyan", no_wrap=True)
        table.add_column("Mahasiswa", style="white")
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
                    r["nim"],
                    r["nama_mahasiswa"],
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
                    r["nim"],
                    r["nama_mahasiswa"],
                    f"{float(r['kehadiran']):.1f}",
                    f"{float(r['tugas']):.1f}",
                    f"{float(r['uts']):.1f}",
                    f"{float(r['uas']):.1f}",
                    f"{float(r['nilai_akhir']):.2f}",
                    format_nilai_huruf(r["nilai_huruf"]),
                )
        print_table(table)
