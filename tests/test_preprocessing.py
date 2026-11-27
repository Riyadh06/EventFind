"""
Unit Test untuk Modul Text Preprocessing (preprocessing/text_processor.py).
Menguji tahapan case folding, cleaning, tokenization, stopword removal, stemming,
serta penanganan edge-cases (NULL, simbol, angka, stopword-only query).
"""

import pytest
from preprocessing.text_processor import TextPreprocessor, preprocess_text


@pytest.fixture(scope="module")
def preprocessor():
    """Fixture objek TextPreprocessor yang digunakan bersama dalam modul test."""
    return TextPreprocessor()


def test_case_folding(preprocessor):
    """Menguji case folding mengubah string menjadi lowercase."""
    text = "FESTIVAL Tari Bali & Konser Musik 2026!"
    folded = preprocessor.case_folding(text)
    assert folded == "festival tari bali & konser musik 2026!"


def test_clean_text(preprocessor):
    """Menguji pembersihan URL, simbol, angka, dan whitespace berlebih."""
    dirty_text = "Kunjungi https://loket.com/event-123 atau www.event.id!! Harga Rp 150.000 (diskon 50%#@)."
    cleaned = preprocessor.clean_text(dirty_text)
    assert "https" not in cleaned
    assert "150" not in cleaned
    assert "50" not in cleaned
    assert "!" not in cleaned
    assert cleaned == "Kunjungi atau Harga Rp diskon"


def test_tokenize(preprocessor):
    """Menguji pemecahan teks menjadi token."""
    text = "pameran seni rupa modern"
    tokens = preprocessor.tokenize(text)
    assert tokens == ["pameran", "seni", "rupa", "modern"]


def test_stopword_removal(preprocessor):
    """Menguji penghapusan kata stopword bahasa Indonesia."""
    tokens = ["festival", "dan", "pertunjukan", "tari", "yang", "sangat", "indah", "di", "jakarta"]
    filtered = preprocessor.remove_stopwords(tokens)
    assert "dan" not in filtered
    assert "yang" not in filtered
    assert "di" not in filtered
    assert "festival" in filtered
    assert "tari" in filtered


def test_stemming_sastrawi(preprocessor):
    """Menguji stemming kata berimbuhan Bahasa Indonesia menggunakan Sastrawi."""
    tokens = ["menyanyikan", "pertunjukan", "kebudayaan", "meramaikan"]
    stemmed = preprocessor.stem_tokens(tokens)
    assert stemmed == ["nyanyi", "tunjuk", "budaya", "ramai"]


def test_full_pipeline(preprocessor):
    """Menguji seluruh pipeline preprocess_text dari teks mentah hingga teks siap indeks."""
    raw = "Pementasan Wayang Kulit Semalam Suntuk Bersama Ki Seno di Gedung Kesenian Jakarta!"
    result = preprocessor.preprocess_text(raw)
    assert isinstance(result, str)
    # Kata "pementasan" di-stem Sastrawi menjadi "mentas", "kesenian" -> "seni"
    assert "mentas" in result
    assert "wayang" in result
    assert "kulit" in result
    assert "seni" in result
    # Simbol tidak boleh tersisa
    assert "!" not in result


def test_edge_case_none_and_empty():
    """Menguji penanganan input None, string kosong, dan whitespace."""
    assert preprocess_text(None) == ""
    assert preprocess_text("") == ""
    assert preprocess_text("    ") == ""
    assert preprocess_text(None, return_tokens=True) == []
    assert preprocess_text("", return_tokens=True) == []


def test_edge_case_symbols_and_numbers():
    """Menguji penanganan input yang hanya berisi simbol atau angka."""
    assert preprocess_text("12345 67890") == ""
    assert preprocess_text("@#$%^&*()_+=-") == ""
    assert preprocess_text("!!! ??? ...") == ""


def test_edge_case_stopword_only_query(preprocessor):
    """Menguji query yang hanya terdiri dari stopword tetap menghasilkan token aman (tidak hilang total)."""
    query = "dan yang di ke"
    tokens = preprocessor.preprocess_text(query, return_tokens=True)
    assert len(tokens) > 0
    assert isinstance(tokens, list)


def test_stemming_cache_functionality(preprocessor):
    """Menguji bahwa stemming cache menyimpan kata yang telah di-stem."""
    preprocessor.stem_token("menari")
    assert "menari" in preprocessor.stem_cache
    assert preprocessor.stem_cache["menari"] == "tari"
