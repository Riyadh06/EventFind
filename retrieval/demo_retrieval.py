"""
Demo CLI untuk menguji Retrieval Cosine Similarity dan Jaccard Similarity pada data nyata.
"""

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from retrieval.comparator import RetrievalComparator


def demo():
    print("=" * 70)
    print("🔍 MENGUJI ALGORITMA RETRIEVAL EVENTFIND PADA DATASET REAL (329 DOKUMEN)")
    print("=" * 70)

    comparator = RetrievalComparator()
    test_queries = [
        "konser musik jazz festival",
        "pameran seni lukis budaya",
        "pentas seni tari tradisional",
    ]

    for q in test_queries:
        print(f"\n========================================================")
        print(f"QUERY: \"{q}\"")
        print(f"========================================================")

        res = comparator.compare(q, top_k=5)
        print(f"Query Terproses : {res['processed_query']}")
        print(f"Overlap Top-5   : {res['overlap_count']}/5 ({res['overlap_percentage']}%)")
        print(f"Waktu Cosine    : {res['cosine_data']['execution_time_ms']} ms (Ditemukan: {res['cosine_data']['total_found']})")
        print(f"Waktu Jaccard   : {res['jaccard_data']['execution_time_ms']} ms (Ditemukan: {res['jaccard_data']['total_found']})")

        print("\n--- TOP-3 HASIL COSINE SIMILARITY (TF-IDF) ---")
        for doc in res["cosine_data"]["results"][:3]:
            print(f"  #{doc['rank']} [Skor: {doc['score']:.4f}] {doc['title']} ({doc['source_name']})")
            print(f"     Lokasi: {doc['event_location']} | Kategori: {doc['category']}")

        print("\n--- TOP-3 HASIL JACCARD SIMILARITY (TOKEN SET) ---")
        for doc in res["jaccard_data"]["results"][:3]:
            print(f"  #{doc['rank']} [Skor: {doc['score']:.4f}] {doc['title']} ({doc['source_name']})")
            print(f"     Lokasi: {doc['event_location']} | Kategori: {doc['category']}")

        print("\n--- PERBANDINGAN RANKING BERDAMPINGAN ---")
        for row in res["comparison_table"][:5]:
            print(f"  - Doc #{row['doc_id']} | Cosine: #{row['cosine_rank']} ({row['cosine_score']:.4f}) | Jaccard: #{row['jaccard_rank']} ({row['jaccard_score']:.4f}) -> {row['status']}")

    print("\n" + "=" * 70)
    print("✅ PENGUJIAN RETRIEVAL DATASET NYATA SELESAI DENGAN SUKSES!")
    print("=" * 70)


if __name__ == "__main__":
    demo()
