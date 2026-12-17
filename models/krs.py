"""Model KRS untuk mengelola pengambilan mata kuliah, validasi kelas, dan total SKS."""

from models.kelas_kuliah import KelasKuliah
from models.mahasiswa import Mahasiswa


class KRS:
    """Mengelola daftar kelas perkuliahan yang diambil oleh seorang mahasiswa."""

    def __init__(self, mahasiswa: Mahasiswa | None = None, mahasiswa_id: int | None = None):
        self._mahasiswa = mahasiswa
        self._mahasiswa_id = mahasiswa.mahasiswa_id if mahasiswa else mahasiswa_id
        self._daftar_kelas: list[KelasKuliah] = []

    @property
    def mahasiswa(self) -> Mahasiswa | None:
        return self._mahasiswa

    @property
    def mahasiswa_id(self) -> int | None:
        return self._mahasiswa_id

    @property
    def daftar_kelas(self) -> list[KelasKuliah]:
        return list(self._daftar_kelas)

    def _identitas_kelas(self, kelas: KelasKuliah):
        if kelas.id is not None:
            return ("id", kelas.id)
        return ("kode", kelas.kode_kelas, kelas.semester, kelas.tahun_ajaran)

    def validasi_pengambilan(self, kelas: KelasKuliah, jumlah_peserta_saat_ini: int = 0) -> None:
        """Memvalidasi duplikasi kelas, kapasitas kelas, dan bentrok jadwal."""
        if not isinstance(kelas, KelasKuliah):
            raise TypeError("Objek yang ditambahkan harus bertipe KelasKuliah.")

        target_key = self._identitas_kelas(kelas)
        for existing in self._daftar_kelas:
            if self._identitas_kelas(existing) == target_key:
                raise ValueError(
                    f"Kelas {kelas.kode_kelas} ({kelas.mata_kuliah.nama}) sudah diambil sebelumnya."
                )
            if (
                existing.mata_kuliah.kode == kelas.mata_kuliah.kode
                and existing.semester == kelas.semester
                and existing.tahun_ajaran == kelas.tahun_ajaran
            ):
                raise ValueError(
                    f"Mata kuliah {kelas.mata_kuliah.kode} ({kelas.mata_kuliah.nama}) "
                    f"sudah diambil pada periode {kelas.semester} {kelas.tahun_ajaran}."
                )
            if existing.cek_bentrok_dengan(kelas):
                raise ValueError(
                    f"Jadwal kelas {kelas.kode_kelas} bentrok dengan kelas {existing.kode_kelas}."
                )

        if not kelas.masih_tersedia(jumlah_peserta_saat_ini):
            raise ValueError(
                f"Kapasitas kelas {kelas.kode_kelas} sudah penuh ({kelas.kapasitas}/{kelas.kapasitas})."
            )

    def tambah_kelas(self, kelas: KelasKuliah, jumlah_peserta_saat_ini: int = 0) -> None:
        """Menambahkan kelas ke KRS setelah seluruh validasi terpenuhi."""
        self.validasi_pengambilan(kelas, jumlah_peserta_saat_ini=jumlah_peserta_saat_ini)
        self._daftar_kelas.append(kelas)

    def hapus_kelas(self, kode_kelas: str) -> bool:
        """Menghapus kelas dari daftar KRS berdasarkan kode kelas."""
        if not kode_kelas:
            return False
        target = str(kode_kelas).strip().upper()
        for idx, kelas in enumerate(self._daftar_kelas):
            if kelas.kode_kelas == target:
                self._daftar_kelas.pop(idx)
                return True
        return False

    def hitung_total_sks(self) -> int:
        """Menghitung total SKS dari seluruh kelas yang diambil."""
        return sum(kelas.mata_kuliah.sks for kelas in self._daftar_kelas)
