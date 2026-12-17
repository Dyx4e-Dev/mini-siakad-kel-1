"""Layanan autentikasi pengguna terhadap database mini_siakad."""

from database import Database
from models.admin import Admin
from models.dosen import Dosen
from models.mahasiswa import Mahasiswa
from models.pengguna import Pengguna


class AuthenticationError(Exception):
    """Exception saat username, password, atau status akun tidak valid."""


class AuthService:
    """Menangani verifikasi login dari database dan pembuatan objek role OOP."""

    @staticmethod
    def authenticate(username: str, password_input: str) -> Pengguna:
        """Memverifikasi username & password hash dan mengembalikan objek Admin/Dosen/Mahasiswa."""
        username_clean = (username or "").strip()
        if not username_clean or not password_input:
            raise AuthenticationError("Username dan password wajib diisi.")

        user_row = Database.fetch_one(
            """
            SELECT id, username, password_hash, role, nama, is_active
            FROM users
            WHERE username = %s
            """,
            (username_clean,),
        )
        if not user_row:
            raise AuthenticationError("Username atau password salah.")

        if not user_row["is_active"]:
            raise AuthenticationError("Akun Anda sedang dinonaktifkan.")

        role = str(user_row["role"]).lower()
        pengguna = AuthService._build_pengguna(user_row, role)

        if not pengguna.login(password_input):
            raise AuthenticationError("Username atau password salah.")

        return pengguna

    @staticmethod
    def _build_pengguna(user_row: dict, role: str) -> Pengguna:
        """Membangun instance subclass Pengguna berdasarkan role dari database."""
        user_id = user_row["id"]
        username = user_row["username"]
        password_hash = user_row["password_hash"]
        is_active = bool(user_row["is_active"])

        if role == "admin":
            nama_admin = user_row.get("nama") or username
            return Admin(
                username=username,
                password=password_hash,
                nama=nama_admin,
                user_id=user_id,
                is_active=is_active,
            )

        if role == "dosen":
            dosen_row = Database.fetch_one(
                "SELECT id, nidn, nama, prodi FROM dosen WHERE user_id = %s",
                (user_id,),
            )
            if not dosen_row:
                raise AuthenticationError("Profil dosen belum terdaftar untuk akun ini.")
            return Dosen(
                username=username,
                password=password_hash,
                nama=dosen_row["nama"],
                nidn=dosen_row["nidn"],
                prodi=dosen_row["prodi"],
                user_id=user_id,
                dosen_id=dosen_row["id"],
                is_active=is_active,
            )

        if role == "mahasiswa":
            mhs_row = Database.fetch_one(
                "SELECT id, nim, nama, prodi, angkatan FROM mahasiswa WHERE user_id = %s",
                (user_id,),
            )
            if not mhs_row:
                raise AuthenticationError("Profil mahasiswa belum terdaftar untuk akun ini.")
            return Mahasiswa(
                username=username,
                password=password_hash,
                nama=mhs_row["nama"],
                nim=mhs_row["nim"],
                prodi=mhs_row["prodi"],
                angkatan=int(mhs_row["angkatan"]),
                user_id=user_id,
                mahasiswa_id=mhs_row["id"],
                is_active=is_active,
            )

        raise AuthenticationError(f"Role pengguna tidak dikenali: {role}")
