"""Service layer untuk seluruh fitur akademik Mahasiswa."""

from database import Database
from models.kelas_kuliah import KelasKuliah
from models.krs import KRS
from models.mahasiswa import Mahasiswa
from models.mata_kuliah import MataKuliah
from models.nilai import Nilai
from utils.validators import validate_positive_int


class MahasiswaService:
    """Menangani aktivitas akademik Mahasiswa dengan batasan data milik sendiri."""

    @staticmethod
    def daftar_kelas_tersedia() -> list[dict]:
        """Mengambil daftar kelas perkuliahan beserta info MK, dosen, kuota, dan jadwal."""
        kelas_rows = Database.fetch_all(
            """
            SELECT kk.id, kk.kode_kelas, kk.nama_kelas, kk.semester, kk.tahun_ajaran,
                   kk.kapasitas, mk.id AS mk_id, mk.kode_mk, mk.nama_mk, mk.sks,
                   d.id AS dosen_id, d.nidn, d.nama AS nama_dosen, d.prodi AS prodi_dosen,
                   COUNT(k.id) AS jumlah_peserta
            FROM kelas_kuliah kk
            JOIN mata_kuliah mk ON mk.id = kk.mata_kuliah_id
            JOIN dosen d ON d.id = kk.dosen_id
            LEFT JOIN krs k ON k.kelas_id = kk.id AND k.status = 'diambil'
            GROUP BY kk.id, kk.kode_kelas, kk.nama_kelas, kk.semester, kk.tahun_ajaran,
                     kk.kapasitas, mk.id, mk.kode_mk, mk.nama_mk, mk.sks,
                     d.id, d.nidn, d.nama, d.prodi
            ORDER BY kk.tahun_ajaran DESC, kk.semester ASC, mk.kode_mk ASC, kk.kode_kelas ASC
            """
        )
        if not kelas_rows:
            return []

        jadwal_rows = Database.fetch_all(
            """
            SELECT kelas_id, hari, jam_mulai, jam_selesai, ruangan
            FROM jadwal
            ORDER BY FIELD(hari, 'Senin','Selasa','Rabu','Kamis','Jumat','Sabtu','Minggu'),
                     jam_mulai ASC
            """
        )
        jadwal_by_kelas: dict[int, list[dict]] = {}
        for j in jadwal_rows:
            jadwal_by_kelas.setdefault(j["kelas_id"], []).append(j)

        for row in kelas_rows:
            row["jadwal"] = jadwal_by_kelas.get(row["id"], [])
        return kelas_rows

    @staticmethod
    def _muat_jadwal_kelas(cursor, kelas_id: int) -> list[dict]:
        cursor.execute(
            """
            SELECT hari, jam_mulai, jam_selesai, ruangan
            FROM jadwal
            WHERE kelas_id = %s
            """,
            (kelas_id,),
        )
        return cursor.fetchall()

    @staticmethod
    def ambil_krs(mahasiswa: Mahasiswa, kelas_id: int) -> int:
        """Menambahkan kelas ke KRS mahasiswa dengan validasi duplikat, kapasitas, dan bentrok jadwal."""
        if not isinstance(mahasiswa, Mahasiswa) or mahasiswa.mahasiswa_id is None:
            raise ValueError("Data profil mahasiswa tidak valid.")
        kls_id = validate_positive_int(kelas_id, "ID Kelas")
        mhs_id = mahasiswa.mahasiswa_id

        with Database.connection_scope(dictionary=True, commit=True) as (_, cursor):
            # Kunci baris kelas untuk menjaga integritas kapasitas saat pendaftaran bersamaan
            cursor.execute(
                """
                SELECT kk.id, kk.kode_kelas, kk.nama_kelas, kk.semester, kk.tahun_ajaran, kk.kapasitas,
                       mk.id AS mk_id, mk.kode_mk, mk.nama_mk, mk.sks,
                       d.id AS dosen_id, d.nidn, d.nama AS nama_dosen, d.prodi AS prodi_dosen
                FROM kelas_kuliah kk
                JOIN mata_kuliah mk ON mk.id = kk.mata_kuliah_id
                JOIN dosen d ON d.id = kk.dosen_id
                WHERE kk.id = %s
                FOR UPDATE
                """,
                (kls_id,),
            )
            target_row = cursor.fetchone()
            if not target_row:
                raise ValueError(f"Kelas dengan ID {kls_id} tidak ditemukan.")

            cursor.execute(
                "SELECT COUNT(*) AS total FROM krs WHERE kelas_id = %s AND status = 'diambil'",
                (kls_id,),
            )
            jumlah_peserta = cursor.fetchone()["total"]

            # Muat kelas yang sedang diambil mahasiswa untuk validasi via model KRS
            cursor.execute(
                """
                SELECT k.id AS krs_id, k.status, kk.id AS kelas_id, kk.kode_kelas, kk.nama_kelas,
                       kk.semester, kk.tahun_ajaran, kk.kapasitas,
                       mk.id AS mk_id, mk.kode_mk, mk.nama_mk, mk.sks,
                       d.id AS dosen_id, d.nidn, d.nama AS nama_dosen, d.prodi AS prodi_dosen
                FROM krs k
                JOIN kelas_kuliah kk ON kk.id = k.kelas_id
                JOIN mata_kuliah mk ON mk.id = kk.mata_kuliah_id
                JOIN dosen d ON d.id = kk.dosen_id
                WHERE k.mahasiswa_id = %s AND k.status = 'diambil'
                """,
                (mhs_id,),
            )
            existing_rows = cursor.fetchall()

            krs_obj = KRS(mahasiswa=mahasiswa)
            for row in existing_rows:
                mk_existing = MataKuliah(
                    kode=row["kode_mk"],
                    nama=row["nama_mk"],
                    sks=row["sks"],
                    mata_kuliah_id=row["mk_id"],
                )
                kls_existing = KelasKuliah(
                    kode_kelas=row["kode_kelas"],
                    nama_kelas=row["nama_kelas"],
                    mata_kuliah=mk_existing,
                    dosen_pengampu=row["nama_dosen"],
                    kapasitas=row["kapasitas"],
                    semester=row["semester"],
                    tahun_ajaran=row["tahun_ajaran"],
                    jadwal=MahasiswaService._muat_jadwal_kelas(cursor, row["kelas_id"]),
                    kelas_id=row["kelas_id"],
                )
                # Hanya cek bentrok jadwal pada semester & tahun ajaran yang sama
                if (
                    row["semester"] != target_row["semester"]
                    or row["tahun_ajaran"] != target_row["tahun_ajaran"]
                ):
                    kls_existing._jadwal = []
                krs_obj._daftar_kelas.append(kls_existing)

            mk_target = MataKuliah(
                kode=target_row["kode_mk"],
                nama=target_row["nama_mk"],
                sks=target_row["sks"],
                mata_kuliah_id=target_row["mk_id"],
            )
            kls_target = KelasKuliah(
                kode_kelas=target_row["kode_kelas"],
                nama_kelas=target_row["nama_kelas"],
                mata_kuliah=mk_target,
                dosen_pengampu=target_row["nama_dosen"],
                kapasitas=target_row["kapasitas"],
                semester=target_row["semester"],
                tahun_ajaran=target_row["tahun_ajaran"],
                jadwal=MahasiswaService._muat_jadwal_kelas(cursor, kls_id),
                kelas_id=kls_id,
            )

            # Validasi duplikasi kelas, bentrok jadwal, dan kapasitas via class KRS
            krs_obj.tambah_kelas(kls_target, jumlah_peserta_saat_ini=jumlah_peserta)

            # Cek apakah sebelumnya ada record berstatus 'batal'
            cursor.execute(
                "SELECT id, status FROM krs WHERE mahasiswa_id = %s AND kelas_id = %s",
                (mhs_id, kls_id),
            )
            prev_krs = cursor.fetchone()
            if prev_krs:
                cursor.execute(
                    "UPDATE krs SET status = 'diambil', tanggal_pengambilan = NOW() WHERE id = %s",
                    (prev_krs["id"],),
                )
                return prev_krs["id"]

            cursor.execute(
                """
                INSERT INTO krs (mahasiswa_id, kelas_id, status)
                VALUES (%s, %s, 'diambil')
                """,
                (mhs_id, kls_id),
            )
            return cursor.lastrowid

    @staticmethod
    def batal_krs(mahasiswa: Mahasiswa, krs_id: int) -> None:
        """Membatalkan pengambilan kelas di KRS milik mahasiswa jika belum dinilai."""
        if not isinstance(mahasiswa, Mahasiswa) or mahasiswa.mahasiswa_id is None:
            raise ValueError("Data profil mahasiswa tidak valid.")
        target_krs_id = validate_positive_int(krs_id, "ID KRS")

        with Database.connection_scope(dictionary=True, commit=True) as (_, cursor):
            cursor.execute(
                """
                SELECT id, status FROM krs
                WHERE id = %s AND mahasiswa_id = %s AND status = 'diambil'
                """,
                (target_krs_id, mahasiswa.mahasiswa_id),
            )
            krs_row = cursor.fetchone()
            if not krs_row:
                raise ValueError("Data KRS aktif tidak ditemukan untuk akun Anda.")

            cursor.execute("SELECT id FROM nilai WHERE krs_id = %s", (target_krs_id,))
            if cursor.fetchone():
                raise ValueError("Kelas tidak dapat dibatalkan karena nilai sudah diinput oleh dosen.")

            cursor.execute("UPDATE krs SET status = 'batal' WHERE id = %s", (target_krs_id,))

    @staticmethod
    def lihat_krs_saya(mahasiswa: Mahasiswa) -> dict:
        """Mengambil daftar KRS aktif mahasiswa beserta total SKS yang dihitung oleh class KRS."""
        if not isinstance(mahasiswa, Mahasiswa) or mahasiswa.mahasiswa_id is None:
            raise ValueError("Data profil mahasiswa tidak valid.")

        rows = Database.fetch_all(
            """
            SELECT k.id AS krs_id, k.tanggal_pengambilan,
                   kk.id AS kelas_id, kk.kode_kelas, kk.nama_kelas, kk.semester, kk.tahun_ajaran,
                   kk.kapasitas, mk.id AS mk_id, mk.kode_mk, mk.nama_mk, mk.sks,
                   d.nama AS nama_dosen
            FROM krs k
            JOIN kelas_kuliah kk ON kk.id = k.kelas_id
            JOIN mata_kuliah mk ON mk.id = kk.mata_kuliah_id
            JOIN dosen d ON d.id = kk.dosen_id
            WHERE k.mahasiswa_id = %s AND k.status = 'diambil'
            ORDER BY kk.tahun_ajaran DESC, kk.semester ASC, mk.kode_mk ASC
            """,
            (mahasiswa.mahasiswa_id,),
        )

        krs_obj = KRS(mahasiswa=mahasiswa)
        for row in rows:
            mk = MataKuliah(
                kode=row["kode_mk"],
                nama=row["nama_mk"],
                sks=row["sks"],
                mata_kuliah_id=row["mk_id"],
            )
            kls = KelasKuliah(
                kode_kelas=row["kode_kelas"],
                nama_kelas=row["nama_kelas"],
                mata_kuliah=mk,
                dosen_pengampu=row["nama_dosen"],
                kapasitas=row["kapasitas"],
                semester=row["semester"],
                tahun_ajaran=row["tahun_ajaran"],
                kelas_id=row["kelas_id"],
            )
            krs_obj._daftar_kelas.append(kls)

        return {
            "items": rows,
            "total_sks": krs_obj.hitung_total_sks(),
        }

    @staticmethod
    def lihat_jadwal_kuliah(mahasiswa: Mahasiswa) -> list[dict]:
        """Menampilkan jadwal perkuliahan mahasiswa berdasarkan KRS aktif."""
        if not isinstance(mahasiswa, Mahasiswa) or mahasiswa.mahasiswa_id is None:
            raise ValueError("Data profil mahasiswa tidak valid.")

        return Database.fetch_all(
            """
            SELECT j.hari, j.jam_mulai, j.jam_selesai, j.ruangan,
                   kk.kode_kelas, kk.nama_kelas, kk.semester, kk.tahun_ajaran,
                   mk.kode_mk, mk.nama_mk, mk.sks, d.nama AS nama_dosen
            FROM krs k
            JOIN kelas_kuliah kk ON kk.id = k.kelas_id
            JOIN mata_kuliah mk ON mk.id = kk.mata_kuliah_id
            JOIN dosen d ON d.id = kk.dosen_id
            JOIN jadwal j ON j.kelas_id = kk.id
            WHERE k.mahasiswa_id = %s AND k.status = 'diambil'
            ORDER BY FIELD(j.hari, 'Senin','Selasa','Rabu','Kamis','Jumat','Sabtu','Minggu'),
                     j.jam_mulai ASC
            """,
            (mahasiswa.mahasiswa_id,),
        )

    @staticmethod
    def lihat_nilai(mahasiswa: Mahasiswa) -> list[dict]:
        """Menampilkan daftar nilai setiap mata kuliah yang diambil mahasiswa."""
        if not isinstance(mahasiswa, Mahasiswa) or mahasiswa.mahasiswa_id is None:
            raise ValueError("Data profil mahasiswa tidak valid.")

        return Database.fetch_all(
            """
            SELECT k.id AS krs_id, kk.kode_kelas, kk.semester, kk.tahun_ajaran,
                   mk.kode_mk, mk.nama_mk, mk.sks, d.nama AS nama_dosen,
                   n.kehadiran, n.tugas, n.uts, n.uas, n.nilai_akhir, n.nilai_huruf
            FROM krs k
            JOIN kelas_kuliah kk ON kk.id = k.kelas_id
            JOIN mata_kuliah mk ON mk.id = kk.mata_kuliah_id
            JOIN dosen d ON d.id = kk.dosen_id
            LEFT JOIN nilai n ON n.krs_id = k.id
            WHERE k.mahasiswa_id = %s AND k.status = 'diambil'
            ORDER BY kk.tahun_ajaran DESC, kk.semester ASC, mk.kode_mk ASC
            """,
            (mahasiswa.mahasiswa_id,),
        )

    @staticmethod
    def lihat_transkrip(mahasiswa: Mahasiswa) -> dict:
        """Menghasilkan rekap transkrip nilai dan IPK dari mata kuliah yang sudah bernilai."""
        semua_nilai = MahasiswaService.lihat_nilai(mahasiswa)
        bernilai = [row for row in semua_nilai if row["nilai_huruf"] is not None]
        pasangan_nilai_sks = [(row["nilai_huruf"], row["sks"]) for row in bernilai]
        ipk = Nilai.hitung_ipk(pasangan_nilai_sks)
        total_sks_bernilai = sum(int(row["sks"]) for row in bernilai)
        return {
            "items": bernilai,
            "total_sks": total_sks_bernilai,
            "ipk": ipk,
        }
