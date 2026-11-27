# 🎭 EVENTFIND — Mesin Pencari Agenda Event Kebudayaan dan Seni Hiburan

> **Tugas Akhir Mata Kuliah Penelusuran Informasi (Information Retrieval) 2026/2027**  
> **Kelompok 10**

---

## 🚀 Panduan Cepat Menjalankan Aplikasi

### Cara 1: Menggunakan File Batch (Paling Praktis)
Cukup **klik dua kali (*double click*)** file:
👉 **`run_app.bat`** di dalam folder `UAS`.

Browser Anda akan otomatis terbuka dan menampilkan aplikasi EVENTFIND pada alamat:
`http://localhost:8501`

---

### Cara 2: Melalui Terminal (PowerShell / Command Prompt)

1. Buka terminal di folder project:
   ```powershell
   cd "C:\MATERI KULIAH\SEMESTER 5\PI\UAS"
   ```

2. Jalankan aplikasi Streamlit:
   ```powershell
   .\venv\Scripts\python.exe -m streamlit run app.py
   ```
   *atau:*
   ```powershell
   .\venv\Scripts\streamlit.exe run app.py
   ```

3. Buka browser dan kunjungi:
   👉 **`http://localhost:8501`**

---

## 🧪 Menjalankan Pengujian (Pytest)
Untuk memverifikasi seluruh 41 unit & integration test:
```powershell
cd "C:\MATERI KULIAH\SEMESTER 5\PI\UAS"
.\venv\Scripts\pytest -v
```
*atau klik dua kali file `run_tests.bat`.*

---

## 📊 Ringkasan Hasil Evaluasi Sistem (Ground Truth 329 Dokumen)

| Metrik Evaluasi | Cosine Similarity (TF-IDF) | Jaccard Similarity | Keunggulan |
| :--- | :---: | :---: | :--- |
| **MAP (Mean Average Precision)** | **0.4941** | **0.2496** | **Cosine unggul +98.0%** |
| **Mean Precision@10** | **64.00%** | **36.00%** | **Cosine unggul +77.8%** |
| **Mean Recall@10** | **27.44%** | **14.53%** | **Cosine unggul +88.8%** |
| **Mean F1-Score@10** | **0.3068** | **0.1527** | **Cosine unggul +100.9%** |
| **Rata-rata Waktu Pencarian** | 2.67 ms | 0.97 ms | Sangat Cepat (< 3 ms) |
