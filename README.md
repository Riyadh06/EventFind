# 🎭 EVENTFIND — Mesin Pencari Agenda Event Kebudayaan dan Seni Hiburan

> **Tugas Akhir Mata Kuliah Penelusuran Informasi (Information Retrieval) 2026/2027**  
> **Kelompok 10**

---

## 📌 1. Deskripsi Proyek

**EVENTFIND** adalah *Vertical Search Engine* khusus untuk menelusuri agenda seni, kebudayaan, pameran, festival, dan seni hiburan di Indonesia. Sistem ini mengumpulkan informasi event secara otomatis (*web crawling*) dari berbagai situs resmi, menyimpannya ke database SQLite terstruktur, menjalankan tahapan prapemrosesan teks Bahasa Indonesia (PySastrawi), membangun struktur *Inverted Index*, serta membandingkan performa dua algoritma perankingan:

1. **Cosine Similarity** menggunakan pembobotan **TF-IDF (Term Frequency - Inverse Document Frequency)**.
2. **Jaccard Similarity** menggunakan pendekatan **himpunan token (*set-based*)**.

Kedua algoritma diuji dan dievaluasi pada korpus dokumen yang identik (329 dokumen nyata) menggunakan penilaian relevansi (*Ground Truth*) yang sebenarnya untuk menghasilkan metrik ilmiah: **Precision@K**, **Recall@K**, **F1-Score@K**, dan **MAP (Mean Average Precision)**.

---

## 🏗️ 2. Struktur Direktori Proyek

```text
eventfind/
│
├── app.py                      # Aplikasi GUI Streamlit utama (6 Halaman)
├── requirements.txt            # Daftar pustaka dependencies
├── README.md                   # Dokumentasi teknis proyek
├── .gitignore                  # Aturan file yang diabaikan git
│
├── config/
│   ├── __init__.py
│   └── settings.py             # Konfigurasi path, crawling, delay, dan IR
│
├── crawler/                    # Modul web scraping multi-sumber
│   ├── __init__.py
│   ├── base_crawler.py         # Abstract Base Crawler (session, header, polite delay)
│   ├── loket_crawler.py        # Crawler Loket.com (Discovery API + JSON-LD)
│   ├── eventbanget_crawler.py  # Crawler EventBanget.com (Sitemap parser + HTML)
│   ├── other_sources.py        # Crawler EventKampus (Musik, Pensi, Expo)
│   └── runner.py               # Orkestrator crawling & backup file mentah
│
├── preprocessing/              # Prapemrosesan teks Bahasa Indonesia
│   ├── __init__.py
│   ├── text_processor.py       # Case folding, cleaning, tokenization, stopword, Sastrawi cache
│   └── batch_processor.py      # Batch processor dokumen database ke processed_content
│
├── indexing/                   # Modul Inverted Index
│   ├── __init__.py
│   ├── indexer.py              # InvertedIndex: postings list, term frequency, token mapping
│   └── build_index_cli.py      # CLI runner pembuatan dan persistensi indeks JSON
│
├── retrieval/                  # Algoritma Information Retrieval
│   ├── __init__.py
│   ├── cosine_similarity.py    # VSM TF-IDF & Cosine Similarity
│   ├── jaccard_similarity.py   # Token Set Jaccard Similarity J(A, B) = |A ∩ B| / |A ∪ B|
│   ├── comparator.py           # Perbandingan berdampingan Cosine vs Jaccard
│   └── demo_retrieval.py       # CLI demo penelusuran live
│
├── evaluation/                 # Evaluasi Performa IR
│   ├── __init__.py
│   ├── ground_truth.py         # Ground Truth Relevance Judgments (5 query domain)
│   ├── evaluator.py            # Precision@K, Recall@K, F1@K, Average Precision, MAP
│   └── run_eval.py             # CLI runner benchmark evaluasi
│
├── database/                   # Manajemen Database SQLite
│   ├── __init__.py
│   └── db_manager.py           # DatabaseManager: CRUD, pencegahan duplikasi, context manager
│
├── components/                 # Komponen UI Streamlit
│   ├── __init__.py
│   ├── search_ui.py            # Event card component dengan link sumber asli
│   ├── comparison_ui.py        # Dual-column comparison view & ranking shifts
│   └── charts.py               # Visualisasi grafik interaktif Plotly
│
├── data/                       # Penyimpanan Data
│   ├── raw/                    # Cadangan JSON dokumen mentah hasil crawl
│   ├── processed/              # Ground truth JSON & indeks
│   │   └── index/              # inverted_index.json
│   └── database.db             # Database SQLite produksi (329 dokumen)
│
└── tests/                      # Suite Pengujian Otomatis (Pytest)
    ├── __init__.py
    ├── test_database.py        # Unit test SQLite & operasi CRUD
    ├── test_crawled_data.py    # Validasi kuantitas dataset (>= 300) & diversitas
    ├── test_preprocessing.py   # Unit test 5 tahap preprocessing & edge cases
    ├── test_processed_data.py  # Validasi teks terpreproses di database
    ├── test_indexing.py        # Unit test postings list, union/intersection search
    ├── test_retrieval.py       # Unit test Cosine, Jaccard formula, comparator
    ├── test_evaluation.py      # Unit test metrik P@K, R@K, F1, AP, MAP
    └── test_end_to_end.py      # Integrasi alur end-to-end seluruh sistem
```

---

## 🚀 3. Panduan Instalasi & Eksekusi

### A. Aktivasi Virtual Environment
Pastikan berada di folder project `eventfind`:
```powershell
cd "C:\MATERI KULIAH\SEMESTER 5\PI\eventfind"
.\venv\Scripts\Activate.ps1
```

### B. Menjalankan Aplikasi Web (Streamlit GUI)
Jalankan perintah berikut untuk membuka antarmuka GUI:
```powershell
.\venv\Scripts\streamlit.exe run app.py
```
Aplikasi dapat diakses langsung pada browser: **`http://localhost:8501`**

### C. Menjalankan Seluruh Pengujian (Pytest)
Untuk memverifikasi seluruh 41 unit test dan integration test:
```powershell
.\venv\Scripts\pytest -v
```

### D. Perintah Skrip CLI Tambahan
- **Jalankan Crawler:**
  ```powershell
  python crawler/runner.py
  ```
- **Jalankan Batch Preprocessing:**
  ```powershell
  python preprocessing/batch_processor.py
  ```
- **Bangun Inverted Index:**
  ```powershell
  python indexing/build_index_cli.py
  ```
- **Uji Penelusuran (Demo CLI):**
  ```powershell
  python retrieval/demo_retrieval.py
  ```
- **Jalankan Benchmark Evaluasi:**
  ```powershell
  python evaluation/run_eval.py
  ```

---

## 📊 4. Ringkasan Hasil Evaluasi Sistem

Evaluasi dihitung pada 329 dokumen nyata untuk 5 query standar dengan Ground Truth aktual:

| Metrik Evaluasi | Cosine Similarity (TF-IDF) | Jaccard Similarity | Keunggulan |
| :--- | :---: | :---: | :--- |
| **MAP (Mean Average Precision)** | **0.4941** | **0.2496** | **Cosine unggul +98.0%** |
| **Mean Precision@10** | **64.00%** | **36.00%** | **Cosine unggul +77.8%** |
| **Mean Recall@10** | **27.44%** | **14.53%** | **Cosine unggul +88.8%** |
| **Mean F1-Score@10** | **0.3068** | **0.1527** | **Cosine unggul +100.9%** |
| **Rata-rata Waktu Pencarian** | 2.67 ms | 0.97 ms | Sangat Cepat (< 3 ms) |

---

## 👥 5. Kelompok 10
- **Muhammad Isra’ Aulia		2408107010006**
- **Andre Alfaridzi			2408107010011**
- **Muhammad Riyadh			2408107010015**

