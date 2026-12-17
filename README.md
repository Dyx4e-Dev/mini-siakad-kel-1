# Mini SIAKAD (Sistem Informasi Akademik)

Aplikasi **Mini SIAKAD** berbasis terminal/CLI menggunakan **Python Object-Oriented Programming (OOP)** dan database **MySQL/MariaDB (XAMPP)** untuk memenuhi tugas besar UAS mata kuliah **Object Oriented Programming 1 (OOP 1)**.

---

## Teknologi yang Digunakan

- **Bahasa Pemrograman**: Python 3.14
- **Paradigma**: Object-Oriented Programming (Abstraction, Inheritance, Encapsulation, Polymorphism)
- **Database**: MySQL (XAMPP)
- **Driver Database**: `mysql-connector-python`
- **Keamanan Password**: `PBKDF2-SHA256` (`hashlib` + salt acak 16-byte)
- **Pengujian**: `pytest`
- **Antarmuka**: Terminal / CLI

---

## Daftar Anggota Kelompok

| No | Nama Anggota | NPM | Peran |
|---|---|---|---|
| 1 | `Dika Pida Ismail` | `25552011148` | Project Lead |
| 2 | `M Rafly Al Bukhari` | `25552011115` | Modul Admin |
| 3 | `M Luthfi Afandi` | `25552011116` | Database Integration |
| 4 | `M Rochim Tri Rabani` | `25552011098` | Modul Mahasiswa |
| 4 | `Sindi Aulia` | `25552011098` | Modul Dosen |

---

## Cara Instalasi

1. **Pastikan XAMPP (Apache & MySQL) sudah aktif** pada port `3306`.
2. **Clone / buka direktori project:**
   ```bash
   cd mini-siakad-kel-1
   ```
3. **Pasang library Python yang diperlukan:**
   ```bash
   pip install -r requirements.txt
   ```
4. **Siapkan skema database (jika database `mini_siakad` belum dibuat):**
   Import file [schema.sql](schema.sql) melalui phpMyAdmin atau MySQL CLI. *(Jika database dan tabel `mini_siakad` sudah ada, jangan hapus atau reset).*
5. **Isi akun pengujian awal (non-destruktif & aman dijalankan ulang):**
   ```bash
   python seed_data.py
   ```
6. **Validasi koneksi database:**
   ```bash
   python test_connection.py
   ```

---

## Cara Menjalankan Aplikasi

Jalankan titik masuk utama aplikasi:

```bash
python main.py
```

Untuk menjalankan seluruh pengujian otomatis (unit & integrasi):

```bash
python -m pytest -v tests/
```

---

## Konfigurasi Database

Konfigurasi koneksi terpusat berada di [database.py](database.py):

```python
DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "",
    "database": "mini_siakad",
    "port": 3306,
}
```

> Sesuaikan `password` pada `DB_CONFIG` jika konfigurasi MySQL XAMPP lokal Anda menggunakan password.

---

## Struktur Database

Database `mini_siakad` terdiri dari 8 tabel InnoDB yang saling berelasi melalui foreign key (lihat penjelasan lengkap dan ERD pada [docs/database_dan_relasi.md](docs/database_dan_relasi.md)):

| Tabel | Fungsi |
|---|---|
| `users` | Akun login (`username`, `password_hash`, `role`, `nama`, `is_active`) |
| `mahasiswa` | Profil mahasiswa (`user_id`, `nim`, `nama`, `prodi`, `angkatan`) |
| `dosen` | Profil dosen (`user_id`, `nidn`, `nama`, `prodi`) |
| `mata_kuliah` | Daftar mata kuliah (`kode_mk`, `nama_mk`, `sks`) |
| `kelas_kuliah` | Kelas perkuliahan (`kode_kelas`, `mata_kuliah_id`, `dosen_id`, `nama_kelas`, `semester`, `tahun_ajaran`, `kapasitas`) |
| `jadwal` | Jadwal kelas (`kelas_id`, `hari`, `jam_mulai`, `jam_selesai`, `ruangan`) |
| `krs` | Pengambilan kelas mahasiswa (`mahasiswa_id`, `kelas_id`, `tanggal_pengambilan`, `status`) |
| `nilai` | Komponen nilai, nilai akhir, dan nilai huruf (`krs_id`, `kehadiran`, `tugas`, `uts`, `uas`, `nilai_akhir`, `nilai_huruf`) |

---

## Akun Pengujian

Akun pengujian dibuat oleh [seed_data.py](seed_data.py) dengan password yang disimpan menggunakan hash `PBKDF2-SHA256`:

| Role | Username | Password | Identitas |
|---|---|---|---|
| **Admin / BAAK** | `admin` | `admin123` | Administrator BAAK |
| **Dosen** | `dosen1` | `dosen123` | Dr. Budi Santoso, M.Kom (NIDN: `0101018501`) |
| **Mahasiswa** | `mhs1` | `mhs123` | Andi Pratama (NIM: `2024010001`) |

---

## Aturan Konversi Nilai

Perhitungan **Nilai Akhir (NA)** dilakukan otomatis oleh sistem menggunakan rumus:

$$\text{NA} = (0.1 \times K) + (0.2 \times T) + (0.3 \times U) + (0.4 \times A)$$

Keterangan: `K` = Kehadiran, `T` = Tugas, `U` = UTS, `A` = UAS (masing-masing berada pada rentang `0–100`).

Konversi ke nilai huruf dan bobot mutu IPK:

| Rentang Nilai Akhir | Nilai Huruf | Bobot Mutu |
|---|---|---|
| `85.00 - 100.00` | `A` | `4.00` |
| `70.00 - 84.99` | `B` | `3.00` |
| `55.00 - 69.99` | `C` | `2.00` |
| `40.00 - 54.99` | `D` | `1.00` |
| `0.00 - 39.99` | `E` | `0.00` |

---

## Penjelasan Fitur Utama

### 1. Autentikasi & Hak Akses
- Login menggunakan `username` dan `password` terverifikasi hash.
- Pengarahan menu otomatis dan proteksi akses antar role (`Admin`, `Dosen`, `Mahasiswa`).
- Fitur `Logout` pada setiap role.

### 2. Menu Admin / BAAK
1. **Kelola Data Mahasiswa** (Tambah, Tampilkan, Ubah, Hapus + validasi NIM & username unik).
2. **Kelola Data Dosen** (Tambah, Tampilkan, Ubah, Hapus + validasi NIDN & username unik).
3. **Kelola Mata Kuliah** (Tambah, Tampilkan, Ubah, Hapus + validasi kode MK unik & SKS).
4. **Kelola Kelas Perkuliahan** (Tentukan mata kuliah, dosen pengampu, periode, dan kapasitas).
5. **Kelola Jadwal Perkuliahan** (Atur hari, jam mulai/selesai, ruangan + deteksi bentrok kelas, dosen, ruangan).
6. **Lihat Data KRS Mahasiswa** (Filter per kelas atau seluruh kelas).
7. **Laporan Akademik** (Rekap mahasiswa, rekap kelas, rekap KRS, dan rekap nilai).

### 3. Menu Dosen
1. **Profil Dosen** (`NIDN`, nama, program studi).
2. **Lihat Jadwal Mengajar** (Seluruh kelas yang diampu beserta jadwalnya).
3. **Lihat Daftar Mahasiswa** (Mahasiswa terdaftar khusus pada kelas yang diampu dosen tersebut).
4. **Input Nilai Mahasiswa** (Kehadiran, Tugas, UTS, UAS -> hitung NA & huruf otomatis).
5. **Ubah Nilai Mahasiswa** (Memperbarui komponen nilai & menghitung ulang NA/huruf).
6. **Rekap Nilai Perkuliahan** (Seluruh nilai mahasiswa pada kelas yang diampu).

### 4. Menu Mahasiswa
1. **Profil Mahasiswa** (`NIM`, nama, prodi, angkatan).
2. **Lihat Mata Kuliah & Kelas Tersedia** (Beserta kuota terisi dan jadwal).
3. **Pengisian KRS** (Validasi anti-duplikasi kelas/MK, kapasitas kelas, bentrok jadwal, serta pembatalan KRS).
4. **Lihat KRS Saya** (Daftar kelas diambil dan total SKS otomatis).
5. **Jadwal Perkuliahan** (Berdasarkan KRS aktif mahasiswa).
6. **Lihat Nilai** (Rincian komponen nilai, nilai akhir, dan nilai huruf).
7. **Transkrip Nilai & IPK** (Rekap mata kuliah bernilai beserta perhitungan IPK otomatis).

---

## Screenshot Aplikasi

### 1. Login & Menu Admin / BAAK
![Login dan Menu Admin](docs/screenshots/01_login_dan_menu_admin.png)

### 2. Menu Mahasiswa (KRS, Total SKS & Nilai)
![Menu Mahasiswa KRS dan Nilai](docs/screenshots/02_mahasiswa_krs_transkrip.png)

### 3. Menu Dosen (Jadwal Mengajar & Penilaian)
![Menu Dosen dan Penilaian](docs/screenshots/03_dosen_penilaian.png)

---

## Dokumentasi Tambahan (`/docs`)

- [Penjelasan Sistem](docs/penjelasan_sistem.md)
- [Implementasi OOP](docs/implementasi_oop.md)
- [Database dan Relasi Tabel](docs/database_dan_relasi.md)
- [Alur Sistem & Aturan Penilaian](docs/alur_sistem.md)
- [Kontribusi Anggota Kelompok](docs/kontribusi_anggota.md)
