"""
Crawler Runner untuk EVENTFIND
Mengkoordinasikan eksekusi seluruh modul crawler (Loket, EventBanget, OtherSources),
menyimpan data mentah ke data/raw/, menyaring duplikasi, dan menyimpan dokumen ke database SQLite.
Kelompok 10 - Penelusuran Informasi
"""

import json
import sys
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List

# Menambahkan root project ke sys.path agar impor absolut berfungsi saat dipanggil langsung
PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from config.settings import DB_PATH, RAW_DATA_DIR
from crawler.eventbanget_crawler import EventBangetCrawler
from crawler.loket_crawler import LoketCrawler
from crawler.other_sources import OtherSourcesCrawler
from database.db_manager import DatabaseManager


def save_raw_backup(documents: List[Dict[str, Any]], source_prefix: str) -> Path:
    """Menyimpan data mentah hasil crawling ke format JSON di direktori data/raw/."""
    RAW_DATA_DIR.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    file_path = RAW_DATA_DIR / f"raw_{source_prefix}_{timestamp}.json"
    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(documents, f, ensure_ascii=False, indent=2)
    return file_path


def run_all_crawlers(db_manager: DatabaseManager, target_total: int = 300) -> Dict[str, Any]:
    """
    Menjalankan seluruh crawler secara berurutan hingga target dokumen terpenuhi.
    Mengembalikan laporan statistik proses crawling.
    """
    print("=" * 60)
    print("🚀 MEMULAI PROSES CRAWLING EVENT REAL (EVENTFIND)")
    print(f"🎯 Target Pengumpulan Minimal: {target_total} dokumen")
    print("=" * 60)

    stats = {
        "sources": {},
        "total_inserted": 0,
        "total_skipped_existing": 0,
        "database_total_after": 0,
    }

    crawlers = [
        ("Loket.com", LoketCrawler(), 260),
        ("EventBanget", EventBangetCrawler(), 50),
        ("EventKampus", OtherSourcesCrawler(), 150),
    ]

    for name, crawler_instance, max_limit in crawlers:
        current_db_total = db_manager.get_total_documents()
        if current_db_total >= target_total:
            print(f"\n✅ Target total ({target_total} dokumen) sudah tercapai! Total di DB: {current_db_total}")
            break

        print(f"\nMenjalankan Crawler untuk: {name}...")
        docs = crawler_instance.crawl(max_documents=max_limit)

        if docs:
            # Simpan backup data mentah
            safe_prefix = name.lower().replace(".", "_").replace(" ", "_")
            raw_path = save_raw_backup(docs, safe_prefix)
            print(f"📁 Data mentah disimpan ke: {raw_path}")

            # Masukkan ke database dengan pencegahan duplikasi
            inserted, skipped = db_manager.insert_documents_bulk(docs)
            stats["sources"][name] = {
                "crawled": len(docs),
                "inserted": inserted,
                "skipped_existing": skipped,
            }
            stats["total_inserted"] += inserted
            stats["total_skipped_existing"] += skipped
            print(f"📊 {name}: {len(docs)} dikumpulkan -> {inserted} dokumen baru disimpan, {skipped} duplikat dilewati.")
        else:
            print(f"⚠️ {name}: Tidak ada dokumen yang berhasil dikumpulkan.")
            stats["sources"][name] = {"crawled": 0, "inserted": 0, "skipped_existing": 0}

    stats["database_total_after"] = db_manager.get_total_documents()

    print("\n" + "=" * 60)
    print("🏁 HASIL AKHIR CRAWLING EVENT")
    print(f"Total Dokumen Baru Disimpan   : {stats['total_inserted']}")
    print(f"Total Dokumen Duplikat Dilewati: {stats['total_skipped_existing']}")
    print(f"Total Dokumen di Database Kini : {stats['database_total_after']}")
    print("Rincian Sumber:")
    for src, s_data in stats["sources"].items():
        print(f"  - {src}: {s_data['crawled']} dikumpulkan ({s_data['inserted']} baru)")
    print("=" * 60)

    return stats


if __name__ == "__main__":
    db = DatabaseManager(DB_PATH)
    run_all_crawlers(db, target_total=300)
