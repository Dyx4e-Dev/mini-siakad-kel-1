# Penjelasan Sistem Mini SIAKAD

## 1. Gambaran Umum

**Mini SIAKAD (Sistem Informasi Akademik)** adalah aplikasi berbasis terminal/CLI yang dibangun menggunakan bahasa pemrograman **Python** dengan pendekatan **Object-Oriented Programming (OOP)** dan terhubung ke database **MySQL/MariaDB (XAMPP)**.

Aplikasi ini mensimulasikan proses administrasi akademik perguruan tinggi secara terintegrasi untuk tiga jenis pengguna:
1. **Admin / BAAK**: Mengelola data master akademik (mahasiswa, dosen, mata kuliah, kelas perkuliahan, jadwal), memantau KRS mahasiswa, dan menghasilkan laporan akademik.
2. **Mahasiswa**: Melihat daftar kelas yang tersedia, mengisi/membatalkan KRS dengan validasi kapasitas & bentrok jadwal, melihat jadwal perkuliahan, melihat nilai per mata kuliah, serta melihat transkrip nilai dan IPK.
3. **Dosen**: Melihat jadwal mengajar dan daftar mahasiswa pada kelas yang diampu, menginput dan mengubah nilai komponen (Kehadiran, Tugas, UTS, UAS), serta melihat rekap nilai kelas.

## 2. Arsitektur Folder

```text
mini-siakad-kel-1/
├── main.py                  # Titik masuk aplikasi CLI
├── siakad.py                # Orkestrator utama aplikasi (class SIAKAD)
├── database.py              # Konfigurasi & helper koneksi MySQL terpusat
├── schema.sql               # Skema 8 tabel database mini_siakad
├── seed_data.py             # Seeder non-destruktif akun uji Admin, Dosen, Mahasiswa
├── test_connection.py       # Skrip uji koneksi database XAMPP
├── requirements.txt         # Daftar dependensi Python
├── models/                  # Lapisan entitas OOP
│   ├── pengguna.py          # Class induk abstrak Pengguna
│   ├── admin.py             # Subclass Admin
│   ├── dosen.py             # Subclass Dosen
│   ├── mahasiswa.py         # Subclass Mahasiswa
│   ├── mata_kuliah.py       # Class MataKuliah
│   ├── kelas_kuliah.py      # Class KelasKuliah
│   ├── krs.py               # Class KRS
│   └── nilai.py             # Class Nilai & perhitungan IPK
├── services/                # Lapisan logika bisnis & akses database
│   ├── auth_service.py      # Autentikasi & hashing password
│   ├── admin_service.py     # Layanan CRUD & laporan Admin
│   ├── mahasiswa_service.py # Layanan KRS, jadwal, nilai, transkrip Mahasiswa
│   └── dosen_service.py     # Layanan kelas, daftar mahasiswa, penilaian Dosen
├── cli/                     # Lapisan antarmuka menu terminal per role
│   ├── admin_cli.py
│   ├── mahasiswa_cli.py
│   └── dosen_cli.py
├── utils/                   # Utilitas pendukung
│   ├── security.py          # Hashing PBKDF2-SHA256 & verifikasi password
│   ├── validators.py        # Validasi teks, angka positif, skor 0-100
│   └── cli_helper.py        # Helper input angka & format jam
├── tests/                   # Pengujian otomatis (pytest)
└── docs/                    # Dokumentasi lengkap sistem
```

## 3. Keamanan & Validasi Sistem

- **Password Hashing**: Seluruh password disimpan dalam bentuk hash `PBKDF2-SHA256` dengan salt acak 16-byte pada kolom `users.password_hash`.
- **Parameterized Queries**: Seluruh query SQL menggunakan placeholder `%s` melalui `mysql-connector-python` untuk mencegah SQL injection.
- **Kontrol Hak Akses**: `SIAKAD.pastikan_akses_role()` membatasi akses menu berdasarkan role pengguna aktif, dan `DosenService` memverifikasi kepemilikan kelas sebelum melihat atau mengubah nilai.
- **Integritas Data**: Penolakan duplikasi `username`, `nim`, `nidn`, `kode_mk`, pengambilan kelas/MK ganda pada periode yang sama, kapasitas kelas penuh, serta bentrok jadwal kelas/dosen/ruangan.
