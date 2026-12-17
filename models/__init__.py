"""Package models yang berisi seluruh class OOP inti Mini SIAKAD."""

from models.pengguna import Pengguna
from models.admin import Admin
from models.dosen import Dosen
from models.mahasiswa import Mahasiswa
from models.mata_kuliah import MataKuliah
from models.kelas_kuliah import KelasKuliah
from models.krs import KRS
from models.nilai import Nilai

__all__ = [
    "Pengguna",
    "Admin",
    "Dosen",
    "Mahasiswa",
    "MataKuliah",
    "KelasKuliah",
    "KRS",
    "Nilai",
]
