from contextlib import contextmanager
import mysql.connector
from mysql.connector import Error as MySQLError

DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "",
    "database": "mini_siakad",
    "port": 3306,
}


class DatabaseError(Exception):
    """Exception khusus untuk kesalahan operasi database."""


def get_connection():
    """Membuat dan mengembalikan koneksi baru ke database mini_siakad."""
    try:
        connection = mysql.connector.connect(**DB_CONFIG)
        return connection
    except mysql.connector.Error as error:
        print("Koneksi database gagal:", error)
        return None


class Database:
    """Helper terpusat untuk mengelola koneksi, cursor, dan transaksi MySQL."""

    @staticmethod
    @contextmanager
    def connection_scope(dictionary=True, commit=False):
        """Context manager untuk membuka koneksi & cursor serta menutupnya dengan aman."""
        conn = get_connection()
        if conn is None:
            raise DatabaseError("Tidak dapat terhubung ke database MySQL XAMPP.")

        cursor = None
        try:
            cursor = conn.cursor(dictionary=dictionary)
            yield conn, cursor
            if commit:
                conn.commit()
        except MySQLError as error:
            if commit and conn.is_connected():
                conn.rollback()
            raise DatabaseError(str(error)) from error
        except Exception:
            if commit and conn.is_connected():
                conn.rollback()
            raise
        finally:
            if cursor is not None:
                cursor.close()
            if conn.is_connected():
                conn.close()

    @classmethod
    def fetch_one(cls, query, params=None, dictionary=True):
        """Menjalankan query SELECT dan mengembalikan satu baris hasil (atau None)."""
        with cls.connection_scope(dictionary=dictionary, commit=False) as (_, cursor):
            cursor.execute(query, params or ())
            return cursor.fetchone()

    @classmethod
    def fetch_all(cls, query, params=None, dictionary=True):
        """Menjalankan query SELECT dan mengembalikan seluruh baris hasil."""
        with cls.connection_scope(dictionary=dictionary, commit=False) as (_, cursor):
            cursor.execute(query, params or ())
            return cursor.fetchall()

    @classmethod
    def execute(cls, query, params=None):
        """Menjalankan query INSERT/UPDATE/DELETE dan mengembalikan (rowcount, lastrowid)."""
        with cls.connection_scope(dictionary=False, commit=True) as (_, cursor):
            cursor.execute(query, params or ())
            return cursor.rowcount, cursor.lastrowid

