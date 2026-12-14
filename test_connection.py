
from database import get_connection

db = get_connection()

if db:
    print("================================")
    print("KONEKSI DATABASE BERHASIL")
    print("Database: mini_siakad")
    print("================================")

    cursor = db.cursor()
    cursor.execute("SHOW TABLES")

    print("\nDaftar tabel:")

    for table in cursor.fetchall():
        print("-", table[0])

    cursor.close()
    db.close()
