"""Model Nilai untuk menyimpan komponen nilai, menghitung NA, huruf, dan IPK."""

from utils.validators import validate_score


class Nilai:
    """Menyimpan komponen nilai dan melakukan perhitungan nilai akhir otomatis."""

    BOBOT_HURUF = {
        "A": 4.0,
        "B": 3.0,
        "C": 2.0,
        "D": 1.0,
        "E": 0.0,
    }

    def __init__(
        self,
        kehadiran: float = 0.0,
        tugas: float = 0.0,
        uts: float = 0.0,
        uas: float = 0.0,
        krs_id: int | None = None,
    ):
        self._krs_id = krs_id
        self._kehadiran = validate_score(kehadiran, "Kehadiran")
        self._tugas = validate_score(tugas, "Tugas")
        self._uts = validate_score(uts, "UTS")
        self._uas = validate_score(uas, "UAS")

    @property
    def krs_id(self) -> int | None:
        return self._krs_id

    @property
    def kehadiran(self) -> float:
        return self._kehadiran

    @kehadiran.setter
    def kehadiran(self, value: float) -> None:
        self._kehadiran = validate_score(value, "Kehadiran")

    @property
    def tugas(self) -> float:
        return self._tugas

    @tugas.setter
    def tugas(self, value: float) -> None:
        self._tugas = validate_score(value, "Tugas")

    @property
    def uts(self) -> float:
        return self._uts

    @uts.setter
    def uts(self, value: float) -> None:
        self._uts = validate_score(value, "UTS")

    @property
    def uas(self) -> float:
        return self._uas

    @uas.setter
    def uas(self, value: float) -> None:
        self._uas = validate_score(value, "UAS")

    def hitung_nilai_akhir(self) -> float:
        """Menghitung NA = (0.1 * K) + (0.2 * T) + (0.3 * U) + (0.4 * A)."""
        na = (
            (0.1 * self._kehadiran)
            + (0.2 * self._tugas)
            + (0.3 * self._uts)
            + (0.4 * self._uas)
        )
        return round(na, 2)

    @staticmethod
    def konversi_huruf_dari_angka(nilai_akhir: float) -> str:
        """Mengonversi nilai angka (0-100) menjadi huruf A, B, C, D, atau E."""
        nilai_valid = validate_score(nilai_akhir, "Nilai akhir")
        if nilai_valid >= 85:
            return "A"
        if nilai_valid >= 70:
            return "B"
        if nilai_valid >= 55:
            return "C"
        if nilai_valid >= 40:
            return "D"
        return "E"

    def konversi_nilai_huruf(self) -> str:
        """Mengonversi nilai akhir objek ini menjadi nilai huruf."""
        return self.konversi_huruf_dari_angka(self.hitung_nilai_akhir())

    def bobot_ipk(self) -> float:
        """Mengembalikan bobot mutu (0.0 - 4.0) berdasarkan nilai huruf."""
        return self.BOBOT_HURUF[self.konversi_nilai_huruf()]

    @classmethod
    def hitung_ipk(cls, daftar_nilai_sks: list[tuple[str, int]]) -> float:
        """Menghitung IPK dari daftar pasangan (nilai_huruf, sks)."""
        total_sks = 0
        total_mutu = 0.0
        for huruf, sks in daftar_nilai_sks:
            if huruf is None:
                continue
            bobot = cls.BOBOT_HURUF.get(str(huruf).strip().upper())
            if bobot is None:
                continue
            sks_int = int(sks)
            if sks_int <= 0:
                continue
            total_sks += sks_int
            total_mutu += bobot * sks_int
        if total_sks == 0:
            return 0.0
        return round(total_mutu / total_sks, 2)
