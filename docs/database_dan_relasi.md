# Penjelasan Database dan Relasi Tabel (`mini_siakad`)

Database `mini_siakad` berjalan di atas **MySQL/MariaDB (XAMPP)** dengan engine `InnoDB` dan charset `utf8mb4_unicode_ci`. Skema lengkap tersedia pada [schema.sql](../schema.sql).

## 1. Daftar Tabel dan Fungsi

1. **`users`**: Menyimpan kredensial login (`username` UNIQUE), `password_hash`, `role` (`admin`, `dosen`, `mahasiswa`), `nama`, serta status aktif (`is_active`).
2. **`mahasiswa`**: Menyimpan profil mahasiswa (`user_id` UNIQUE FK -> `users.id`, `nim` UNIQUE, `nama`, `prodi`, `angkatan`).
3. **`dosen`**: Menyimpan profil dosen (`user_id` UNIQUE FK -> `users.id`, `nidn` UNIQUE, `nama`, `prodi`).
4. **`mata_kuliah`**: Menyimpan master mata kuliah (`kode_mk` UNIQUE, `nama_mk`, `sks`).
5. **`kelas_kuliah`**: Menyimpan kelas perkuliahan (`kode_kelas`, `mata_kuliah_id` FK -> `mata_kuliah.id`, `dosen_id` FK -> `dosen.id`, `nama_kelas`, `semester`, `tahun_ajaran`, `kapasitas`) dengan constraint unik `(kode_kelas, semester, tahun_ajaran)`.
6. **`jadwal`**: Menyimpan jadwal kelas (`kelas_id` FK -> `kelas_kuliah.id` `ON DELETE CASCADE`, `hari`, `jam_mulai`, `jam_selesai`, `ruangan`) dengan `CHECK (jam_selesai > jam_mulai)`.
7. **`krs`**: Menyimpan pengambilan kelas oleh mahasiswa (`mahasiswa_id` FK -> `mahasiswa.id`, `kelas_id` FK -> `kelas_kuliah.id`, `tanggal_pengambilan`, `status` `'diambil'|'batal'`) dengan constraint unik `(mahasiswa_id, kelas_id)`.
8. **`nilai`**: Menyimpan nilai mahasiswa per KRS (`krs_id` UNIQUE FK -> `krs.id` `ON DELETE CASCADE`, `kehadiran`, `tugas`, `uts`, `uas`, `nilai_akhir`, `nilai_huruf`) dengan `CHECK (0..100)` pada seluruh komponen nilai.

## 2. Diagram Relasi Tabel (ERD)

```mermaid
erDiagram
    users ||--o| mahasiswa : "user_id (1:1)"
    users ||--o| dosen : "user_id (1:1)"
    mata_kuliah ||--o{ kelas_kuliah : "mata_kuliah_id (1:N)"
    dosen ||--o{ kelas_kuliah : "dosen_id (1:N)"
    kelas_kuliah ||--o{ jadwal : "kelas_id (1:N)"
    mahasiswa ||--o{ krs : "mahasiswa_id (1:N)"
    kelas_kuliah ||--o{ krs : "kelas_id (1:N)"
    krs ||--o| nilai : "krs_id (1:1)"
```

## 3. Aturan Integritas & Transaksi

- Koneksi dikelola terpusat oleh `database.py` melalui `get_connection()` dan context manager `Database.connection_scope()` dengan `commit()` / `rollback()` otomatis.
- Penambahan akun mahasiswa dan dosen menyisipkan baris ke tabel `users` dan tabel profil (`mahasiswa`/`dosen`) secara atomik dalam satu transaksi.
- Operasi pengisian KRS mengunci baris `kelas_kuliah` menggunakan `SELECT ... FOR UPDATE` agar batas kapasitas kelas tetap akurat.
