# Capstone Project: ETL Pipeline (Fashion Studio Competitor)

Repositori ini berisi implementasi proyek Capstone ETL (Extract, Transform, Load) modular menggunakan Python untuk mengikis data produk kompetitor dari **Fashion Studio** (https://fashion-studio.dicoding.dev), membersihkannya, dan menyimpannya ke beberapa repositori data.

---

## 1. Struktur Proyek (Modular Code)

Proyek ini dirancang secara modular (Kriteria 1 - Advanced) dengan struktur folder sebagai berikut:

```text
capstoneProject/
├── utils/
│   ├── extract.py      # Tahap Ekstraksi (Scraping & Penambahan Timestamp)
│   ├── transform.py    # Tahap Pembersihan & Transformasi Data (Pandas)
│   └── load.py         # Tahap Penyimpanan Data (CSV, Sheets, PostgreSQL)
├── tests/
│   ├── test_extract.py # Unit Test modul Ekstraksi
│   ├── test_transform.py # Unit Test modul Transformasi (Ejaan Benar)
│   └── test_load.py      # Unit Test modul Penyimpanan (Mocked)
├── main.py             # Orchestrator / Entry Point Utama Pipeline
├── requirements.txt    # Daftar Dependensi Python
└── readme.md      # Laporan ringkas status eksekusi & petunjuk pengujian
```

---

## 2. Fitur Utama

- **Ekstraksi Lengkap**: Mengambil data dari seluruh 50 halaman (1000 produk mentah) dengan logic retry otomatis jika koneksi gagal (Advanced).
- **Transformasi Bersih**:
  - Mengonversi harga dari USD ke Rupiah (kurs Rp16.000).
  - Membersihkan kolom `Rating` ke float (menghapus format "4.8 / 5" atau "Invalid Rating").
  - Mengambil angka saja pada kolom `Colors` (contoh: "3 Colors" -> 3).
  - Menghapus prefix "Size: " dan "Gender: ".
  - Menghapus data duplikat, baris bernilai null, serta produk tidak valid seperti "Unknown Product".
- **3 Repositori Penyimpanan (Kriteria 2 - Advanced)**:
  - Menyimpan data bersih secara lokal ke file `products.csv`.
  - Menyimpan data ke database PostgreSQL (Docker) pada container `postgres17`.
  - Mengunggah data ke Google Sheets menggunakan Google Service Account (`google-sheets-api.json`).
- **Validasi Pengujian (Kriteria 3 - Advanced)**:
  - Unit testing komprehensif menggunakan `pytest` dengan cakupan _code coverage_ sebesar **86%**.

---

## 3. Petunjuk Instalasi & Persiapan

### A. Persiapan Virtual Environment

```bash
# Membuat virtual environment
python3 -m venv .env

# Mengaktifkan virtual environment
source .env/bin/activate

# Menginstal seluruh dependensi
pip install -r requirements.txt
```

### B. Menjalankan Docker PostgreSQL (Kriteria 2)

Pastikan container PostgreSQL Anda aktif dan database `appdb` telah dibuat:

```bash
docker exec -it postgres17 psql -U postgres -c "CREATE DATABASE appdb;"
```

---

## 4. Cara Penggunaan & Pengujian

### A. Menjalankan Pipeline ETL

```bash
.env/bin/python3 main.py
```

### B. Menjalankan Unit Test

```bash
.env/bin/python3 -m pytest tests/
```

### C. Mengukur Code Coverage

```bash
.env/bin/coverage run -m pytest tests/
.env/bin/coverage report -m
```
