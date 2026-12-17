"""Model KelasKuliah untuk menyimpan informasi kelas, dosen pengampu, kapasitas, dan jadwal."""

from datetime import time, timedelta
from models.dosen import Dosen
from models.mata_kuliah import MataKuliah
from utils.validators import validate_non_empty, validate_positive_int


def _to_minutes(jam_value) -> int:
    """Mengonversi objek time/timedelta/string HH:MM[:SS] menjadi total menit yang valid."""
    if isinstance(jam_value, timedelta):
        total = int(jam_value.total_seconds() // 60)
        if total < 0 or total > 24 * 60:
            raise ValueError(f"Format jam tidak valid: {jam_value}")
        return total
    if isinstance(jam_value, time):
        return jam_value.hour * 60 + jam_value.minute
    parts = str(jam_value).strip().split(":")
    if len(parts) not in (2, 3):
        raise ValueError(f"Format jam tidak valid: {jam_value}")
    try:
        jam = int(parts[0])
        menit = int(parts[1])
        detik = int(parts[2]) if len(parts) == 3 else 0
    except ValueError as exc:
        raise ValueError(f"Format jam tidak valid: {jam_value}") from exc
    if not (0 <= jam <= 23 and 0 <= menit <= 59 and 0 <= detik <= 59):
        raise ValueError(f"Format jam tidak valid: {jam_value}")
    return jam * 60 + menit


class KelasKuliah:
    """Menyimpan detail kelas perkuliahan beserta dosen pengampu, kapasitas, dan jadwal."""

    def __init__(
        self,
        kode_kelas: str,
        nama_kelas: str,
        mata_kuliah: MataKuliah,
        dosen_pengampu: Dosen | str,
        kapasitas: int,
        semester: str = "Ganjil",
        tahun_ajaran: str = "2026/2027",
        jadwal: list[dict] | None = None,
        kelas_id: int | None = None,
    ):
        self._id = kelas_id
        self._kode_kelas = validate_non_empty(kode_kelas, "Kode kelas").upper()
        self._nama_kelas = validate_non_empty(nama_kelas, "Nama kelas")
        if not isinstance(mata_kuliah, MataKuliah):
            raise TypeError("mata_kuliah harus berupa objek MataKuliah.")
        self._mata_kuliah = mata_kuliah
        self._dosen_pengampu = dosen_pengampu
        self._kapasitas = validate_positive_int(kapasitas, "Kapasitas kelas")
        self._semester = validate_non_empty(semester, "Semester")
        self._tahun_ajaran = validate_non_empty(tahun_ajaran, "Tahun ajaran")
        self._jadwal: list[dict] = list(jadwal) if jadwal else []

    @property
    def id(self) -> int | None:
        return self._id

    @property
    def kode_kelas(self) -> str:
        return self._kode_kelas

    @property
    def nama_kelas(self) -> str:
        return self._nama_kelas

    @property
    def mata_kuliah(self) -> MataKuliah:
        return self._mata_kuliah

    @property
    def dosen_pengampu(self) -> Dosen | str:
        return self._dosen_pengampu

    @dosen_pengampu.setter
    def dosen_pengampu(self, value: Dosen | str) -> None:
        self._dosen_pengampu = value

    @property
    def kapasitas(self) -> int:
        return self._kapasitas

    @kapasitas.setter
    def kapasitas(self, value: int) -> None:
        self._kapasitas = validate_positive_int(value, "Kapasitas kelas")

    @property
    def semester(self) -> str:
        return self._semester

    @property
    def tahun_ajaran(self) -> str:
        return self._tahun_ajaran

    @property
    def jadwal(self) -> list[dict]:
        return list(self._jadwal)

    def tambah_jadwal(self, hari: str, jam_mulai: str, jam_selesai: str, ruangan: str) -> None:
        """Menambahkan entri jadwal ke dalam kelas setelah memvalidasi jam."""
        hari_clean = validate_non_empty(hari, "Hari")
        ruangan_clean = validate_non_empty(ruangan, "Ruangan")
        if _to_minutes(jam_selesai) <= _to_minutes(jam_mulai):
            raise ValueError("Jam selesai harus lebih besar daripada jam mulai.")
        self._jadwal.append(
            {
                "hari": hari_clean,
                "jam_mulai": str(jam_mulai),
                "jam_selesai": str(jam_selesai),
                "ruangan": ruangan_clean,
            }
        )

    @staticmethod
    def jadwal_bentrok(jadwal_a: dict, jadwal_b: dict) -> bool:
        """Memeriksa apakah dua slot jadwal saling bertabrakan."""
        if str(jadwal_a["hari"]).strip().lower() != str(jadwal_b["hari"]).strip().lower():
            return False
        mulai_a = _to_minutes(jadwal_a["jam_mulai"])
        selesai_a = _to_minutes(jadwal_a["jam_selesai"])
        mulai_b = _to_minutes(jadwal_b["jam_mulai"])
        selesai_b = _to_minutes(jadwal_b["jam_selesai"])
        return mulai_a < selesai_b and mulai_b < selesai_a

    def cek_bentrok_dengan(self, kelas_lain: "KelasKuliah") -> bool:
        """Memeriksa apakah jadwal kelas ini bentrok dengan jadwal kelas lain."""
        for slot_a in self._jadwal:
            for slot_b in kelas_lain.jadwal:
                if self.jadwal_bentrok(slot_a, slot_b):
                    return True
        return False

    def masih_tersedia(self, jumlah_peserta: int) -> bool:
        """Mengembalikan True jika jumlah peserta masih di bawah kapasitas."""
        return jumlah_peserta < self._kapasitas
