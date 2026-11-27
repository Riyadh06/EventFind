"""
Unit test untuk modul database manager (database/db_manager.py).
Memastikan operasi CRUD, pencegahan duplikasi URL, dan agregasi data berfungsi sempurna.
"""

import tempfile
from pathlib import Path
import pytest
from database.db_manager import DatabaseManager


@pytest.fixture
def temp_db():
    """Fixture untuk membuat database SQLite sementara di folder temp."""
    with tempfile.TemporaryDirectory() as temp_dir:
        db_path = Path(temp_dir) / "test_eventfind.db"
        manager = DatabaseManager(db_path=db_path)
        yield manager


def test_table_initialization(temp_db):
    """Menguji inisialisasi tabel dan struktur awal."""
    assert temp_db.get_total_documents() == 0
    stats = temp_db.get_statistics()
    assert stats["total"] == 0
    assert stats["processed_count"] == 0


def test_insert_and_get_document(temp_db):
    """Menguji insert dokumen baru dan mengambil dokumen berdasarkan ID."""
    sample_doc = {
        "title": "Festival Tari Nusantara 2026",
        "content": "Pertunjukan tari tradisional dari Sabang sampai Merauke.",
        "event_date": "2026-08-17",
        "event_location": "Taman Mini Indonesia Indah, Jakarta",
        "category": "Seni Tari & Budaya",
        "performers": "Sanggar Tari Bali, Sanggar Tari Saman Aceh",
        "source_name": "Loket.com",
        "source_url": "https://www.loket.com/event/festival-tari-nusantara-2026",
    }

    doc_id = temp_db.insert_document(sample_doc)
    assert doc_id is not None
    assert doc_id > 0
    assert temp_db.get_total_documents() == 1

    fetched = temp_db.get_document_by_id(doc_id)
    assert fetched is not None
    assert fetched["title"] == sample_doc["title"]
    assert fetched["source_url"] == sample_doc["source_url"]
    assert fetched["category"] == sample_doc["category"]
    assert fetched["processed_content"] is None


def test_duplicate_url_prevention(temp_db):
    """Menguji bahwa dokumen dengan source_url yang sama ditolak (mencegah duplikasi)."""
    sample_doc = {
        "title": "Konser Musik Gamelan Kontemporer",
        "content": "Harmoni musik tradisional gamelan berpadu instrumen modern.",
        "source_name": "EventBanget",
        "source_url": "https://eventbanget.com/event/konser-gamelan-2026",
    }

    first_id = temp_db.insert_document(sample_doc)
    assert first_id is not None

    # Insert ulang dengan URL yang sama
    second_id = temp_db.insert_document(sample_doc)
    assert second_id is None
    assert temp_db.get_total_documents() == 1


def test_bulk_insert(temp_db):
    """Menguji insert sekumpulan dokumen sekaligus."""
    docs = [
        {
            "title": f"Pameran Seni Rupa #{i}",
            "content": f"Deskripsi pameran karya ke-{i}.",
            "source_name": "Loket.com",
            "source_url": f"https://www.loket.com/event/pameran-{i}",
        }
        for i in range(1, 6)
    ]
    # Tambahkan 1 duplikat
    docs.append(docs[0])

    inserted, skipped = temp_db.insert_documents_bulk(docs)
    assert inserted == 5
    assert skipped == 1
    assert temp_db.get_total_documents() == 5


def test_update_processed_content(temp_db):
    """Menguji pembaruan teks hasil preprocessing."""
    doc = {
        "title": "Wayang Kulit Semalam Suntuk",
        "content": "Lakon Bharatayuda oleh Ki Manteb Sudarsono.",
        "source_name": "EventBanget",
        "source_url": "https://eventbanget.com/event/wayang-kulit-semalam-suntuk",
    }
    doc_id = temp_db.insert_document(doc)
    assert doc_id is not None

    processed_text = "wayang kulit malam suntuk lakon bharatayuda ki manteb sudarsono"
    success = temp_db.update_processed_content(doc_id, processed_text)
    assert success is True

    updated_doc = temp_db.get_document_by_id(doc_id)
    assert updated_doc["processed_content"] == processed_text

    stats = temp_db.get_statistics()
    assert stats["processed_count"] == 1
    assert stats["unprocessed_count"] == 0


def test_get_statistics(temp_db):
    """Menguji statistik pengelompokan berdasarkan sumber dan kategori."""
    temp_db.insert_document(
        {
            "title": "Event A",
            "source_name": "Loket.com",
            "category": "Musik",
            "source_url": "https://loket.com/a",
        }
    )
    temp_db.insert_document(
        {
            "title": "Event B",
            "source_name": "Loket.com",
            "category": "Teater",
            "source_url": "https://loket.com/b",
        }
    )
    temp_db.insert_document(
        {
            "title": "Event C",
            "source_name": "EventBanget",
            "category": "Musik",
            "source_url": "https://eventbanget.com/c",
        }
    )

    stats = temp_db.get_statistics()
    assert stats["total"] == 3
    assert stats["by_source"]["Loket.com"] == 2
    assert stats["by_source"]["EventBanget"] == 1
    assert stats["by_category"]["Musik"] == 2
    assert stats["by_category"]["Teater"] == 1
