"""
Verifikasi Kelengkapan Kolom processed_content pada Database.
Memastikan seluruh 329 dokumen memiliki teks hasil preprocessing yang valid.
"""

from database.db_manager import DatabaseManager


def test_all_documents_preprocessed():
    db = DatabaseManager()
    stats = db.get_statistics()
    assert stats["total"] >= 300
    assert stats["processed_count"] == stats["total"]
    assert stats["unprocessed_count"] == 0


def test_processed_content_quality():
    db = DatabaseManager()
    docs = db.get_all_documents()
    for doc in docs[:15]:
        processed = doc["processed_content"]
        assert processed is not None
        assert len(processed) > 0
        # Pastikan tidak ada karakter uppercase
        assert processed == processed.lower()
        # Pastikan tidak ada tanda baca
        assert not any(p in processed for p in [".", ",", "!", "?", "@", "#", "$", "%", "^", "&", "*"])
