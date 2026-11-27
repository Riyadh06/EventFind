"""
Evaluator Module untuk EVENTFIND
Menghitung metrik Information Retrieval standar:
1. Precision@K
2. Recall@K
3. F1-Score@K
4. MAP (Mean Average Precision)
5. Waktu eksekusi rata-rata
Kelompok 10 - Penelusuran Informasi
"""

import time
from typing import Any, Dict, List, Optional, Set

import numpy as np

from evaluation.ground_truth import EVALUATION_QUERIES, get_ground_truth
from retrieval.cosine_similarity import CosineSimilarityModel
from retrieval.jaccard_similarity import JaccardSimilarityModel


def precision_at_k(retrieved: List[int], relevant: Set[int], k: int = 10) -> float:
    """
    Menghitung Precision@K:
    Proporsi dokumen relevan di antara K dokumen teratas yang ditemukan.
    P@K = |Retrieved_K ∩ Relevant| / K
    """
    if k <= 0:
        return 0.0
    top_k_retrieved = retrieved[:k]
    if not top_k_retrieved:
        return 0.0
    relevant_retrieved = sum(1 for doc_id in top_k_retrieved if doc_id in relevant)
    return relevant_retrieved / k


def recall_at_k(retrieved: List[int], relevant: Set[int], k: int = 10) -> float:
    """
    Menghitung Recall@K:
    Proporsi dokumen relevan yang berhasil ditemukan dalam K hasil teratas
    dibandingkan dengan total dokumen relevan yang sebenarnya ada di korpus.
    R@K = |Retrieved_K ∩ Relevant| / |Relevant|
    """
    if not relevant:
        return 0.0
    top_k_retrieved = retrieved[:k]
    relevant_retrieved = sum(1 for doc_id in top_k_retrieved if doc_id in relevant)
    return relevant_retrieved / len(relevant)


def f1_score_at_k(precision: float, recall: float) -> float:
    """
    Menghitung Harmonic Mean antara Precision dan Recall:
    F1 = 2 * (P * R) / (P + R)
    """
    if precision + recall == 0.0:
        return 0.0
    return (2.0 * precision * recall) / (precision + recall)


def average_precision_at_k(retrieved: List[int], relevant: Set[int], k: int = 10) -> float:
    """
    Menghitung Average Precision (AP@K):
    Rata-rata precision pada setiap peringkat di mana dokumen relevan ditemukan.
    AP@K = (1 / min(K, |Relevant|)) * sum(P@i * rel(i)) untuk i=1..K
    """
    if not relevant or k <= 0:
        return 0.0

    top_k_retrieved = retrieved[:k]
    if not top_k_retrieved:
        return 0.0

    running_relevant_count = 0
    precision_sum = 0.0

    for i, doc_id in enumerate(top_k_retrieved, 1):
        if doc_id in relevant:
            running_relevant_count += 1
            precision_at_i = running_relevant_count / i
            precision_sum += precision_at_i

    normalization_factor = min(k, len(relevant))
    return precision_sum / normalization_factor if normalization_factor > 0 else 0.0


class IREvaluator:
    """Evaluator komprehensif untuk membandingkan model IR pada query ground truth."""

    def __init__(
        self,
        cosine_model: Optional[CosineSimilarityModel] = None,
        jaccard_model: Optional[JaccardSimilarityModel] = None,
        ground_truth: Optional[Dict[str, Set[int]]] = None,
    ):
        self.cosine_model = cosine_model if cosine_model else CosineSimilarityModel()
        self.jaccard_model = jaccard_model if jaccard_model else JaccardSimilarityModel()
        self.ground_truth = ground_truth if ground_truth else get_ground_truth()

    def evaluate_query(
        self,
        query: str,
        relevant_ids: Set[int],
        k: int = 10,
    ) -> Dict[str, Any]:
        """Mengevaluasi satu query pada kedua algoritma Cosine dan Jaccard."""
        # 1. Evaluasi Cosine
        cos_res = self.cosine_model.search(query, top_k=k)
        cos_ids = [doc["doc_id"] for doc in cos_res["results"]]
        cos_p = precision_at_k(cos_ids, relevant_ids, k=k)
        cos_r = recall_at_k(cos_ids, relevant_ids, k=k)
        cos_f1 = f1_score_at_k(cos_p, cos_r)
        cos_ap = average_precision_at_k(cos_ids, relevant_ids, k=k)

        # 2. Evaluasi Jaccard
        jac_res = self.jaccard_model.search(query, top_k=k)
        jac_ids = [doc["doc_id"] for doc in jac_res["results"]]
        jac_p = precision_at_k(jac_ids, relevant_ids, k=k)
        jac_r = recall_at_k(jac_ids, relevant_ids, k=k)
        jac_f1 = f1_score_at_k(jac_p, jac_r)
        jac_ap = average_precision_at_k(jac_ids, relevant_ids, k=k)

        return {
            "query": query,
            "relevant_count": len(relevant_ids),
            "k": k,
            "cosine": {
                "retrieved_count": len(cos_ids),
                "precision": round(cos_p, 4),
                "recall": round(cos_r, 4),
                "f1_score": round(cos_f1, 4),
                "average_precision": round(cos_ap, 4),
                "execution_time_ms": cos_res["execution_time_ms"],
            },
            "jaccard": {
                "retrieved_count": len(jac_ids),
                "precision": round(jac_p, 4),
                "recall": round(jac_r, 4),
                "f1_score": round(jac_f1, 4),
                "average_precision": round(jac_ap, 4),
                "execution_time_ms": jac_res["execution_time_ms"],
            },
        }

    def evaluate_all(self, k: int = 10) -> Dict[str, Any]:
        """
        Menjalankan evaluasi menyeluruh pada seluruh query standar dan
        menghitung Mean Average Precision (MAP) serta metrik rata-rata lainnya.
        """
        detailed_results = []
        cos_aps = []
        jac_aps = []
        cos_precisions = []
        jac_precisions = []
        cos_recalls = []
        jac_recalls = []
        cos_f1s = []
        jac_f1s = []
        cos_times = []
        jac_times = []

        for q in EVALUATION_QUERIES:
            relevant_ids = self.ground_truth.get(q, set())
            eval_res = self.evaluate_query(q, relevant_ids, k=k)
            detailed_results.append(eval_res)

            cos_aps.append(eval_res["cosine"]["average_precision"])
            jac_aps.append(eval_res["jaccard"]["average_precision"])

            cos_precisions.append(eval_res["cosine"]["precision"])
            jac_precisions.append(eval_res["jaccard"]["precision"])

            cos_recalls.append(eval_res["cosine"]["recall"])
            jac_recalls.append(eval_res["jaccard"]["recall"])

            cos_f1s.append(eval_res["cosine"]["f1_score"])
            jac_f1s.append(eval_res["jaccard"]["f1_score"])

            cos_times.append(eval_res["cosine"]["execution_time_ms"])
            jac_times.append(eval_res["jaccard"]["execution_time_ms"])

        # Hitung Mean Average Precision (MAP)
        cosine_map = float(np.mean(cos_aps)) if cos_aps else 0.0
        jaccard_map = float(np.mean(jac_aps)) if jac_aps else 0.0

        summary = {
            "k": k,
            "total_queries": len(detailed_results),
            "cosine": {
                "map": round(cosine_map, 4),
                "mean_precision": round(float(np.mean(cos_precisions)), 4),
                "mean_recall": round(float(np.mean(cos_recalls)), 4),
                "mean_f1": round(float(np.mean(cos_f1s)), 4),
                "mean_latency_ms": round(float(np.mean(cos_times)), 2),
            },
            "jaccard": {
                "map": round(jaccard_map, 4),
                "mean_precision": round(float(np.mean(jac_precisions)), 4),
                "mean_recall": round(float(np.mean(jac_recalls)), 4),
                "mean_f1": round(float(np.mean(jac_f1s)), 4),
                "mean_latency_ms": round(float(np.mean(jac_times)), 2),
            },
            "detailed_per_query": detailed_results,
        }

        return summary
