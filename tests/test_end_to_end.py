"""
End-to-End Integration Test untuk Sistem EVENTFIND.
Memvalidasi integrasi menyeluruh antar modul:
Database -> Preprocessing -> Inverted Index -> Cosine Retrieval -> Jaccard Retrieval -> Evaluator.
Kelompok 10 - Penelusuran Informasi
"""

import pytest
from database.db_manager import DatabaseManager
from evaluation.evaluator import IREvaluator
from indexing.indexer import InvertedIndex
from preprocessing.text_processor import default_preprocessor, preprocess_text
from retrieval.comparator import RetrievalComparator
from retrieval.cosine_similarity import CosineSimilarityModel
from retrieval.jaccard_similarity import JaccardSimilarityModel


def test_pipeline_integration_end_to_end():
    """Menguji aliran data end-to-end dari database hingga komparasi retrieval."""
    # 1. Database
    db = DatabaseManager()
    total_docs = db.get_total_documents()
    assert total_docs >= 300, f"Total dokumen minimal 300, aktual: {total_docs}"

    stats = db.get_statistics()
    assert stats["processed_count"] == total_docs, "Semua dokumen harus sudah terpreproses"
    assert len(stats["by_source"]) >= 2, "Harus memuat minimal 2 sumber website berbeda"

    # 2. Text Preprocessing
    sample_text = "FESTIVAL Tari Bali 2026 di https://loket.com!"
    tokens = preprocess_text(sample_text, return_tokens=True)
    assert isinstance(tokens, list)
    assert "festival" in tokens
    assert "tari" in tokens
    assert "bal" in tokens
    assert not any(bad in tokens for bad in ["https", "2026", "!"])

    # 3. Inverted Index
    indexer = InvertedIndex()
    loaded = indexer.load_index()
    if not loaded:
        indexer.build_index()
        indexer.save_index()
    assert indexer.total_docs == total_docs
    assert len(indexer.index) > 1000

    # 4. Cosine Similarity Model
    cosine_model = CosineSimilarityModel()
    cos_res = cosine_model.search("konser musik", top_k=5)
    assert cos_res["total_found"] > 0
    assert len(cos_res["results"]) <= 5
    assert cos_res["results"][0]["score"] > 0.0

    # 5. Jaccard Similarity Model
    jaccard_model = JaccardSimilarityModel(indexer=indexer)
    jac_res = jaccard_model.search("konser musik", top_k=5)
    assert jac_res["total_found"] > 0
    assert len(jac_res["results"]) <= 5
    assert jac_res["results"][0]["score"] > 0.0

    # 6. Comparator
    comparator = RetrievalComparator(cosine_model=cosine_model, jaccard_model=jaccard_model)
    comp_res = comparator.compare("konser musik", top_k=5)
    assert "comparison_table" in comp_res
    assert len(comp_res["comparison_table"]) > 0

    # 7. Evaluator
    evaluator = IREvaluator(cosine_model=cosine_model, jaccard_model=jaccard_model)
    eval_summary = evaluator.evaluate_all(k=10)
    assert eval_summary["cosine"]["map"] > 0.0
    assert eval_summary["jaccard"]["map"] > 0.0
    assert eval_summary["total_queries"] == 5
