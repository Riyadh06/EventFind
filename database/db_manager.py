"""
Database Manager untuk EVENTFIND
Mengelola penyimpanan data dokumen event di SQLite dengan perlindungan duplikasi URL.
Kelompok 10 - Penelusuran Informasi
"""

import sqlite3
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, Generator, List, Optional, Tuple, Union

from config.settings import DB_PATH


class DatabaseManager:
    """Manajer koneksi dan query SQLite untuk dokumen event."""

    def __init__(self, db_path: Optional[Union[str, Path]] = None):
        """Inisialisasi manajer database dengan path database tertentu."""
        self.db_path = Path(db_path) if db_path else DB_PATH
        # Pastikan direktori induk database ada
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.init_db()

    @contextmanager
    def get_connection(self) -> Generator[sqlite3.Connection, None, None]:
        """
        Context manager yang membuka dan memastikan koneksi SQLite ditutup
        dengan benar setelah blok 'with' selesai, mencegah file locking di Windows.
        """
        conn = sqlite3.connect(str(self.db_path), timeout=20.0)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
        finally:
            conn.close()

    def init_db(self) -> None:
        """Membuat tabel documents dan indeks pendukung jika belum ada."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS documents (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    content TEXT,
                    event_date TEXT,
                    event_location TEXT,
                    category TEXT,
                    performers TEXT,
                    source_name TEXT,
                    source_url TEXT UNIQUE NOT NULL,
                    crawled_at TEXT NOT NULL,
                    processed_content TEXT
                )
                """
            )
            # Indeks untuk optimasi query cepat berdasarkan URL, sumber, dan kategori
            cursor.execute(
                "CREATE INDEX IF NOT EXISTS idx_source_url ON documents (source_url)"
            )
            cursor.execute(
                "CREATE INDEX IF NOT EXISTS idx_source_name ON documents (source_name)"
            )
            cursor.execute(
                "CREATE INDEX IF NOT EXISTS idx_category ON documents (category)"
            )
            conn.commit()

    def url_exists(self, source_url: str) -> bool:
        """Mengecek apakah URL dokumen sudah tersimpan di database."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT 1 FROM documents WHERE source_url = ? LIMIT 1",
                (source_url.strip(),),
            )
            return cursor.fetchone() is not None

    def insert_document(self, doc_data: Dict[str, Any]) -> Optional[int]:
        """
        Menyimpan dokumen baru ke database.
        Mengembalikan document ID jika berhasil, atau None jika URL sudah ada (duplikat).
        """
        source_url = str(doc_data.get("source_url", "")).strip()
        if not source_url:
            raise ValueError("source_url tidak boleh kosong.")

        if self.url_exists(source_url):
            return None

        crawled_at = doc_data.get("crawled_at") or datetime.now().isoformat()

        query = """
            INSERT INTO documents (
                title, content, event_date, event_location, category,
                performers, source_name, source_url, crawled_at, processed_content
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """
        params = (
            str(doc_data.get("title", "")).strip(),
            doc_data.get("content", ""),
            doc_data.get("event_date", ""),
            doc_data.get("event_location", ""),
            doc_data.get("category", "Umum"),
            doc_data.get("performers", ""),
            doc_data.get("source_name", "Unknown"),
            source_url,
            crawled_at,
            doc_data.get("processed_content", None),
        )

        with self.get_connection() as conn:
            cursor = conn.cursor()
            try:
                cursor.execute(query, params)
                conn.commit()
                return cursor.lastrowid
            except sqlite3.IntegrityError:
                # Duplikat tertangkap oleh database constraint
                return None

    def insert_documents_bulk(self, docs: List[Dict[str, Any]]) -> Tuple[int, int]:
        """
        Menyimpan sekumpulan dokumen secara batch.
        Mengembalikan tuple: (jumlah_berhasil_disimpan, jumlah_dilewati_duplikat).
        """
        inserted = 0
        skipped = 0
        for doc in docs:
            doc_id = self.insert_document(doc)
            if doc_id is not None:
                inserted += 1
            else:
                skipped += 1
        return inserted, skipped

    def update_processed_content(self, doc_id: int, processed_content: str) -> bool:
        """Memperbarui teks hasil preprocessing untuk dokumen tertentu."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "UPDATE documents SET processed_content = ? WHERE id = ?",
                (processed_content, doc_id),
            )
            conn.commit()
            return cursor.rowcount > 0

    def get_document_by_id(self, doc_id: int) -> Optional[Dict[str, Any]]:
        """Mengambil satu dokumen berdasarkan ID."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM documents WHERE id = ?", (doc_id,))
            row = cursor.fetchone()
            return dict(row) if row else None

    def get_document_by_url(self, url: str) -> Optional[Dict[str, Any]]:
        """Mengambil satu dokumen berdasarkan URL sumber."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM documents WHERE source_url = ?", (url.strip(),))
            row = cursor.fetchone()
            return dict(row) if row else None

    def get_all_documents(self) -> List[Dict[str, Any]]:
        """Mengambil seluruh dokumen dari database diurutkan berdasarkan ID."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM documents ORDER BY id ASC")
            return [dict(row) for row in cursor.fetchall()]

    def get_unprocessed_documents(self) -> List[Dict[str, Any]]:
        """Mengambil dokumen yang belum memiliki processed_content (NULL atau kosong)."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                """
                SELECT * FROM documents
                WHERE processed_content IS NULL OR TRIM(processed_content) = ''
                ORDER BY id ASC
                """
            )
            return [dict(row) for row in cursor.fetchall()]

    def get_total_documents(self) -> int:
        """Menghitung total seluruh dokumen yang tersimpan."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) FROM documents")
            return int(cursor.fetchone()[0])

    def get_statistics(self) -> Dict[str, Any]:
        """
        Mengambil statistik ringkas dataset:
        - total: total dokumen
        - by_source: jumlah dokumen per nama sumber website
        - by_category: jumlah dokumen per kategori
        - processed_count: jumlah dokumen yang sudah dipreprocess
        """
        with self.get_connection() as conn:
            cursor = conn.cursor()

            # Total dokumen
            cursor.execute("SELECT COUNT(*) FROM documents")
            total = cursor.fetchone()[0]

            # Berdasarkan sumber
            cursor.execute(
                "SELECT source_name, COUNT(*) as count FROM documents GROUP BY source_name"
            )
            by_source = {row["source_name"]: row["count"] for row in cursor.fetchall()}

            # Berdasarkan kategori
            cursor.execute(
                "SELECT category, COUNT(*) as count FROM documents GROUP BY category"
            )
            by_category = {row["category"]: row["count"] for row in cursor.fetchall()}

            # Dokumen yang sudah dipreprocess
            cursor.execute(
                """
                SELECT COUNT(*) FROM documents
                WHERE processed_content IS NOT NULL AND TRIM(processed_content) != ''
                """
            )
            processed_count = cursor.fetchone()[0]

            return {
                "total": total,
                "by_source": by_source,
                "by_category": by_category,
                "processed_count": processed_count,
                "unprocessed_count": total - processed_count,
            }

    def delete_document(self, doc_id: int) -> bool:
        """Menghapus satu dokumen berdasarkan ID."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM documents WHERE id = ?", (doc_id,))
            conn.commit()
            return cursor.rowcount > 0

    def clear_all_documents(self) -> bool:
        """Mengosongkan seluruh isi tabel documents (biasa digunakan untuk reset/testing)."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM documents")
            cursor.execute("DELETE FROM sqlite_sequence WHERE name='documents'")
            conn.commit()
            return True
