"""Model MataKuliah untuk merepresentasikan mata kuliah akademik."""

from utils.validators import validate_non_empty, validate_positive_int


class MataKuliah:
    """Menyimpan kode, nama, dan jumlah SKS mata kuliah."""

    def __init__(
        self,
        kode: str,
        nama: str,
        sks: int,
        mata_kuliah_id: int | None = None,
    ):
        self._id = mata_kuliah_id
        self._kode = validate_non_empty(kode, "Kode mata kuliah").upper()
        self._nama = validate_non_empty(nama, "Nama mata kuliah")
        self._sks = self._validasi_sks(sks)

    @staticmethod
    def _validasi_sks(sks: int) -> int:
        nilai_sks = validate_positive_int(sks, "SKS")
        if nilai_sks > 12:
            raise ValueError("SKS tidak wajar (maksimal 12 SKS).")
        return nilai_sks

    @property
    def id(self) -> int | None:
        return self._id

    @property
    def kode(self) -> str:
        return self._kode

    @kode.setter
    def kode(self, value: str) -> None:
        self._kode = validate_non_empty(value, "Kode mata kuliah").upper()

    @property
    def nama(self) -> str:
        return self._nama

    @nama.setter
    def nama(self, value: str) -> None:
        self._nama = validate_non_empty(value, "Nama mata kuliah")

    @property
    def sks(self) -> int:
        return self._sks

    @sks.setter
    def sks(self, value: int) -> None:
        self._sks = self._validasi_sks(value)

    def __repr__(self) -> str:
        return f"MataKuliah(kode={self._kode!r}, nama={self._nama!r}, sks={self._sks})"
