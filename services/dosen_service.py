"""Service layer untuk seluruh fitur akademik dan penilaian Dosen."""

from database import Database
from models.dosen import Dosen
from models.nilai import Nilai
from utils.validators import validate_positive_int


class DosenService:
    """Menangani aktivitas perkuliahan dan penilaian milik Dosen pengampu."""

    @staticmethod
    def _validasi_dosen(dosen: Dosen) -> int:
        if not isinstance(dosen, Dosen) or dosen.dosen_id is None:
            raise ValueError("Data profil dosen tidak valid.")
        return dosen.dosen_id

    @staticmethod
    def _pastikan_kelas_milik_dosen(dosen_id: int, kelas_id: int) -> dict:
        row = Database.fetch_one(
            """
            SELECT kk.id, kk.kode_kelas, kk.nama_kelas, kk.semester, kk.tahun_ajaran,
                   mk.kode_mk, mk.nama_mk, mk.sks
            FROM kelas_kuliah kk
            JOIN mata_kuliah mk ON mk.id = kk.mata_kuliah_id
            WHERE kk.id = %s AND kk.dosen_id = %s
            """,
            (kelas_id, dosen_id),
        )
        if not row:
            raise PermissionError(
                f"Kelas ID {kelas_id} tidak ditemukan atau bukan kelas yang Anda ampu."
            )
        return row

    @staticmethod
    def daftar_kelas_diampu(dosen: Dosen) -> list[dict]:
        """Menampilkan daftar kelas yang diampu dosen beserta jumlah mahasiswa terdaftar."""
        dosen_id = DosenService._validasi_dosen(dosen)
        return Database.fetch_all(
            """
            SELECT kk.id, kk.kode_kelas, kk.nama_kelas, kk.semester, kk.tahun_ajaran,
                   kk.kapasitas, mk.kode_mk, mk.nama_mk, mk.sks,
                   COUNT(k.id) AS jumlah_peserta
            FROM kelas_kuliah kk
            JOIN mata_kuliah mk ON mk.id = kk.mata_kuliah_id
            LEFT JOIN krs k ON k.kelas_id = kk.id AND k.status = 'diambil'
            WHERE kk.dosen_id = %s
            GROUP BY kk.id, kk.kode_kelas, kk.nama_kelas, kk.semester, kk.tahun_ajaran,
                     kk.kapasitas, mk.kode_mk, mk.nama_mk, mk.sks
            ORDER BY kk.tahun_ajaran DESC, kk.semester ASC, kk.kode_kelas ASC
            """,
            (dosen_id,),
        )

    @staticmethod
    def lihat_jadwal_mengajar(dosen: Dosen) -> list[dict]:
        """Menampilkan seluruh kelas yang diampu beserta jadwal mengajarnya."""
        dosen_id = DosenService._validasi_dosen(dosen)
        return Database.fetch_all(
            """
            SELECT kk.id AS kelas_id, kk.kode_kelas, kk.nama_kelas, kk.semester, kk.tahun_ajaran,
                   mk.kode_mk, mk.nama_mk, mk.sks,
                   j.hari, j.jam_mulai, j.jam_selesai, j.ruangan
            FROM kelas_kuliah kk
            JOIN mata_kuliah mk ON mk.id = kk.mata_kuliah_id
            LEFT JOIN jadwal j ON j.kelas_id = kk.id
            WHERE kk.dosen_id = %s
            ORDER BY FIELD(j.hari, 'Senin','Selasa','Rabu','Kamis','Jumat','Sabtu','Minggu'),
                     j.jam_mulai ASC, kk.kode_kelas ASC
            """,
            (dosen_id,),
        )

    @staticmethod
    def daftar_mahasiswa_kelas(dosen: Dosen, kelas_id: int) -> list[dict]:
        """Menampilkan mahasiswa yang terdaftar di kelas yang diampu dosen."""
        dosen_id = DosenService._validasi_dosen(dosen)
        kls_id = validate_positive_int(kelas_id, "ID Kelas")
        DosenService._pastikan_kelas_milik_dosen(dosen_id, kls_id)

        return Database.fetch_all(
            """
            SELECT k.id AS krs_id, m.id AS mahasiswa_id, m.nim, m.nama, m.prodi, m.angkatan,
                   n.id AS nilai_id, n.kehadiran, n.tugas, n.uts, n.uas,
                   n.nilai_akhir, n.nilai_huruf
            FROM krs k
            JOIN mahasiswa m ON m.id = k.mahasiswa_id
            LEFT JOIN nilai n ON n.krs_id = k.id
            WHERE k.kelas_id = %s AND k.status = 'diambil'
            ORDER BY m.nim ASC
            """,
            (kls_id,),
        )

    @staticmethod
    def _ambil_krs_milik_dosen(cursor, dosen_id: int, krs_id: int) -> dict:
        cursor.execute(
            """
            SELECT k.id AS krs_id, k.status, kk.id AS kelas_id, kk.dosen_id,
                   m.nim, m.nama AS nama_mahasiswa, mk.nama_mk
            FROM krs k
            JOIN kelas_kuliah kk ON kk.id = k.kelas_id
            JOIN mahasiswa m ON m.id = k.mahasiswa_id
            JOIN mata_kuliah mk ON mk.id = kk.mata_kuliah_id
            WHERE k.id = %s AND k.status = 'diambil'
            """,
            (krs_id,),
        )
        row = cursor.fetchone()
        if not row:
            raise ValueError(f"Data KRS aktif dengan ID {krs_id} tidak ditemukan.")
        if row["dosen_id"] != dosen_id:
            raise PermissionError(
                "Akses ditolak! Anda hanya dapat mengelola nilai pada kelas yang Anda ampu."
            )
        return row

    @staticmethod
    def _siapkan_nilai(
        dosen: Dosen,
        krs_id: int,
        kehadiran: float,
        tugas: float,
        uts: float,
        uas: float,
    ) -> tuple[int, int, Nilai, float, str]:
        """Memvalidasi kepemilikan dosen dan membentuk objek Nilai beserta NA & huruf."""
        dosen_id = DosenService._validasi_dosen(dosen)
        target_krs_id = validate_positive_int(krs_id, "ID KRS")
        nilai_obj = Nilai(
            kehadiran=kehadiran,
            tugas=tugas,
            uts=uts,
            uas=uas,
            krs_id=target_krs_id,
        )
        return (
            dosen_id,
            target_krs_id,
            nilai_obj,
            nilai_obj.hitung_nilai_akhir(),
            nilai_obj.konversi_nilai_huruf(),
        )

    @staticmethod
    def input_nilai(
        dosen: Dosen,
        krs_id: int,
        kehadiran: float,
        tugas: float,
        uts: float,
        uas: float,
    ) -> Nilai:
        """Menginput nilai baru mahasiswa pada kelas yang diampu dosen."""
        dosen_id, target_krs_id, nilai_obj, nilai_akhir, nilai_huruf = (
            DosenService._siapkan_nilai(dosen, krs_id, kehadiran, tugas, uts, uas)
        )

        with Database.connection_scope(dictionary=True, commit=True) as (_, cursor):
            DosenService._ambil_krs_milik_dosen(cursor, dosen_id, target_krs_id)
            cursor.execute("SELECT id FROM nilai WHERE krs_id = %s", (target_krs_id,))
            if cursor.fetchone():
                raise ValueError(
                    "Nilai untuk KRS ini sudah ada. Gunakan menu Ubah Nilai Mahasiswa untuk memperbarui."
                )

            cursor.execute(
                """
                INSERT INTO nilai (krs_id, kehadiran, tugas, uts, uas, nilai_akhir, nilai_huruf)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
                """,
                (
                    target_krs_id,
                    nilai_obj.kehadiran,
                    nilai_obj.tugas,
                    nilai_obj.uts,
                    nilai_obj.uas,
                    nilai_akhir,
                    nilai_huruf,
                ),
            )
        return nilai_obj

    @staticmethod
    def ubah_nilai(
        dosen: Dosen,
        krs_id: int,
        kehadiran: float,
        tugas: float,
        uts: float,
        uas: float,
    ) -> Nilai:
        """Memperbarui nilai yang sudah dimasukkan untuk mahasiswa di kelas dosen."""
        dosen_id, target_krs_id, nilai_obj, nilai_akhir, nilai_huruf = (
            DosenService._siapkan_nilai(dosen, krs_id, kehadiran, tugas, uts, uas)
        )

        with Database.connection_scope(dictionary=True, commit=True) as (_, cursor):
            DosenService._ambil_krs_milik_dosen(cursor, dosen_id, target_krs_id)
            cursor.execute("SELECT id FROM nilai WHERE krs_id = %s", (target_krs_id,))
            if not cursor.fetchone():
                raise ValueError(
                    "Nilai untuk KRS ini belum diinput. Gunakan menu Input Nilai Mahasiswa terlebih dahulu."
                )

            cursor.execute(
                """
                UPDATE nilai
                SET kehadiran = %s, tugas = %s, uts = %s, uas = %s,
                    nilai_akhir = %s, nilai_huruf = %s
                WHERE krs_id = %s
                """,
                (
                    nilai_obj.kehadiran,
                    nilai_obj.tugas,
                    nilai_obj.uts,
                    nilai_obj.uas,
                    nilai_akhir,
                    nilai_huruf,
                    target_krs_id,
                ),
            )
        return nilai_obj

    @staticmethod
    def rekap_nilai_kelas(dosen: Dosen, kelas_id: int | None = None) -> list[dict]:
        """Menampilkan rekap nilai mahasiswa pada kelas yang diampu dosen."""
        dosen_id = DosenService._validasi_dosen(dosen)
        query = """
            SELECT kk.id AS kelas_id, kk.kode_kelas, mk.kode_mk, mk.nama_mk,
                   k.id AS krs_id, m.nim, m.nama AS nama_mahasiswa,
                   n.kehadiran, n.tugas, n.uts, n.uas, n.nilai_akhir, n.nilai_huruf
            FROM krs k
            JOIN kelas_kuliah kk ON kk.id = k.kelas_id
            JOIN mata_kuliah mk ON mk.id = kk.mata_kuliah_id
            JOIN mahasiswa m ON m.id = k.mahasiswa_id
            LEFT JOIN nilai n ON n.krs_id = k.id
            WHERE kk.dosen_id = %s AND k.status = 'diambil'
        """
        params = [dosen_id]
        if kelas_id is not None:
            kls_id = validate_positive_int(kelas_id, "ID Kelas")
            DosenService._pastikan_kelas_milik_dosen(dosen_id, kls_id)
            query += " AND kk.id = %s"
            params.append(kls_id)

        query += " ORDER BY kk.kode_kelas ASC, m.nim ASC"
        return Database.fetch_all(query, tuple(params))
