"""
CLI Runner untuk Evaluasi Performa Information Retrieval (EVENTFIND).
Menghitung Precision, Recall, F1-Score, dan MAP (Mean Average Precision)
untuk Cosine Similarity vs Jaccard Similarity.
Kelompok 10 - Penelusuran Informasi
"""

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from evaluation.evaluator import IREvaluator


def main():
    print("=" * 75)
    print("📊 EVALUASI PERFORMANSI INFORMATION RETRIEVAL (EVENTFIND)")
    print("=" * 75)

    evaluator = IREvaluator()
    summary = evaluator.evaluate_all(k=10)

    print("\n--- 1. HASIL DETAIL PER QUERY (TOP-10) ---")
    header = f"{'Query':<30} | {'Algoritma':<10} | {'P@10':<7} | {'R@10':<7} | {'F1@10':<7} | {'AP@10':<7} | {'Time (ms)':<9}"
    print("-" * len(header))
    print(header)
    print("-" * len(header))

    for item in summary["detailed_per_query"]:
        q_name = item["query"]
        cos = item["cosine"]
        jac = item["jaccard"]

        print(f"{q_name:<30} | {'Cosine':<10} | {cos['precision']:<7.4f} | {cos['recall']:<7.4f} | {cos['f1_score']:<7.4f} | {cos['average_precision']:<7.4f} | {cos['execution_time_ms']:<9.2f}")
        print(f"{'':<30} | {'Jaccard':<10} | {jac['precision']:<7.4f} | {jac['recall']:<7.4f} | {jac['f1_score']:<7.4f} | {jac['average_precision']:<7.4f} | {jac['execution_time_ms']:<9.2f}")
        print("-" * len(header))

    cos_sum = summary["cosine"]
    jac_sum = summary["jaccard"]

    print("\n--- 2. RINGKASAN PERBANDINGAN PERFORMA KESELURUHAN (MACRO AVERAGE) ---")
    summary_header = f"{'Metrik Evaluasi':<28} | {'Cosine Similarity (TF-IDF)':<26} | {'Jaccard Similarity':<20}"
    print("-" * len(summary_header))
    print(summary_header)
    print("-" * len(summary_header))
    print(f"{'MAP (Mean Average Precision)':<28} | {cos_sum['map']:<26.4f} | {jac_sum['map']:<20.4f}")
    print(f"{'Mean Precision@10':<28} | {cos_sum['mean_precision']:<26.4f} | {jac_sum['mean_precision']:<20.4f}")
    print(f"{'Mean Recall@10':<28} | {cos_sum['mean_recall']:<26.4f} | {jac_sum['mean_recall']:<20.4f}")
    print(f"{'Mean F1-Score@10':<28} | {cos_sum['mean_f1']:<26.4f} | {jac_sum['mean_f1']:<20.4f}")
    print(f"{'Mean Latency (Kecepatan)':<28} | {str(cos_sum['mean_latency_ms']) + ' ms':<26} | {str(jac_sum['mean_latency_ms']) + ' ms':<20}")
    print("-" * len(summary_header))

    print("\n💡 KESIMPULAN EVALUASI:")
    if cos_sum["map"] > jac_sum["map"]:
        diff_pct = ((cos_sum["map"] - jac_sum["map"]) / max(jac_sum["map"], 0.0001)) * 100
        print(f"👉 Cosine Similarity (TF-IDF) mengungguli Jaccard Similarity sebesar {diff_pct:.1f}% pada metrik MAP.")
        print("   Alasan: TF-IDF memperhitungkan bobot frekuensi term (TF) dan keunikan term langka (IDF),")
        print("   sedangkan Jaccard hanya menghitung keberadaan biner kata (set) tanpa bobot term.")
    else:
        print("👉 Jaccard Similarity memiliki keunggulan performa setara atau lebih tinggi.")

    print(f"👉 Rata-rata waktu pencarian: Cosine {cos_sum['mean_latency_ms']} ms, Jaccard {jac_sum['mean_latency_ms']} ms.")
    print("=" * 75)


if __name__ == "__main__":
    main()
