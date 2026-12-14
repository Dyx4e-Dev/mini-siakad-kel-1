
import mysql.connector

def get_connection():
    try:
        connection = mysql.connector.connect(
            host="localhost",
            user="root",
            password="",
            database="mini_siakad",
            port=3306
        )

        return connection

    except mysql.connector.Error as error:
        print("Koneksi database gagal:", error)
        return None
