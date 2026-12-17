"""Skrip migrasi non-destruktif dan pengisian akun pengujian awal (Admin, Dosen, Mahasiswa)."""

from database import Database, DatabaseError
from utils.security import hash_password


def ensure_users_nama_column():
    """Menambahkan kolom `nama` pada tabel `users` secara aman jika belum tersedia."""
    row = Database.fetch_one(
        """
        SELECT COUNT(*) AS total
        FROM INFORMATION_SCHEMA.COLUMNS
        WHERE TABLE_SCHEMA = DATABASE()
          AND TABLE_NAME = 'users'
          AND COLUMN_NAME = 'nama'
        """
    )
    if row and row["total"] == 0:
        Database.execute("ALTER TABLE users ADD COLUMN nama VARCHAR(100) NULL AFTER role")
        print("[OK] Kolom `nama` berhasil ditambahkan ke tabel `users`.")
    else:
        print("[SKIP] Kolom `nama` pada tabel `users` sudah tersedia.")


def seed_default_accounts():
    """Menyediakan minimal 1 akun pengujian untuk setiap role (Admin, Dosen, Mahasiswa)."""
    with Database.connection_scope(dictionary=True, commit=True) as (_, cursor):
        # 1. Akun Admin
        cursor.execute("SELECT id FROM users WHERE username = %s", ("admin",))
        if not cursor.fetchone():
            cursor.execute(
                """
                INSERT INTO users (username, password_hash, role, nama, is_active)
                VALUES (%s, %s, %s, %s, %s)
                """,
                ("admin", hash_password("admin123"), "admin", "Administrator BAAK", 1),
            )
            print("[OK] Akun pengujian Admin (`admin`) berhasil dibuat.")
        else:
            print("[SKIP] Akun Admin (`admin`) sudah ada.")

        # 2. Akun Dosen
        cursor.execute("SELECT id FROM users WHERE username = %s", ("dosen1",))
        existing_dosen_user = cursor.fetchone()
        if not existing_dosen_user:
            cursor.execute(
                """
                INSERT INTO users (username, password_hash, role, nama, is_active)
                VALUES (%s, %s, %s, %s, %s)
                """,
                ("dosen1", hash_password("dosen123"), "dosen", "Dr. Budi Santoso, M.Kom", 1),
            )
            dosen_user_id = cursor.lastrowid
            cursor.execute("SELECT id FROM dosen WHERE nidn = %s", ("0101018501",))
            if not cursor.fetchone():
                cursor.execute(
                    """
                    INSERT INTO dosen (user_id, nidn, nama, prodi)
                    VALUES (%s, %s, %s, %s)
                    """,
                    (dosen_user_id, "0101018501", "Dr. Budi Santoso, M.Kom", "Teknik Informatika"),
                )
            print("[OK] Akun pengujian Dosen (`dosen1`) berhasil dibuat.")
        else:
            print("[SKIP] Akun Dosen (`dosen1`) sudah ada.")

        # 3. Akun Mahasiswa
        cursor.execute("SELECT id FROM users WHERE username = %s", ("mhs1",))
        existing_mhs_user = cursor.fetchone()
        if not existing_mhs_user:
            cursor.execute(
                """
                INSERT INTO users (username, password_hash, role, nama, is_active)
                VALUES (%s, %s, %s, %s, %s)
                """,
                ("mhs1", hash_password("mhs123"), "mahasiswa", "Andi Pratama", 1),
            )
            mhs_user_id = cursor.lastrowid
            cursor.execute("SELECT id FROM mahasiswa WHERE nim = %s", ("2024010001",))
            if not cursor.fetchone():
                cursor.execute(
                    """
                    INSERT INTO mahasiswa (user_id, nim, nama, prodi, angkatan)
                    VALUES (%s, %s, %s, %s, %s)
                    """,
                    (mhs_user_id, "2024010001", "Andi Pratama", "Teknik Informatika", 2024),
                )
            print("[OK] Akun pengujian Mahasiswa (`mhs1`) berhasil dibuat.")
        else:
            print("[SKIP] Akun Mahasiswa (`mhs1`) sudah ada.")


def run_phase2_setup():
    """Menjalankan migrasi minor non-destruktif dan seeding akun uji."""
    try:
        ensure_users_nama_column()
        seed_default_accounts()
        print("Setup Fase 2 selesai tanpa menghapus data yang ada.")
    except DatabaseError as error:
        print(f"[ERROR] Gagal menjalankan setup database: {error}")


if __name__ == "__main__":
    run_phase2_setup()
