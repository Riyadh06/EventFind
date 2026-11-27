"""
Verifikasi Kuantitas dan Kualitas Dataset Hasil Crawling.
Memastikan minimal 300 dokumen event nyata tersimpan di database dengan atribut lengkap.
"""

from database.db_manager import DatabaseManager


def test_crawled_dataset_target():
    db = DatabaseManager()
    total = db.get_total_documents()
    print(f"\n[INFO] Total dokumen di database: {total}")
    assert total >= 300, f"Target 300 dokumen belum tercapai, saat ini: {total}"


def test_sources_diversity():
    db = DatabaseManager()
    stats = db.get_statistics()
    by_source = stats["by_source"]
    print(f"[INFO] Distribusi per sumber: {by_source}")
    # Pastikan minimal berasal dari sumber nyata yang disyaratkan
    assert "Loket.com" in by_source
    assert "EventBanget" in by_source
    assert len(by_source) >= 2


def test_document_attributes_completeness():
    db = DatabaseManager()
    docs = db.get_all_documents()
    for doc in docs[:20]:
        assert doc["title"], "Judul dokumen tidak boleh kosong"
        assert doc["content"], "Konten dokumen tidak boleh kosong"
        assert doc["source_url"], "URL sumber tidak boleh kosong"
        assert doc["source_name"], "Nama sumber tidak boleh kosong"
