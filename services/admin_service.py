"""Service layer untuk seluruh fitur operasional Admin / BAAK."""

import re
from database import Database
from models.kelas_kuliah import _to_minutes
from models.mata_kuliah import MataKuliah
from utils.cli_helper import format_jam
from utils.security import hash_password
from utils.validators import validate_non_empty, validate_positive_int


HARI_VALID = ("Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu")
SEMESTER_VALID = ("Ganjil", "Genap", "Pendek")


def _validasi_format_jam(jam_str: str, label: str) -> str:
    """Memvalidasi format jam HH:MM dan mengembalikannya dalam format HH:MM:00."""
    cleaned = validate_non_empty(jam_str, label)
    if not re.fullmatch(r"([01]?\d|2[0-3]):[0-5]\d", cleaned):
        raise ValueError(f"{label} harus berformat HH:MM (contoh: 08:00).")
    jam, menit = cleaned.split(":")
    return f"{int(jam):02d}:{int(menit):02d}:00"


def _validasi_angkatan(angkatan) -> int:
    tahun = validate_positive_int(angkatan, "Angkatan")
    if tahun < 1950 or tahun > 2100:
        raise ValueError("Angkatan harus berada pada rentang 1950-2100.")
    return tahun


class AdminService:
    """Menangani pengelolaan data akademik Admin ke database mini_siakad."""

    # ==========================================================
    # 1. KELOLA DATA MAHASISWA
    # ==========================================================
    @staticmethod
    def daftar_mahasiswa() -> list[dict]:
        return Database.fetch_all(
            """
            SELECT m.id, m.user_id, u.username, m.nim, m.nama, m.prodi, m.angkatan, u.is_active
            FROM mahasiswa m
            JOIN users u ON u.id = m.user_id
            ORDER BY m.nim ASC
            """
        )

    @staticmethod
    def tambah_mahasiswa(
        username: str,
        password: str,
        nim: str,
        nama: str,
        prodi: str,
        angkatan: int,
    ) -> int:
        username_clean = validate_non_empty(username, "Username")
        password_clean = validate_non_empty(password, "Password")
        nim_clean = validate_non_empty(nim, "NIM")
        nama_clean = validate_non_empty(nama, "Nama")
        prodi_clean = validate_non_empty(prodi, "Program Studi")
        angkatan_int = _validasi_angkatan(angkatan)

        with Database.connection_scope(dictionary=True, commit=True) as (_, cursor):
            cursor.execute("SELECT id FROM users WHERE username = %s", (username_clean,))
            if cursor.fetchone():
                raise ValueError(f"Username '{username_clean}' sudah digunakan.")

            cursor.execute("SELECT id FROM mahasiswa WHERE nim = %s", (nim_clean,))
            if cursor.fetchone():
                raise ValueError(f"NIM '{nim_clean}' sudah terdaftar.")

            cursor.execute(
                """
                INSERT INTO users (username, password_hash, role, nama, is_active)
                VALUES (%s, %s, 'mahasiswa', %s, 1)
                """,
                (username_clean, hash_password(password_clean), nama_clean),
            )
            user_id = cursor.lastrowid

            cursor.execute(
                """
                INSERT INTO mahasiswa (user_id, nim, nama, prodi, angkatan)
                VALUES (%s, %s, %s, %s, %s)
                """,
                (user_id, nim_clean, nama_clean, prodi_clean, angkatan_int),
            )
            return cursor.lastrowid

    @staticmethod
    def ubah_mahasiswa(
        mahasiswa_id: int,
        nim: str,
        nama: str,
        prodi: str,
        angkatan: int,
    ) -> None:
        mhs_id = validate_positive_int(mahasiswa_id, "ID Mahasiswa")
        nim_clean = validate_non_empty(nim, "NIM")
        nama_clean = validate_non_empty(nama, "Nama")
        prodi_clean = validate_non_empty(prodi, "Program Studi")
        angkatan_int = _validasi_angkatan(angkatan)

        with Database.connection_scope(dictionary=True, commit=True) as (_, cursor):
            cursor.execute("SELECT id, user_id FROM mahasiswa WHERE id = %s", (mhs_id,))
            mhs = cursor.fetchone()
            if not mhs:
                raise ValueError(f"Mahasiswa dengan ID {mhs_id} tidak ditemukan.")

            cursor.execute(
                "SELECT id FROM mahasiswa WHERE nim = %s AND id <> %s",
                (nim_clean, mhs_id),
            )
            if cursor.fetchone():
                raise ValueError(f"NIM '{nim_clean}' sudah digunakan mahasiswa lain.")

            cursor.execute(
                """
                UPDATE mahasiswa
                SET nim = %s, nama = %s, prodi = %s, angkatan = %s
                WHERE id = %s
                """,
                (nim_clean, nama_clean, prodi_clean, angkatan_int, mhs_id),
            )
            cursor.execute(
                "UPDATE users SET nama = %s WHERE id = %s",
                (nama_clean, mhs["user_id"]),
            )

    @staticmethod
    def hapus_mahasiswa(mahasiswa_id: int) -> None:
        mhs_id = validate_positive_int(mahasiswa_id, "ID Mahasiswa")
        with Database.connection_scope(dictionary=True, commit=True) as (_, cursor):
            cursor.execute("SELECT id, user_id FROM mahasiswa WHERE id = %s", (mhs_id,))
            mhs = cursor.fetchone()
            if not mhs:
                raise ValueError(f"Mahasiswa dengan ID {mhs_id} tidak ditemukan.")

            cursor.execute("SELECT COUNT(*) AS total FROM krs WHERE mahasiswa_id = %s", (mhs_id,))
            if cursor.fetchone()["total"] > 0:
                raise ValueError(
                    "Mahasiswa tidak dapat dihapus karena sudah memiliki data KRS."
                )

            cursor.execute("DELETE FROM mahasiswa WHERE id = %s", (mhs_id,))
            cursor.execute("DELETE FROM users WHERE id = %s", (mhs["user_id"],))

    # ==========================================================
    # 2. KELOLA DATA DOSEN
    # ==========================================================
    @staticmethod
    def daftar_dosen() -> list[dict]:
        return Database.fetch_all(
            """
            SELECT d.id, d.user_id, u.username, d.nidn, d.nama, d.prodi, u.is_active
            FROM dosen d
            JOIN users u ON u.id = d.user_id
            ORDER BY d.nidn ASC
            """
        )

    @staticmethod
    def tambah_dosen(
        username: str,
        password: str,
        nidn: str,
        nama: str,
        prodi: str,
    ) -> int:
        username_clean = validate_non_empty(username, "Username")
        password_clean = validate_non_empty(password, "Password")
        nidn_clean = validate_non_empty(nidn, "NIDN")
        nama_clean = validate_non_empty(nama, "Nama")
        prodi_clean = validate_non_empty(prodi, "Program Studi")

        with Database.connection_scope(dictionary=True, commit=True) as (_, cursor):
            cursor.execute("SELECT id FROM users WHERE username = %s", (username_clean,))
            if cursor.fetchone():
                raise ValueError(f"Username '{username_clean}' sudah digunakan.")

            cursor.execute("SELECT id FROM dosen WHERE nidn = %s", (nidn_clean,))
            if cursor.fetchone():
                raise ValueError(f"NIDN '{nidn_clean}' sudah terdaftar.")

            cursor.execute(
                """
                INSERT INTO users (username, password_hash, role, nama, is_active)
                VALUES (%s, %s, 'dosen', %s, 1)
                """,
                (username_clean, hash_password(password_clean), nama_clean),
            )
            user_id = cursor.lastrowid

            cursor.execute(
                """
                INSERT INTO dosen (user_id, nidn, nama, prodi)
                VALUES (%s, %s, %s, %s)
                """,
                (user_id, nidn_clean, nama_clean, prodi_clean),
            )
            return cursor.lastrowid

    @staticmethod
    def ubah_dosen(dosen_id: int, nidn: str, nama: str, prodi: str) -> None:
        dsn_id = validate_positive_int(dosen_id, "ID Dosen")
        nidn_clean = validate_non_empty(nidn, "NIDN")
        nama_clean = validate_non_empty(nama, "Nama")
        prodi_clean = validate_non_empty(prodi, "Program Studi")

        with Database.connection_scope(dictionary=True, commit=True) as (_, cursor):
            cursor.execute("SELECT id, user_id FROM dosen WHERE id = %s", (dsn_id,))
            dsn = cursor.fetchone()
            if not dsn:
                raise ValueError(f"Dosen dengan ID {dsn_id} tidak ditemukan.")

            cursor.execute(
                "SELECT id FROM dosen WHERE nidn = %s AND id <> %s",
                (nidn_clean, dsn_id),
            )
            if cursor.fetchone():
                raise ValueError(f"NIDN '{nidn_clean}' sudah digunakan dosen lain.")

            cursor.execute(
                "UPDATE dosen SET nidn = %s, nama = %s, prodi = %s WHERE id = %s",
                (nidn_clean, nama_clean, prodi_clean, dsn_id),
            )
            cursor.execute("UPDATE users SET nama = %s WHERE id = %s", (nama_clean, dsn["user_id"]))

    @staticmethod
    def hapus_dosen(dosen_id: int) -> None:
        dsn_id = validate_positive_int(dosen_id, "ID Dosen")
        with Database.connection_scope(dictionary=True, commit=True) as (_, cursor):
            cursor.execute("SELECT id, user_id FROM dosen WHERE id = %s", (dsn_id,))
            dsn = cursor.fetchone()
            if not dsn:
                raise ValueError(f"Dosen dengan ID {dsn_id} tidak ditemukan.")

            cursor.execute("SELECT COUNT(*) AS total FROM kelas_kuliah WHERE dosen_id = %s", (dsn_id,))
            if cursor.fetchone()["total"] > 0:
                raise ValueError(
                    "Dosen tidak dapat dihapus karena masih mengampu kelas perkuliahan."
                )

            cursor.execute("DELETE FROM dosen WHERE id = %s", (dsn_id,))
            cursor.execute("DELETE FROM users WHERE id = %s", (dsn["user_id"],))

    # ==========================================================
    # 3. KELOLA MATA KULIAH
    # ==========================================================
    @staticmethod
    def daftar_mata_kuliah() -> list[dict]:
        return Database.fetch_all(
            "SELECT id, kode_mk, nama_mk, sks FROM mata_kuliah ORDER BY kode_mk ASC"
        )

    @staticmethod
    def tambah_mata_kuliah(kode_mk: str, nama_mk: str, sks: int) -> int:
        mk = MataKuliah(kode=kode_mk, nama=nama_mk, sks=sks)
        existing = Database.fetch_one(
            "SELECT id FROM mata_kuliah WHERE kode_mk = %s", (mk.kode,)
        )
        if existing:
            raise ValueError(f"Kode mata kuliah '{mk.kode}' sudah terdaftar.")

        _, last_id = Database.execute(
            "INSERT INTO mata_kuliah (kode_mk, nama_mk, sks) VALUES (%s, %s, %s)",
            (mk.kode, mk.nama, mk.sks),
        )
        return last_id

    @staticmethod
    def ubah_mata_kuliah(mk_id: int, kode_mk: str, nama_mk: str, sks: int) -> None:
        target_id = validate_positive_int(mk_id, "ID Mata Kuliah")
        mk = MataKuliah(kode=kode_mk, nama=nama_mk, sks=sks, mata_kuliah_id=target_id)

        row = Database.fetch_one("SELECT id FROM mata_kuliah WHERE id = %s", (target_id,))
        if not row:
            raise ValueError(f"Mata kuliah dengan ID {target_id} tidak ditemukan.")

        dup = Database.fetch_one(
            "SELECT id FROM mata_kuliah WHERE kode_mk = %s AND id <> %s",
            (mk.kode, target_id),
        )
        if dup:
            raise ValueError(f"Kode mata kuliah '{mk.kode}' sudah digunakan mata kuliah lain.")

        Database.execute(
            "UPDATE mata_kuliah SET kode_mk = %s, nama_mk = %s, sks = %s WHERE id = %s",
            (mk.kode, mk.nama, mk.sks, target_id),
        )

    @staticmethod
    def hapus_mata_kuliah(mk_id: int) -> None:
        target_id = validate_positive_int(mk_id, "ID Mata Kuliah")
        row = Database.fetch_one("SELECT id FROM mata_kuliah WHERE id = %s", (target_id,))
        if not row:
            raise ValueError(f"Mata kuliah dengan ID {target_id} tidak ditemukan.")

        used = Database.fetch_one(
            "SELECT COUNT(*) AS total FROM kelas_kuliah WHERE mata_kuliah_id = %s",
            (target_id,),
        )
        if used and used["total"] > 0:
            raise ValueError(
                "Mata kuliah tidak dapat dihapus karena masih digunakan pada kelas perkuliahan."
            )

        Database.execute("DELETE FROM mata_kuliah WHERE id = %s", (target_id,))

    # ==========================================================
    # 4. KELOLA KELAS PERKULIAHAN
    # ==========================================================
    @staticmethod
    def daftar_kelas() -> list[dict]:
        return Database.fetch_all(
            """
            SELECT kk.id, kk.kode_kelas, kk.nama_kelas, kk.semester, kk.tahun_ajaran,
                   kk.kapasitas, mk.id AS mata_kuliah_id, mk.kode_mk, mk.nama_mk, mk.sks,
                   d.id AS dosen_id, d.nidn, d.nama AS nama_dosen,
                   COUNT(k.id) AS jumlah_peserta
            FROM kelas_kuliah kk
            JOIN mata_kuliah mk ON mk.id = kk.mata_kuliah_id
            JOIN dosen d ON d.id = kk.dosen_id
            LEFT JOIN krs k ON k.kelas_id = kk.id AND k.status = 'diambil'
            GROUP BY kk.id, kk.kode_kelas, kk.nama_kelas, kk.semester, kk.tahun_ajaran,
                     kk.kapasitas, mk.id, mk.kode_mk, mk.nama_mk, mk.sks,
                     d.id, d.nidn, d.nama
            ORDER BY kk.tahun_ajaran DESC, kk.semester ASC, kk.kode_kelas ASC
            """
        )

    @staticmethod
    def tambah_kelas(
        kode_kelas: str,
        nama_kelas: str,
        mata_kuliah_id: int,
        dosen_id: int,
        semester: str,
        tahun_ajaran: str,
        kapasitas: int,
    ) -> int:
        kode_clean = validate_non_empty(kode_kelas, "Kode kelas").upper()
        nama_clean = validate_non_empty(nama_kelas, "Nama kelas")
        mk_id = validate_positive_int(mata_kuliah_id, "ID Mata Kuliah")
        dsn_id = validate_positive_int(dosen_id, "ID Dosen")
        sem_clean = validate_non_empty(semester, "Semester").capitalize()
        if sem_clean not in SEMESTER_VALID:
            raise ValueError(f"Semester harus salah satu dari: {', '.join(SEMESTER_VALID)}.")
        ta_clean = validate_non_empty(tahun_ajaran, "Tahun ajaran")
        if not re.fullmatch(r"\d{4}/\d{4}", ta_clean):
            raise ValueError("Tahun ajaran harus berformat YYYY/YYYY (contoh: 2026/2027).")
        kap_int = validate_positive_int(kapasitas, "Kapasitas kelas")

        if not Database.fetch_one("SELECT id FROM mata_kuliah WHERE id = %s", (mk_id,)):
            raise ValueError(f"Mata kuliah dengan ID {mk_id} tidak ditemukan.")
        if not Database.fetch_one("SELECT id FROM dosen WHERE id = %s", (dsn_id,)):
            raise ValueError(f"Dosen dengan ID {dsn_id} tidak ditemukan.")

        dup = Database.fetch_one(
            """
            SELECT id FROM kelas_kuliah
            WHERE kode_kelas = %s AND semester = %s AND tahun_ajaran = %s
            """,
            (kode_clean, sem_clean, ta_clean),
        )
        if dup:
            raise ValueError(
                f"Kelas '{kode_clean}' pada periode {sem_clean} {ta_clean} sudah ada."
            )

        _, last_id = Database.execute(
            """
            INSERT INTO kelas_kuliah
                (kode_kelas, mata_kuliah_id, dosen_id, nama_kelas, semester, tahun_ajaran, kapasitas)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
            """,
            (kode_clean, mk_id, dsn_id, nama_clean, sem_clean, ta_clean, kap_int),
        )
        return last_id

    @staticmethod
    def ubah_kelas(kelas_id: int, dosen_id: int, nama_kelas: str, kapasitas: int) -> None:
        kls_id = validate_positive_int(kelas_id, "ID Kelas")
        dsn_id = validate_positive_int(dosen_id, "ID Dosen")
        nama_clean = validate_non_empty(nama_kelas, "Nama kelas")
        kap_int = validate_positive_int(kapasitas, "Kapasitas")

        kelas_lama = Database.fetch_one(
            "SELECT id, dosen_id, semester, tahun_ajaran FROM kelas_kuliah WHERE id = %s",
            (kls_id,),
        )
        if not kelas_lama:
            raise ValueError(f"Kelas dengan ID {kls_id} tidak ditemukan.")
        if not Database.fetch_one("SELECT id FROM dosen WHERE id = %s", (dsn_id,)):
            raise ValueError(f"Dosen dengan ID {dsn_id} tidak ditemukan.")

        if dsn_id != kelas_lama["dosen_id"]:
            bentrok_dosen = Database.fetch_one(
                """
                SELECT kk_lain.kode_kelas, j_lain.hari, j_lain.jam_mulai, j_lain.jam_selesai
                FROM jadwal j_target
                JOIN jadwal j_lain ON j_lain.hari = j_target.hari
                 AND j_lain.jam_mulai < j_target.jam_selesai
                 AND j_target.jam_mulai < j_lain.jam_selesai
                JOIN kelas_kuliah kk_lain ON kk_lain.id = j_lain.kelas_id
                WHERE j_target.kelas_id = %s
                  AND kk_lain.id <> %s
                  AND kk_lain.dosen_id = %s
                  AND kk_lain.semester = %s
                  AND kk_lain.tahun_ajaran = %s
                LIMIT 1
                """,
                (
                    kls_id,
                    kls_id,
                    dsn_id,
                    kelas_lama["semester"],
                    kelas_lama["tahun_ajaran"],
                ),
            )
            if bentrok_dosen:
                jam_str = f"{format_jam(bentrok_dosen['jam_mulai'])}-{format_jam(bentrok_dosen['jam_selesai'])}"
                raise ValueError(
                    f"Dosen pengampu baru bentrok jadwal dengan kelas {bentrok_dosen['kode_kelas']} "
                    f"({bentrok_dosen['hari']} {jam_str})."
                )

        peserta = Database.fetch_one(
            "SELECT COUNT(*) AS total FROM krs WHERE kelas_id = %s AND status = 'diambil'",
            (kls_id,),
        )
        if peserta and kap_int < peserta["total"]:
            raise ValueError(
                f"Kapasitas tidak boleh lebih kecil dari jumlah peserta aktif ({peserta['total']})."
            )

        Database.execute(
            """
            UPDATE kelas_kuliah
            SET dosen_id = %s, nama_kelas = %s, kapasitas = %s
            WHERE id = %s
            """,
            (dsn_id, nama_clean, kap_int, kls_id),
        )

    @staticmethod
    def hapus_kelas(kelas_id: int) -> None:
        kls_id = validate_positive_int(kelas_id, "ID Kelas")
        if not Database.fetch_one("SELECT id FROM kelas_kuliah WHERE id = %s", (kls_id,)):
            raise ValueError(f"Kelas dengan ID {kls_id} tidak ditemukan.")
        krs_count = Database.fetch_one(
            "SELECT COUNT(*) AS total FROM krs WHERE kelas_id = %s", (kls_id,)
        )
        if krs_count and krs_count["total"] > 0:
            raise ValueError("Kelas tidak dapat dihapus karena sudah diambil mahasiswa di KRS.")
        Database.execute("DELETE FROM kelas_kuliah WHERE id = %s", (kls_id,))

    # ==========================================================
    # 5. KELOLA JADWAL PERKULIAHAN
    # ==========================================================
    @staticmethod
    def daftar_jadwal() -> list[dict]:
        return Database.fetch_all(
            """
            SELECT j.id, j.kelas_id, j.hari, j.jam_mulai, j.jam_selesai, j.ruangan,
                   kk.kode_kelas, kk.nama_kelas, kk.semester, kk.tahun_ajaran,
                   mk.kode_mk, mk.nama_mk, d.id AS dosen_id, d.nama AS nama_dosen
            FROM jadwal j
            JOIN kelas_kuliah kk ON kk.id = j.kelas_id
            JOIN mata_kuliah mk ON mk.id = kk.mata_kuliah_id
            JOIN dosen d ON d.id = kk.dosen_id
            ORDER BY FIELD(j.hari, 'Senin','Selasa','Rabu','Kamis','Jumat','Sabtu','Minggu'),
                     j.jam_mulai ASC
            """
        )

    @staticmethod
    def tambah_jadwal(
        kelas_id: int,
        hari: str,
        jam_mulai: str,
        jam_selesai: str,
        ruangan: str,
    ) -> int:
        kls_id = validate_positive_int(kelas_id, "ID Kelas")
        hari_clean = validate_non_empty(hari, "Hari").capitalize()
        if hari_clean not in HARI_VALID:
            raise ValueError(f"Hari harus salah satu dari: {', '.join(HARI_VALID)}.")
        mulai_fmt = _validasi_format_jam(jam_mulai, "Jam mulai")
        selesai_fmt = _validasi_format_jam(jam_selesai, "Jam selesai")
        if _to_minutes(selesai_fmt) <= _to_minutes(mulai_fmt):
            raise ValueError("Jam selesai harus lebih besar dari jam mulai.")
        ruangan_clean = validate_non_empty(ruangan, "Ruangan")

        kelas = Database.fetch_one(
            "SELECT id, dosen_id, semester, tahun_ajaran, kode_kelas FROM kelas_kuliah WHERE id = %s",
            (kls_id,),
        )
        if not kelas:
            raise ValueError(f"Kelas dengan ID {kls_id} tidak ditemukan.")

        bentrok = Database.fetch_all(
            """
            SELECT j.id, kk.kode_kelas, kk.dosen_id, j.ruangan, j.jam_mulai, j.jam_selesai
            FROM jadwal j
            JOIN kelas_kuliah kk ON kk.id = j.kelas_id
            WHERE j.hari = %s
              AND kk.semester = %s
              AND kk.tahun_ajaran = %s
              AND j.jam_mulai < %s
              AND %s < j.jam_selesai
              AND (kk.id = %s OR kk.dosen_id = %s OR LOWER(j.ruangan) = LOWER(%s))
            """,
            (
                hari_clean,
                kelas["semester"],
                kelas["tahun_ajaran"],
                selesai_fmt,
                mulai_fmt,
                kls_id,
                kelas["dosen_id"],
                ruangan_clean,
            ),
        )
        if bentrok:
            b = bentrok[0]
            jam_str = f"{format_jam(b['jam_mulai'])}-{format_jam(b['jam_selesai'])}"
            if b["dosen_id"] == kelas["dosen_id"] and b["kode_kelas"] != kelas["kode_kelas"]:
                raise ValueError(
                    f"Jadwal dosen bentrok dengan kelas {b['kode_kelas']} ({jam_str})."
                )
            if b["kode_kelas"] == kelas["kode_kelas"]:
                raise ValueError(
                    f"Jadwal bentrok pada kelas {b['kode_kelas']} di hari {hari_clean} ({jam_str})."
                )
            raise ValueError(
                f"Ruangan {ruangan_clean} sudah dipakai kelas {b['kode_kelas']} ({jam_str})."
            )

        _, last_id = Database.execute(
            """
            INSERT INTO jadwal (kelas_id, hari, jam_mulai, jam_selesai, ruangan)
            VALUES (%s, %s, %s, %s, %s)
            """,
            (kls_id, hari_clean, mulai_fmt, selesai_fmt, ruangan_clean),
        )
        return last_id

    @staticmethod
    def hapus_jadwal(jadwal_id: int) -> None:
        jdw_id = validate_positive_int(jadwal_id, "ID Jadwal")
        row = Database.fetch_one("SELECT id FROM jadwal WHERE id = %s", (jdw_id,))
        if not row:
            raise ValueError(f"Jadwal dengan ID {jdw_id} tidak ditemukan.")
        Database.execute("DELETE FROM jadwal WHERE id = %s", (jdw_id,))

    # ==========================================================
    # 6. LIHAT DATA KRS MAHASISWA
    # ==========================================================
    @staticmethod
    def lihat_krs_per_kelas(kelas_id: int | None = None) -> list[dict]:
        query = """
            SELECT kk.id AS kelas_id, kk.kode_kelas, kk.nama_kelas, kk.semester, kk.tahun_ajaran,
                   mk.kode_mk, mk.nama_mk, mk.sks, d.nama AS nama_dosen,
                   m.nim, m.nama AS nama_mahasiswa, m.prodi, m.angkatan, k.tanggal_pengambilan
            FROM krs k
            JOIN kelas_kuliah kk ON kk.id = k.kelas_id
            JOIN mata_kuliah mk ON mk.id = kk.mata_kuliah_id
            JOIN dosen d ON d.id = kk.dosen_id
            JOIN mahasiswa m ON m.id = k.mahasiswa_id
            WHERE k.status = 'diambil'
        """
        params = []
        if kelas_id is not None:
            query += " AND kk.id = %s"
            params.append(validate_positive_int(kelas_id, "ID Kelas"))
        query += " ORDER BY kk.kode_kelas ASC, m.nim ASC"
        return Database.fetch_all(query, tuple(params))

    # ==========================================================
    # 7. LAPORAN AKADEMIK
    # ==========================================================
    @staticmethod
    def laporan_rekap_mahasiswa() -> dict:
        total = Database.fetch_one("SELECT COUNT(*) AS total FROM mahasiswa")["total"]
        per_prodi = Database.fetch_all(
            """
            SELECT prodi, angkatan, COUNT(*) AS jumlah
            FROM mahasiswa
            GROUP BY prodi, angkatan
            ORDER BY prodi ASC, angkatan DESC
            """
        )
        return {"total": total, "rincian": per_prodi}

    @staticmethod
    def laporan_rekap_kelas() -> list[dict]:
        return AdminService.daftar_kelas()

    @staticmethod
    def laporan_rekap_krs() -> list[dict]:
        return Database.fetch_all(
            """
            SELECT m.nim, m.nama, m.prodi,
                   COUNT(k.id) AS jumlah_kelas,
                   COALESCE(SUM(mk.sks), 0) AS total_sks
            FROM mahasiswa m
            LEFT JOIN krs k ON k.mahasiswa_id = m.id AND k.status = 'diambil'
            LEFT JOIN kelas_kuliah kk ON kk.id = k.kelas_id
            LEFT JOIN mata_kuliah mk ON mk.id = kk.mata_kuliah_id
            GROUP BY m.id, m.nim, m.nama, m.prodi
            ORDER BY m.nim ASC
            """
        )

    @staticmethod
    def laporan_rekap_nilai() -> list[dict]:
        return Database.fetch_all(
            """
            SELECT m.nim, m.nama AS nama_mahasiswa, mk.kode_mk, mk.nama_mk,
                   kk.kode_kelas, n.kehadiran, n.tugas, n.uts, n.uas,
                   n.nilai_akhir, n.nilai_huruf
            FROM nilai n
            JOIN krs k ON k.id = n.krs_id
            JOIN mahasiswa m ON m.id = k.mahasiswa_id
            JOIN kelas_kuliah kk ON kk.id = k.kelas_id
            JOIN mata_kuliah mk ON mk.id = kk.mata_kuliah_id
            WHERE k.status = 'diambil'
            ORDER BY kk.kode_kelas ASC, m.nim ASC
            """
        )
