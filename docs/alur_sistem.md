# Penjelasan Alur Sistem Mini SIAKAD

Seluruh modul Admin, Mahasiswa, dan Dosen terintegrasi melalui database `mini_siakad`.

## 1. Alur Integrasi End-to-End (12 Langkah)

```mermaid
flowchart TD
    A["1. Admin buat Mahasiswa, Dosen, Mata Kuliah"] --> B["2. Admin buat Kelas Perkuliahan & tentukan Dosen"]
    B --> C["3. Admin atur Jadwal & Kapasitas Kelas"]
    C --> D["4. Mahasiswa login & lihat Kelas tersedia"]
    D --> E["5. Mahasiswa isi KRS"]
    E --> F["6. Sistem validasi duplikasi, bentrok jadwal & kapasitas"]
    F --> G["7. Dosen login & lihat Jadwal Mengajar"]
    G --> H["8. Dosen lihat Daftar Mahasiswa di kelasnya"]
    H --> I["9. Dosen input Kehadiran, Tugas, UTS, UAS"]
    I --> J["10. Sistem hitung NA & konversi Huruf A-E"]
    J --> K["11. Mahasiswa lihat Hasil Nilai"]
    K --> L["12. Mahasiswa lihat Transkrip & IPK"]
```

## 2. Rumus Penilaian & Konversi Nilai

Nilai akhir dihitung otomatis oleh `Nilai.hitung_nilai_akhir()`:

$$\text{NA} = (0.1 \times K) + (0.2 \times T) + (0.3 \times U) + (0.4 \times A)$$

Keterangan: `K` = Kehadiran, `T` = Tugas, `U` = UTS, `A` = UAS (rentang `0–100`).

Tabel konversi nilai huruf dan bobot mutu IPK:

| Rentang Nilai Akhir (NA) | Nilai Huruf | Bobot Mutu |
|---|---|---|
| `85.00 - 100.00` | `A` | `4.00` |
| `70.00 - 84.99` | `B` | `3.00` |
| `55.00 - 69.99` | `C` | `2.00` |
| `40.00 - 54.99` | `D` | `1.00` |
| `0.00 - 39.99` | `E` | `0.00` |

Perhitungan IPK dilakukan melalui `Nilai.hitung_ipk()`:

$$\text{IPK} = \frac{\sum (\text{Bobot Mutu}_i \times \text{SKS}_i)}{\sum \text{SKS}_i}$$

Hanya mata kuliah pada KRS aktif yang sudah memiliki nilai akhir yang dimasukkan ke dalam perhitungan IPK.
