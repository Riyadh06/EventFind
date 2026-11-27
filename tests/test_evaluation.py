"""
Unit Test untuk Modul Evaluasi (tests/test_evaluation.py).
Memastikan perhitungan matematis Precision@K, Recall@K, F1-Score@K,
Average Precision (AP), dan MAP berfungsi presisi tanpa pembulatan palsu.
"""

import pytest
from evaluation.evaluator import (
    IREvaluator,
    average_precision_at_k,
    f1_score_at_k,
    precision_at_k,
    recall_at_k,
)
from evaluation.ground_truth import get_ground_truth


def test_precision_calculation():
    """Menguji perhitungan Precision@K dengan contoh terhitung manual."""
    retrieved = [1, 2, 3, 4, 5]
    relevant = {1, 3, 7, 9}
    # Retrieved in relevant: 1, 3 (2 dokumen relevan dari 5 yang di-retrieve)
    # P@5 = 2 / 5 = 0.4
    assert precision_at_k(retrieved, relevant, k=5) == 0.4
    assert precision_at_k(retrieved, relevant, k=2) == 0.5  # doc 1 relevan dari 2


def test_recall_calculation():
    """Menguji perhitungan Recall@K."""
    retrieved = [1, 2, 3, 4, 5]
    relevant = {1, 3, 7, 9}
    # Total relevan = 4
    # Relevan di retrieved = 1, 3 (2 dokumen)
    # R@5 = 2 / 4 = 0.5
    assert recall_at_k(retrieved, relevant, k=5) == 0.5


def test_f1_score_calculation():
    """Menguji perhitungan F1-Score harmonic mean."""
    p = 0.4
    r = 0.5
    # F1 = 2 * (0.4 * 0.5) / (0.4 + 0.5) = 0.4 / 0.9 = 0.4444...
    f1 = f1_score_at_k(p, r)
    assert pytest.approx(f1, 0.001) == 0.4444
    assert f1_score_at_k(0.0, 0.0) == 0.0


def test_average_precision_calculation():
    """
    Menguji perhitungan Average Precision (AP@K):
    Dokumen relevan: {1, 3} (total relevan = 2)
    Urutan retrieval: [1, 2, 3, 4, 5] (k=5)
    Rank 1: doc 1 (Relevan) -> P@1 = 1/1 = 1.0
    Rank 2: doc 2 (Tidak)
    Rank 3: doc 3 (Relevan) -> P@3 = 2/3 = 0.6667
    Rank 4: doc 4 (Tidak)
    Rank 5: doc 5 (Tidak)
    AP = (1.0 + 0.6667) / min(5, 2) = 1.6667 / 2 = 0.8333
    """
    retrieved = [1, 2, 3, 4, 5]
    relevant = {1, 3}
    ap = average_precision_at_k(retrieved, relevant, k=5)
    assert pytest.approx(ap, 0.001) == 0.8333


def test_ground_truth_integrity():
    """Menguji bahwa ground truth dataset berhasil dibangun dan memuat query relevan nyata."""
    gt = get_ground_truth(force_rebuild=True)
    assert len(gt) >= 5
    for query, relevant_set in gt.items():
        assert isinstance(relevant_set, set)
        assert len(relevant_set) > 0, f"Query '{query}' harus memiliki dokumen relevan di database"


def test_evaluator_end_to_end():
    """Menguji IREvaluator menjalankan evaluasi lengkap pada kedua model."""
    evaluator = IREvaluator()
    summary = evaluator.evaluate_all(k=10)

    assert "cosine" in summary
    assert "jaccard" in summary
    assert "detailed_per_query" in summary

    cos_summary = summary["cosine"]
    jac_summary = summary["jaccard"]

    # Pastikan metrik berada dalam batas valid (0.0 <= x <= 1.0)
    assert 0.0 <= cos_summary["map"] <= 1.0
    assert 0.0 <= jac_summary["map"] <= 1.0
    assert 0.0 <= cos_summary["mean_precision"] <= 1.0
    assert 0.0 <= jac_summary["mean_precision"] <= 1.0
    assert cos_summary["mean_latency_ms"] > 0
    assert jac_summary["mean_latency_ms"] > 0
