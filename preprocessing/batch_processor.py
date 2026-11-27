"""
Batch Preprocessor untuk EVENTFIND
Memproses seluruh dokumen event di database SQLite menggunakan Sastrawi & caching,
serta menyimpan hasil prapemrosesan ke kolom processed_content.
Kelompok 10 - Penelusuran Informasi
"""

import sys
import time
from pathlib import Path

# Setup path agar dapat dipanggil langsung dari terminal
PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from database.db_manager import DatabaseManager
from preprocessing.text_processor import default_preprocessor


def process_all_database_documents(db_manager: DatabaseManager) -> int:
    """Memproses semua dokumen yang belum memiliki processed_content di database."""
    unprocessed = db_manager.get_unprocessed_documents()
    total_unprocessed = len(unprocessed)

    print("=" * 60)
    print("🧹 MEMULAI BATCH PREPROCESSING DOKUMEN (EVENTFIND)")
    print(f"Total Dokumen Menunggu Preprocessing: {total_unprocessed}")
    print("=" * 60)

    if total_unprocessed == 0:
        print("✅ Seluruh dokumen sudah dipreprocessing sebelumnya!")
        return 0

    start_time = time.time()
    processed_count = 0

    for i, doc in enumerate(unprocessed, 1):
        doc_id = doc["id"]
        title = doc.get("title", "")
        content = doc.get("content", "")
        category = doc.get("category", "")
        location = doc.get("event_location", "")
        performers = doc.get("performers", "")

        # Jalankan preprocessing lengkap
        processed_text = default_preprocessor.preprocess_document(
            title=title,
            content=content,
            category=category,
            location=location,
            performers=performers,
        )

        db_manager.update_processed_content(doc_id, processed_text)
        processed_count += 1

        if i % 50 == 0 or i == total_unprocessed:
            elapsed = time.time() - start_time
            print(f"[{i}/{total_unprocessed}] Dokumen berhasil diproses ({elapsed:.1f} detik)...")

    total_time = time.time() - start_time
    print("\n" + "=" * 60)
    print("🏁 PREPROCESSING SELESAI")
    print(f"Total Dokumen Diproses : {processed_count}")
    print(f"Waktu Total Eksekusi   : {total_time:.2f} detik")
    print(f"Rata-rata Kecepatan    : {processed_count / max(total_time, 0.001):.1f} dok/detik")
    print(f"Jumlah Kata Unik di Cache: {len(default_preprocessor.stem_cache)}")
    print("=" * 60)

    stats = db_manager.get_statistics()
    print(f"Status Database Kini: {stats['processed_count']} / {stats['total']} dokumen siap diindeks!")

    return processed_count


if __name__ == "__main__":
    db = DatabaseManager()
    process_all_database_documents(db)
