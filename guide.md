# Panduan Proyek Capstone ETL

## Daftar Isi
- [Materi yang Telah Dipelajari](#materi-yang-telah-dipelajari)
- [Studi Kasus](#studi-kasus)
- [Kriteria Penilaian](#kriteria-penilaian)
  - [Kriteria 1: Modular ETL Pipeline](#kriteria-1-modular-etl-pipeline)
  - [Kriteria 2: Penyimpanan Data](#kriteria-2-penyimpanan-data)
  - [Kriteria 3: Unit Test](#kriteria-3-unit-test)
- [Tips & Trik](#tips--trik)
- [Instruksi Menjalankan Skrip](#instruksi-menjalankan-skrip)

## Materi yang Telah Dipelajari
1. Fondasi software engineering dengan Python (best practices, testing).
2. Berbagai jenis repositori data: flat file, relational DB, NoSQL.
3. Konsep dan implementasi ETL pipeline (extract, transform, load).
4. Automasi dengan Python (scheduling, pipeline automation).

## Studi Kasus
Anda adalah data engineer di perusahaan retail fashion. Setiap bulan ada rilis produk baru dan kompetitor muncul dengan strategi harga, promo, dll. Tim diminta melakukan riset harga dan produk kompetitor **Fashion Studio** (`https://fashion-studio.dicoding.dev`).

## Kriteria Penilaian
Setiap kriteria bernilai 0‑4 poin. Minimal 2 poin per kriteria diperlukan untuk lulus.

### Kriteria 1: Membuat ETL Pipeline dengan Prinsip Modular Code
- **Modularitas**: `extract.py`, `transform.py`, `load.py` berada di folder `utils/`.
- **Requirements**: `requirements.txt` disertakan.
- **Struktur proyek (contoh):**
```
submission-pemda/
├── utils/
│   ├── extract.py
│   ├── transform.py
│   └── load.py
├── tests/
│   ├── test_extract.py
│   ├── test_transform.py
│   └── test_load.py
├── main.py
├── requirements.txt
├── submission.txt
├── products.csv
└── google-sheets-api.json
```
- **Penilaian**:
  - *Reject*: Semua tahap tidak dipisah, tidak ada `requirements.txt`, atau tidak meng‑scrape data yang diminta.
  - *Basic*: Semua tahap terpisah, pipeline berjalan tanpa error.
  - *Skilled*: Menambahkan kolom `timestamp` pada tahap extract.
  - *Advanced*: Menambahkan error handling pada setiap fungsi.

### Kriteria 2: Menyimpan Data dalam Repositori Data
Data harus disimpan di **salah satu** dari:
- Flat file (CSV)
- Google Sheets (akses edit untuk semua reviewer)
- PostgreSQL

Jika menyimpan di lebih dari satu repositori, dapat memperoleh poin tambahan.

### Kriteria 3: Menerapkan Unit Test
- Semua file test berada di folder `tests/`.
- Minimal coverage 20 % untuk *Basic*, 50‑79 % untuk *Skilled*, 80‑100 % untuk *Advanced*.
- Gunakan `pytest` dan `pytest-cov`.

## Tips & Trik
- **Scraping harga**: Perhatikan perbedaan tag HTML antara `Price Unavailable` dan `$xxx`.
- **Transformasi umum**:
  - `.replace()`
  - `.str.extract()`
  - `.strip()`
  - `.drop_duplicates()`
  - `.dropna()`
- **Error handling**: Lihat contoh di modul `utils.extract`.
- **Dependencies** (tambahkan ke `requirements.txt`):
```
python-crontab~=3.2
sqlalchemy~=2.0
psycopg2-binary~=2.9
pandas~=2.2
requests~=2.32
beautifulsoup4~=4.12
google-auth~=2.36
google-api-python-client~=2.152
pytest-cov~=6.0
```

## Instruksi Menjalankan Skrip
```bash
# Menjalankan pipeline
python3 main.py

# Menjalankan unit test
python3 -m pytest tests

# Mengukur coverage
coverage run -m pytest tests
```

**Catatan**: Pastikan file `submission.txt` berisi petunjuk menjalankan pipeline, unit test, dan coverage, serta tautan Google Sheets jika digunakan. Jangan meng‑ZIP berkas ZIP di dalam ZIP.

---

*Dokumen ini telah diperbarui untuk memperbaiki struktur, konsistensi heading, dan menambahkan Table of Contents.*
