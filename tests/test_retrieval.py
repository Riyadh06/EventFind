"""
Unit Test untuk Modul Information Retrieval (tests/test_retrieval.py).
Menguji perankingan Cosine Similarity (TF-IDF), Jaccard Similarity (Token Set),
pengecualian skor nol, serta fungsi perbandingan ranking (RetrievalComparator).
"""

import pytest
from retrieval.comparator import RetrievalComparator
from retrieval.cosine_similarity import CosineSimilarityModel
from retrieval.jaccard_similarity import JaccardSimilarityModel


@pytest.fixture(scope="module")
def sample_retrieval_corpus():
    """Korpus pengujian terkontrol untuk evaluasi retrieval."""
    return [
        {
            "id": 1,
            "title": "Festival Tari Tradisional Bali",
            "content": "Pertunjukan seni tari kecak dan barong di Ubud Bali.",
            "processed_content": "festival tari tari tradisional bali seni tari kecak barong ubud bali",
            "category": "Seni Tari",
            "event_location": "Ubud, Bali",
            "source_name": "Loket.com",
            "source_url": "https://loket.com/event/tari-bali",
        },
        {
            "id": 2,
            "title": "Konser Musik Jazz Nusantara",
            "content": "Festival musik jazz internasional menampilkan musisi jazz terkemuka.",
            "processed_content": "konser musik musik jazz nusantara festival musik jazz musisi jazz terkemuka jakarta",
            "category": "Konser Musik",
            "event_location": "Jakarta",
            "source_name": "EventBanget",
            "source_url": "https://eventbanget.com/event/jazz-nusantara",
        },
        {
            "id": 3,
            "title": "Pameran Lukisan & Seni Rupa Kontemporer",
            "content": "Pameran galeri lukisan karya maestro seni lukis Indonesia.",
            "processed_content": "pamer lukis lukis seni rupa kontemporer pamer galeri lukis karya maestro seni lukis yogyakarta",
            "category": "Pameran Seni",
            "event_location": "Yogyakarta",
            "source_name": "Loket.com",
            "source_url": "https://loket.com/event/lukisan-kontemporer",
        },
        {
            "id": 4,
            "title": "Pementasan Wayang Kulit Semalam Suntuk",
            "content": "Lakon wayang kulit purwa di Surakarta Solo.",
            "processed_content": "mentas wayang wayang kulit malam suntuk lakon wayang kulit purwa solo",
            "category": "Budaya",
            "event_location": "Solo",
            "source_name": "EventKampus",
            "source_url": "https://eventkampus.com/event/wayang-kulit",
        },
    ]


@pytest.fixture(scope="module")
def cosine_model(sample_retrieval_corpus):
    return CosineSimilarityModel(documents=sample_retrieval_corpus)


@pytest.fixture(scope="module")
def jaccard_model(sample_retrieval_corpus):
    return JaccardSimilarityModel(documents=sample_retrieval_corpus)


def test_cosine_retrieval_ranking(cosine_model):
    """Menguji bahwa Cosine Similarity meranking dokumen paling relevan di posisi teratas."""
    res = cosine_model.search("konser musik jazz", top_k=5)
    assert res["total_found"] > 0
    top_doc = res["results"][0]
    # Dokumen 2 memuat term konser, musik, jazz berulang kali sehingga harus peringkat 1
    assert top_doc["doc_id"] == 2
    assert top_doc["score"] > 0.3
    assert top_doc["rank"] == 1


def test_cosine_empty_query(cosine_model):
    """Menguji Cosine Similarity menangani query kosong dengan aman."""
    res = cosine_model.search("")
    assert res["total_found"] == 0
    assert res["results"] == []


def test_jaccard_retrieval_formula(jaccard_model):
    """Menguji rumus Jaccard Similarity J(A, B) = |A ∩ B| / |A ∪ B|."""
    set_a = {"festival", "tari", "bali"}
    set_b = {"festival", "tari", "nusantara", "jakarta"}
    # intersection: {'festival', 'tari'} = 2
    # union: {'festival', 'tari', 'bali', 'nusantara', 'jakarta'} = 5
    # Jaccard = 2/5 = 0.4
    score = JaccardSimilarityModel.calculate_jaccard(set_a, set_b)
    assert pytest.approx(score, 0.001) == 0.4


def test_jaccard_search(jaccard_model):
    """Menguji pencarian Jaccard Similarity menghasilkan ranking yang tepat."""
    res = jaccard_model.search("festival tari bali", top_k=5)
    assert res["total_found"] > 0
    top_doc = res["results"][0]
    # Dokumen 1 memuat festival, tari, bali sehingga memiliki intersection tertinggi
    assert top_doc["doc_id"] == 1
    assert top_doc["score"] > 0.0


def test_jaccard_excludes_zero_scores(jaccard_model):
    """Menguji bahwa dokumen dengan skor 0.0 tidak ditampilkan di hasil Jaccard."""
    res = jaccard_model.search("wayang kulit solo", top_k=10)
    for doc in res["results"]:
        assert doc["score"] > 0.0
    # Dokumen 2 (konser jazz) tidak memuat term sama sekali, jadi tidak boleh muncul
    retrieved_ids = [doc["doc_id"] for doc in res["results"]]
    assert 2 not in retrieved_ids


def test_retrieval_comparator(sample_retrieval_corpus):
    """Menguji modul perbandingan membandingkan ranking Cosine vs Jaccard secara berdampingan."""
    comparator = RetrievalComparator(
        cosine_model=CosineSimilarityModel(sample_retrieval_corpus),
        jaccard_model=JaccardSimilarityModel(sample_retrieval_corpus),
    )

    comp = comparator.compare("festival seni musik", top_k=5)
    assert "comparison_table" in comp
    assert len(comp["comparison_table"]) > 0
    assert "overlap_count" in comp

    # Pastikan setiap baris komparasi memuat doc_id, judul, ranking, skor, dan status
    sample_row = comp["comparison_table"][0]
    assert "doc_id" in sample_row
    assert "title" in sample_row
    assert "cosine_score" in sample_row
    assert "jaccard_score" in sample_row
    assert "status" in sample_row
