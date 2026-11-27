"""
Inverted Index Module untuk EVENTFIND
Membangun, menyimpan, memuat, dan menelusuri struktur Inverted Index untuk Information Retrieval.
Memetakan setiap term/kata dasar ke daftar dokumen (postings list) serta menyimpan himpunan token
tiap dokumen untuk mendukung Cosine Similarity dan Jaccard Similarity.
Kelompok 10 - Penelusuran Informasi
"""

import json
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Union

from config.settings import INDEX_DIR
from database.db_manager import DatabaseManager
from preprocessing.text_processor import default_preprocessor


class InvertedIndex:
    """Pengelola struktur Inverted Index."""

    def __init__(self, index_dir: Optional[Union[str, Path]] = None):
        self.index_dir = Path(index_dir) if index_dir else INDEX_DIR
        self.index_dir.mkdir(parents=True, exist_ok=True)
        self.index_file = self.index_dir / "inverted_index.json"

        # Struktur utama indeks: {term: [doc_id, doc_id, ...]}
        self.index: Dict[str, List[int]] = {}

        # Frekuensi term per dokumen: {term: {doc_id_str: frequency}}
        self.term_frequencies: Dict[str, Dict[str, int]] = {}

        # Himpunan token unik per dokumen (sangat efisien untuk Jaccard Similarity):
        # {doc_id_str: [token1, token2, ...]}
        self.document_tokens: Dict[str, List[str]] = {}

        # Panjang token total per dokumen: {doc_id_str: total_tokens}
        self.document_lengths: Dict[str, int] = {}

        # Total dokumen yang diindeks
        self.total_docs: int = 0

    def build_index(self, documents: Optional[List[Dict[str, Any]]] = None) -> Dict[str, Any]:
        """
        Membangun Inverted Index dari daftar dokumen yang diberikan atau
        mengambil seluruh dokumen yang sudah dipreprocess dari database.
        """
        if documents is None:
            db = DatabaseManager()
            raw_docs = db.get_all_documents()
            documents = [
                d for d in raw_docs
                if d.get("processed_content") and str(d["processed_content"]).strip()
            ]

        # Reset indeks
        self.index = defaultdict(list)
        self.term_frequencies = defaultdict(dict)
        self.document_tokens = {}
        self.document_lengths = {}
        self.total_docs = len(documents)

        for doc in documents:
            doc_id = int(doc["id"])
            doc_id_str = str(doc_id)
            processed_text = str(doc.get("processed_content", "")).strip()

            if not processed_text:
                continue

            tokens = processed_text.split()
            token_counts = Counter(tokens)

            self.document_tokens[doc_id_str] = list(token_counts.keys())
            self.document_lengths[doc_id_str] = len(tokens)

            for term, count in token_counts.items():
                self.index[term].append(doc_id)
                self.term_frequencies[term][doc_id_str] = count

        # Konversi defaultdict ke dict biasa untuk serialisasi
        self.index = {term: sorted(doc_ids) for term, doc_ids in self.index.items()}
        self.term_frequencies = {term: dict(counts) for term, counts in self.term_frequencies.items()}

        return self.get_statistics()

    def save_index(self, file_path: Optional[Union[str, Path]] = None) -> Path:
        """Menyimpan seluruh struktur indeks ke disk dalam format JSON."""
        target_path = Path(file_path) if file_path else self.index_file
        target_path.parent.mkdir(parents=True, exist_ok=True)

        payload = {
            "total_docs": self.total_docs,
            "vocabulary_size": len(self.index),
            "index": self.index,
            "term_frequencies": self.term_frequencies,
            "document_tokens": self.document_tokens,
            "document_lengths": self.document_lengths,
        }

        with open(target_path, "w", encoding="utf-8") as f:
            json.dump(payload, f, ensure_ascii=False, indent=2)

        return target_path

    def load_index(self, file_path: Optional[Union[str, Path]] = None) -> bool:
        """Memuat struktur indeks dari disk."""
        target_path = Path(file_path) if file_path else self.index_file
        if not target_path.exists():
            return False

        with open(target_path, "r", encoding="utf-8") as f:
            payload = json.load(f)

        self.total_docs = payload.get("total_docs", 0)
        self.index = payload.get("index", {})
        self.term_frequencies = payload.get("term_frequencies", {})
        self.document_tokens = payload.get("document_tokens", {})
        self.document_lengths = payload.get("document_lengths", {})

        return True

    def get_postings(self, term: str) -> List[int]:
        """Mengambil daftar document ID yang memuat term tertentu."""
        clean_term = term.strip().lower()
        return self.index.get(clean_term, [])

    def get_document_tokens(self, doc_id: Union[int, str]) -> Set[str]:
        """Mengambil himpunan token unik suatu dokumen berdasarkan doc_id."""
        return set(self.document_tokens.get(str(doc_id), []))

    def search_candidates(self, query: str, match_mode: str = "any") -> List[int]:
        """
        Mencari kandidat dokumen yang memuat kata kunci query menggunakan Inverted Index.
        - match_mode 'any': Dokumen yang memuat minimal 1 term query (Union of postings).
        - match_mode 'all': Dokumen yang memuat seluruh term query (Intersection of postings).

        Kandidat diurutkan berdasarkan jumlah overlap term query (kemunculan terbanyak didahulukan).
        """
        # Jalankan preprocessing pada query secara konsisten
        query_tokens = default_preprocessor.preprocess_text(query, return_tokens=True)
        if not query_tokens:
            return []

        # Ambil postings list untuk setiap term query
        term_postings: List[List[int]] = []
        doc_hit_counts: Dict[int, int] = defaultdict(int)

        for token in query_tokens:
            postings = self.get_postings(token)
            if postings:
                term_postings.append(postings)
                for doc_id in postings:
                    doc_hit_counts[doc_id] += 1

        if not term_postings:
            return []

        if match_mode == "all":
            # Irisan dokumen (intersection)
            candidate_set = set(term_postings[0])
            for postings in term_postings[1:]:
                candidate_set.intersection_update(postings)
            candidates = list(candidate_set)
        else:
            # Gabungan dokumen (union) diurutkan berdasarkan frekuensi hit term query
            candidates = sorted(
                doc_hit_counts.keys(),
                key=lambda d: (doc_hit_counts[d], -d),
                reverse=True,
            )

        return candidates

    def get_vocabulary(self) -> List[str]:
        """Mengembalikan seluruh kosakata (vocabulary terms) yang ada di indeks."""
        return sorted(self.index.keys())

    def get_statistics(self) -> Dict[str, Any]:
        """Mengambil ringkasan statistik inverted index."""
        terms_count = len(self.index)
        postings_lengths = [len(p) for p in self.index.values()]
        avg_postings = (sum(postings_lengths) / terms_count) if terms_count > 0 else 0

        return {
            "total_documents": self.total_docs,
            "vocabulary_size": terms_count,
            "average_postings_length": round(avg_postings, 2),
            "max_postings_length": max(postings_lengths) if postings_lengths else 0,
        }
