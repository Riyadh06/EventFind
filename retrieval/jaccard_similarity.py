"""
Jaccard Similarity Model untuk EVENTFIND
Mengimplementasikan perankingan kemiripan berbasis himpunan token (Set-Based Jaccard Similarity):
J(A, B) = |A ∩ B| / |A ∪ B|
di mana A = himpunan token query dan B = himpunan token dokumen.
Kelompok 10 - Penelusuran Informasi
"""

import time
from typing import Any, Dict, List, Optional, Set, Union

from config.settings import MAX_SEARCH_RESULTS
from database.db_manager import DatabaseManager
from indexing.indexer import InvertedIndex
from preprocessing.text_processor import default_preprocessor


class JaccardSimilarityModel:
    """Model penelusuran informasi berbasis Jaccard Similarity Himpunan Token."""

    def __init__(
        self,
        documents: Optional[List[Dict[str, Any]]] = None,
        indexer: Optional[InvertedIndex] = None,
    ):
        self.doc_ids: List[int] = []
        self.doc_lookup: Dict[int, Dict[str, Any]] = {}
        self.doc_token_sets: Dict[int, Set[str]] = {}
        self.indexer = indexer

        if documents is not None:
            self.fit(documents)
        else:
            self.load_from_database()

    def load_from_database(self) -> None:
        """Memuat dokumen dari database dan menyiapkan himpunan token."""
        db = DatabaseManager()
        docs = db.get_all_documents()
        valid_docs = [
            d for d in docs
            if d.get("processed_content") and str(d["processed_content"]).strip()
        ]
        self.fit(valid_docs)

    def fit(self, documents: List[Dict[str, Any]]) -> None:
        """Membangun struktur himpunan token untuk seluruh dokumen."""
        self.doc_ids = []
        self.doc_lookup = {}
        self.doc_token_sets = {}

        for doc in documents:
            doc_id = int(doc["id"])
            self.doc_ids.append(doc_id)
            self.doc_lookup[doc_id] = doc

            tokens = str(doc.get("processed_content", "")).split()
            self.doc_token_sets[doc_id] = set(tokens)

    @staticmethod
    def calculate_jaccard(set_a: Set[str], set_b: Set[str]) -> float:
        """
        Implementasi mandiri rumus Jaccard Similarity:
        J(A, B) = |A ∩ B| / |A ∪ B|
        """
        if not set_a or not set_b:
            return 0.0

        intersection_len = len(set_a.intersection(set_b))
        if intersection_len == 0:
            return 0.0

        union_len = len(set_a.union(set_b))
        return intersection_len / union_len if union_len > 0 else 0.0

    def search(
        self,
        query: str,
        top_k: int = MAX_SEARCH_RESULTS,
    ) -> Dict[str, Any]:
        """
        Mengeksekusi penelusuran Jaccard Similarity untuk query pengguna.
        Dokumen dengan skor 0.0 diabaikan (tidak ditampilkan).
        """
        start_time = time.perf_counter()

        # 1. Preprocessing query menjadi himpunan token
        query_tokens = default_preprocessor.preprocess_text(query, return_tokens=True)
        query_set = set(query_tokens)
        processed_query = " ".join(query_tokens)

        if not query_set or not self.doc_ids:
            elapsed_ms = (time.perf_counter() - start_time) * 1000
            return {
                "query": query,
                "processed_query": processed_query,
                "method": "Jaccard Similarity (Token Set)",
                "total_found": 0,
                "execution_time_ms": round(elapsed_ms, 2),
                "results": [],
            }

        # 2. Tentukan kandidat dokumen untuk komputasi cepat
        # Jika Inverted Index tersedia, ambil kandidat dokumen yang memuat minimal 1 token query
        if self.indexer:
            candidates = self.indexer.search_candidates(query, match_mode="any")
        else:
            candidates = self.doc_ids

        # 3. Hitung skor Jaccard Similarity untuk setiap kandidat
        scored_candidates = []
        for doc_id in candidates:
            doc_set = self.doc_token_sets.get(doc_id, set())
            score = self.calculate_jaccard(query_set, doc_set)
            if score > 0.0:
                intersection_count = len(query_set.intersection(doc_set))
                scored_candidates.append((doc_id, score, intersection_count))

        total_found = len(scored_candidates)
        if total_found == 0:
            elapsed_ms = (time.perf_counter() - start_time) * 1000
            return {
                "query": query,
                "processed_query": processed_query,
                "method": "Jaccard Similarity (Token Set)",
                "total_found": 0,
                "execution_time_ms": round(elapsed_ms, 2),
                "results": [],
            }

        # 4. Urutkan berdasarkan skor tertinggi (dan jumlah intersection sebagai tie-breaker)
        scored_candidates.sort(key=lambda x: (x[1], x[2]), reverse=True)
        top_candidates = scored_candidates[:top_k]

        results = []
        for rank, (doc_id, score, _) in enumerate(top_candidates, 1):
            raw_doc = self.doc_lookup[doc_id]
            content_snippet = str(raw_doc.get("content", "")).strip()
            if len(content_snippet) > 200:
                content_snippet = content_snippet[:197] + "..."

            results.append({
                "rank": rank,
                "doc_id": doc_id,
                "title": raw_doc.get("title", ""),
                "content_snippet": content_snippet,
                "event_date": raw_doc.get("event_date", ""),
                "event_location": raw_doc.get("event_location", ""),
                "category": raw_doc.get("category", ""),
                "performers": raw_doc.get("performers", ""),
                "source_name": raw_doc.get("source_name", ""),
                "source_url": raw_doc.get("source_url", ""),
                "score": round(score, 4),
                "score_formatted": f"{score:.4f}",
                "method": "Jaccard Similarity",
            })

        elapsed_ms = (time.perf_counter() - start_time) * 1000

        return {
            "query": query,
            "processed_query": processed_query,
            "method": "Jaccard Similarity (Token Set)",
            "total_found": total_found,
            "execution_time_ms": round(elapsed_ms, 2),
            "results": results,
        }
