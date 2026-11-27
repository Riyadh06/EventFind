"""
CLI Runner untuk membangun dan menyimpan Inverted Index dari database event.
"""

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from indexing.indexer import InvertedIndex


def main():
    indexer = InvertedIndex()
    stats = indexer.build_index()
    saved_path = indexer.save_index()

    print("=" * 60)
    print("📚 PEMBANGUNAN INVERTED INDEX EVENTFIND SELESAI")
    print("=" * 60)
    print(f"File Indeks Disimpan Ke: {saved_path}")
    print("Statistik:")
    for k, v in stats.items():
        print(f"  - {k}: {v}")

    print("\nContoh Postings List Term Kunci Event:")
    sample_terms = [
        "festival", "konser", "musik", "budaya", "seni", "tari",
        "pameran", "bazaar", "teater", "jakarta", "bandung", "jogja", "bali"
    ]
    for term in sample_terms:
        postings = indexer.get_postings(term)
        print(f"  - '{term}': {len(postings)} dokumen -> {postings[:8]}...")
    print("=" * 60)


if __name__ == "__main__":
    main()
