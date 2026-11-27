"""
Unit Test untuk Inverted Index (indexing/indexer.py).
Memastikan konstruksi indeks, simpan & muat (serialize/deserialize),
pencarian kandidat (union/intersection), dan pemetaan token berfungsi presisi.
"""

import tempfile
from pathlib import Path
import pytest
from indexing.indexer import InvertedIndex


@pytest.fixture
def sample_corpus():
    """Korpus contoh kecil untuk pengujian deterministik."""
    return [
        {
            "id": 1,
            "title": "Festival Budaya Nusantara",
            "processed_content": "festival budaya tari nusantara jakarta",
        },
        {
            "id": 2,
            "title": "Pameran Lukisan & Seni Budaya",
            "processed_content": "pameran lukis seni budaya jakarta",
        },
        {
            "id": 3,
            "title": "Konser Musik Gamelan Festival",
            "processed_content": "konser musik gamelan festival jogja",
        },
        {
            "id": 4,
            "title": "Pentas Musik Rock Kontemporer",
            "processed_content": "pentas musik rock bandung",
        },
    ]


@pytest.fixture
def temp_indexer():
    with tempfile.TemporaryDirectory() as temp_dir:
        indexer = InvertedIndex(index_dir=temp_dir)
        yield indexer


def test_build_index(temp_indexer, sample_corpus):
    """Menguji pembuatan Inverted Index dan struktur pemetaan term ke dokumen."""
    stats = temp_indexer.build_index(sample_corpus)
    assert stats["total_documents"] == 4
    assert stats["vocabulary_size"] > 0

    # Term 'festival' ada di doc 1 dan doc 3
    assert temp_indexer.get_postings("festival") == [1, 3]

    # Term 'budaya' ada di doc 1 dan doc 2
    assert temp_indexer.get_postings("budaya") == [1, 2]

    # Term 'musik' ada di doc 3 dan doc 4
    assert temp_indexer.get_postings("musik") == [3, 4]

    # Term yang tidak ada menghasilkan list kosong
    assert temp_indexer.get_postings("wayang") == []


def test_term_frequency_mapping(temp_indexer, sample_corpus):
    """Menguji pencatatan frekuensi term di setiap dokumen."""
    temp_indexer.build_index(sample_corpus)
    assert temp_indexer.term_frequencies["festival"]["1"] == 1
    assert temp_indexer.term_frequencies["festival"]["3"] == 1
    assert temp_indexer.document_lengths["1"] == 5


def test_document_tokens_for_jaccard(temp_indexer, sample_corpus):
    """Menguji bahwa himpunan token unik tiap dokumen tersimpan dengan benar."""
    temp_indexer.build_index(sample_corpus)
    tokens_doc1 = temp_indexer.get_document_tokens(1)
    assert "festival" in tokens_doc1
    assert "budaya" in tokens_doc1
    assert "tari" in tokens_doc1
    assert "nusantara" in tokens_doc1
    assert "jakarta" in tokens_doc1


def test_save_and_load_index(temp_indexer, sample_corpus):
    """Menguji serialisasi indeks ke JSON dan desentralisasi kembali ke memori."""
    temp_indexer.build_index(sample_corpus)
    saved_path = temp_indexer.save_index()
    assert saved_path.exists()

    # Buat instance baru dan load
    new_indexer = InvertedIndex(index_dir=saved_path.parent)
    success = new_indexer.load_index(saved_path)
    assert success is True
    assert new_indexer.total_docs == 4
    assert new_indexer.get_postings("festival") == [1, 3]
    assert new_indexer.get_postings("musik") == [3, 4]


def test_search_candidates_any(temp_indexer, sample_corpus):
    """Menguji pencarian kandidat dokumen dengan mode union (match_mode='any')."""
    temp_indexer.build_index(sample_corpus)

    # Query 'festival musik': doc 3 mengandung kedua kata (hit=2), doc 1 (hit=1), doc 4 (hit=1)
    candidates = temp_indexer.search_candidates("festival musik", match_mode="any")
    assert 3 in candidates
    assert 1 in candidates
    assert 4 in candidates
    # Dokumen 3 harus ranking pertama karena memuat 2 kata cocok
    assert candidates[0] == 3


def test_search_candidates_all(temp_indexer, sample_corpus):
    """Menguji pencarian kandidat dokumen dengan mode intersection (match_mode='all')."""
    temp_indexer.build_index(sample_corpus)

    # Hanya doc 3 yang memuat kata 'festival' DAN 'musik'
    candidates = temp_indexer.search_candidates("festival musik", match_mode="all")
    assert candidates == [3]


def test_search_candidates_no_match(temp_indexer, sample_corpus):
    """Menguji query yang tidak ada dalam korpus."""
    temp_indexer.build_index(sample_corpus)
    candidates = temp_indexer.search_candidates("astronomi antariksa")
    assert candidates == []
