-- Skema Database Mini SIAKAD (MySQL / MariaDB XAMPP)
-- Catatan: Skrip ini bersifat non-destruktif (tidak menghapus database atau tabel yang sudah ada).

CREATE DATABASE IF NOT EXISTS `mini_siakad`
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

USE `mini_siakad`;

CREATE TABLE IF NOT EXISTS `users` (
  `id` bigint(20) unsigned NOT NULL AUTO_INCREMENT,
  `username` varchar(50) NOT NULL,
  `password_hash` varchar(255) NOT NULL,
  `role` enum('admin','dosen','mahasiswa') NOT NULL,
  `nama` varchar(100) DEFAULT NULL,
  `is_active` tinyint(1) NOT NULL DEFAULT 1,
  `created_at` timestamp NOT NULL DEFAULT current_timestamp(),
  `updated_at` timestamp NOT NULL DEFAULT current_timestamp() ON UPDATE current_timestamp(),
  PRIMARY KEY (`id`),
  UNIQUE KEY `username` (`username`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS `mahasiswa` (
  `id` bigint(20) unsigned NOT NULL AUTO_INCREMENT,
  `user_id` bigint(20) unsigned NOT NULL,
  `nim` varchar(20) NOT NULL,
  `nama` varchar(100) NOT NULL,
  `prodi` varchar(100) NOT NULL,
  `angkatan` year(4) NOT NULL,
  `created_at` timestamp NOT NULL DEFAULT current_timestamp(),
  PRIMARY KEY (`id`),
  UNIQUE KEY `user_id` (`user_id`),
  UNIQUE KEY `nim` (`nim`),
  CONSTRAINT `fk_mahasiswa_user` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS `dosen` (
  `id` bigint(20) unsigned NOT NULL AUTO_INCREMENT,
  `user_id` bigint(20) unsigned NOT NULL,
  `nidn` varchar(20) NOT NULL,
  `nama` varchar(100) NOT NULL,
  `prodi` varchar(100) NOT NULL,
  `created_at` timestamp NOT NULL DEFAULT current_timestamp(),
  PRIMARY KEY (`id`),
  UNIQUE KEY `user_id` (`user_id`),
  UNIQUE KEY `nidn` (`nidn`),
  CONSTRAINT `fk_dosen_user` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS `mata_kuliah` (
  `id` bigint(20) unsigned NOT NULL AUTO_INCREMENT,
  `kode_mk` varchar(20) NOT NULL,
  `nama_mk` varchar(120) NOT NULL,
  `sks` tinyint(3) unsigned NOT NULL,
  `created_at` timestamp NOT NULL DEFAULT current_timestamp(),
  PRIMARY KEY (`id`),
  UNIQUE KEY `kode_mk` (`kode_mk`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS `kelas_kuliah` (
  `id` bigint(20) unsigned NOT NULL AUTO_INCREMENT,
  `kode_kelas` varchar(20) NOT NULL,
  `mata_kuliah_id` bigint(20) unsigned NOT NULL,
  `dosen_id` bigint(20) unsigned NOT NULL,
  `nama_kelas` varchar(30) NOT NULL,
  `semester` enum('Ganjil','Genap','Pendek') NOT NULL,
  `tahun_ajaran` varchar(9) NOT NULL,
  `kapasitas` smallint(5) unsigned NOT NULL,
  `created_at` timestamp NOT NULL DEFAULT current_timestamp(),
  PRIMARY KEY (`id`),
  UNIQUE KEY `uq_kelas_periode` (`kode_kelas`,`semester`,`tahun_ajaran`),
  KEY `fk_kelas_mk` (`mata_kuliah_id`),
  KEY `fk_kelas_dosen` (`dosen_id`),
  CONSTRAINT `fk_kelas_dosen` FOREIGN KEY (`dosen_id`) REFERENCES `dosen` (`id`) ON UPDATE CASCADE,
  CONSTRAINT `fk_kelas_mk` FOREIGN KEY (`mata_kuliah_id`) REFERENCES `mata_kuliah` (`id`) ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS `jadwal` (
  `id` bigint(20) unsigned NOT NULL AUTO_INCREMENT,
  `kelas_id` bigint(20) unsigned NOT NULL,
  `hari` enum('Senin','Selasa','Rabu','Kamis','Jumat','Sabtu','Minggu') NOT NULL,
  `jam_mulai` time NOT NULL,
  `jam_selesai` time NOT NULL,
  `ruangan` varchar(50) NOT NULL,
  PRIMARY KEY (`id`),
  KEY `fk_jadwal_kelas` (`kelas_id`),
  KEY `idx_jadwal_hari_jam` (`hari`,`jam_mulai`,`jam_selesai`),
  CONSTRAINT `fk_jadwal_kelas` FOREIGN KEY (`kelas_id`) REFERENCES `kelas_kuliah` (`id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `chk_jadwal_jam` CHECK (`jam_selesai` > `jam_mulai`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS `krs` (
  `id` bigint(20) unsigned NOT NULL AUTO_INCREMENT,
  `mahasiswa_id` bigint(20) unsigned NOT NULL,
  `kelas_id` bigint(20) unsigned NOT NULL,
  `tanggal_pengambilan` datetime NOT NULL DEFAULT current_timestamp(),
  `status` enum('diambil','batal') NOT NULL DEFAULT 'diambil',
  PRIMARY KEY (`id`),
  UNIQUE KEY `uq_krs_mahasiswa_kelas` (`mahasiswa_id`,`kelas_id`),
  KEY `idx_krs_kelas_status` (`kelas_id`,`status`),
  CONSTRAINT `fk_krs_kelas` FOREIGN KEY (`kelas_id`) REFERENCES `kelas_kuliah` (`id`) ON UPDATE CASCADE,
  CONSTRAINT `fk_krs_mahasiswa` FOREIGN KEY (`mahasiswa_id`) REFERENCES `mahasiswa` (`id`) ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS `nilai` (
  `id` bigint(20) unsigned NOT NULL AUTO_INCREMENT,
  `krs_id` bigint(20) unsigned NOT NULL,
  `kehadiran` decimal(5,2) NOT NULL DEFAULT 0.00,
  `tugas` decimal(5,2) NOT NULL DEFAULT 0.00,
  `uts` decimal(5,2) NOT NULL DEFAULT 0.00,
  `uas` decimal(5,2) NOT NULL DEFAULT 0.00,
  `nilai_akhir` decimal(5,2) NOT NULL DEFAULT 0.00,
  `nilai_huruf` char(1) DEFAULT NULL,
  `updated_at` timestamp NOT NULL DEFAULT current_timestamp() ON UPDATE current_timestamp(),
  PRIMARY KEY (`id`),
  UNIQUE KEY `krs_id` (`krs_id`),
  CONSTRAINT `fk_nilai_krs` FOREIGN KEY (`krs_id`) REFERENCES `krs` (`id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `chk_nilai_kehadiran` CHECK (`kehadiran` between 0 and 100),
  CONSTRAINT `chk_nilai_tugas` CHECK (`tugas` between 0 and 100),
  CONSTRAINT `chk_nilai_uts` CHECK (`uts` between 0 and 100),
  CONSTRAINT `chk_nilai_uas` CHECK (`uas` between 0 and 100),
  CONSTRAINT `chk_nilai_akhir` CHECK (`nilai_akhir` between 0 and 100)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
