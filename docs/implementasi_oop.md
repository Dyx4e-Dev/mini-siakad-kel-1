# Penjelasan Implementasi Object-Oriented Programming (OOP)

Aplikasi **Mini SIAKAD** menerapkan empat pilar utama OOP secara nyata di dalam modul `models/` dan `siakad.py`.

## 1. Abstraction

- Class `Pengguna` (`models/pengguna.py`) mewarisi `abc.ABC` dan mendefinisikan abstract method `@abstractmethod def tampilkan_menu(self) -> None`.
- Karena bersifat abstrak, `Pengguna` tidak dapat diinstansiasi secara langsung (`TypeError` jika dipaksa), melainkan mewajibkan setiap subclass menentukan bentuk menunya sendiri.

## 2. Inheritance (Pewarisan)

- `Admin(Pengguna)` (`models/admin.py`)
- `Dosen(Pengguna)` (`models/dosen.py`)
- `Mahasiswa(Pengguna)` (`models/mahasiswa.py`)

Ketiganya mewarisi atribut dan perilaku dasar dari `Pengguna` (`username`, `password`, `nama`, `role`, `login()`, `logout()`, `get_info_profil()`), lalu menambahkan atribut dan perilaku spesifik masing-masing:
- `Dosen` menambahkan `dosen_id`, `nidn`, `prodi`.
- `Mahasiswa` menambahkan `mahasiswa_id`, `nim`, `prodi`, `angkatan`.

## 3. Encapsulation (Enkapsulasi)

- Atribut internal disimpan sebagai protected (`_username`, `_nama`, `_kehadiran`, `_daftar_kelas`, dll.) dan private (`__password_hash` pada `Pengguna`).
- Akses dan modifikasi data dikontrol melalui `@property` dan `@<attr>.setter` yang disertai validasi:
  - `MataKuliah.sks`: memvalidasi bilangan bulat positif (maksimal 12).
  - `Nilai.kehadiran`, `Nilai.tugas`, `Nilai.uts`, `Nilai.uas`: memvalidasi rentang skor `0–100`.
  - `KelasKuliah.kapasitas`: memvalidasi bilangan bulat positif.
  - `KRS.daftar_kelas` dan `KelasKuliah.jadwal`: mengembalikan salinan (`list(...)`) agar daftar internal tidak termodifikasi sembarangan dari luar class.

## 4. Polymorphism (Polimorfisme)

- Method `tampilkan_menu()` dioverride oleh `Admin`, `Dosen`, dan `Mahasiswa`.
- Di dalam `SIAKAD.tampilkan_menu_aktif()`, aplikasi cukup memanggil `self._pengguna_aktif.tampilkan_menu()` tanpa `if/elif` tipe class, sehingga menu yang muncul otomatis menyesuaikan jenis objek yang sedang login.
- Method `get_info_profil()` pada `Pengguna` juga dioverride oleh `Dosen` dan `Mahasiswa` menggunakan `super().get_info_profil()` untuk menambahkan atribut identitas akademik masing-masing.

## 5. Daftar 9 Class Inti

| No | Class | File | Peran OOP |
|---|---|---|---|
| 1 | `Pengguna` | `models/pengguna.py` | Class induk abstrak aktor sistem |
| 2 | `Admin` | `models/admin.py` | Subclass `Pengguna` untuk role Admin/BAAK |
| 3 | `Dosen` | `models/dosen.py` | Subclass `Pengguna` untuk role Dosen |
| 4 | `Mahasiswa` | `models/mahasiswa.py` | Subclass `Pengguna` untuk role Mahasiswa |
| 5 | `MataKuliah` | `models/mata_kuliah.py` | Entitas mata kuliah (`kode`, `nama`, `sks`) |
| 6 | `KelasKuliah` | `models/kelas_kuliah.py` | Entitas kelas, dosen pengampu, kapasitas, jadwal & cek bentrok |
| 7 | `KRS` | `models/krs.py` | Pengelola daftar kelas diambil, validasi KRS & hitung total SKS |
| 8 | `Nilai` | `models/nilai.py` | Pengelola komponen nilai, rumus NA, konversi huruf A–E & hitung IPK |
| 9 | `SIAKAD` | `siakad.py` | Orkestrator utama alur login, akses role, dan menu CLI |
