"""
Cosine Similarity Model untuk EVENTFIND
Mengimplementasikan Vector Space Model (VSM) dengan pembobotan TF-IDF dan Cosine Similarity.
Kelompok 10 - Penelusuran Informasi
"""

import time
from typing import Any, Dict, List, Optional, Union

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from config.settings import MAX_SEARCH_RESULTS, SIMILARITY_THRESHOLD
from database.db_manager import DatabaseManager
from preprocessing.text_processor import default_preprocessor


class CosineSimilarityModel:
    """Model penelusuran informasi berbasis TF-IDF dan Cosine Similarity."""

    def __init__(self, documents: Optional[List[Dict[str, Any]]] = None):
        self.doc_ids: List[int] = []
        self.doc_lookup: Dict[int, Dict[str, Any]] = {}
        self.corpus_texts: List[str] = []

        self.vectorizer = TfidfVectorizer(
            token_pattern=r"(?u)\b\w+\b",
            norm="l2",
            use_idf=True,
            smooth_idf=True,
            sublinear_tf=True,
        )
        self.tfidf_matrix = None

        if documents is not None:
            self.fit(documents)
        else:
            self.load_from_database()

    def load_from_database(self) -> None:
        """Memuat dokumen dari database dan membangun representasi TF-IDF."""
        db = DatabaseManager()
        docs = db.get_all_documents()
        valid_docs = [
            d for d in docs
            if d.get("processed_content") and str(d["processed_content"]).strip()
        ]
        self.fit(valid_docs)

    def fit(self, documents: List[Dict[str, Any]]) -> None:
        """Membangun vocabulary dan matriks TF-IDF korpus dokumen."""
        self.doc_ids = []
        self.doc_lookup = {}
        self.corpus_texts = []

        for doc in documents:
            doc_id = int(doc["id"])
            self.doc_ids.append(doc_id)
            self.doc_lookup[doc_id] = doc
            self.corpus_texts.append(str(doc.get("processed_content", "")))

        if self.corpus_texts:
            self.tfidf_matrix = self.vectorizer.fit_transform(self.corpus_texts)
        else:
            self.tfidf_matrix = None

    def search(
        self,
        query: str,
        top_k: int = MAX_SEARCH_RESULTS,
        threshold: float = SIMILARITY_THRESHOLD,
    ) -> Dict[str, Any]:
        """
        Mengeksekusi penelusuran Cosine Similarity untuk query pengguna.
        Mengembalikan kamus berisi:
        - query: str
        - processed_query: str
        - total_found: int
        - execution_time_ms: float
        - results: List[Dict[str, Any]] (maksimal top_k hasil teratas)
        """
        start_time = time.perf_counter()

        processed_query = str(default_preprocessor.preprocess_text(query, return_tokens=False)).strip()
        if not processed_query or self.tfidf_matrix is None or len(self.doc_ids) == 0:
            elapsed_ms = (time.perf_counter() - start_time) * 1000
            return {
                "query": query,
                "processed_query": processed_query,
                "method": "Cosine Similarity (TF-IDF)",
                "total_found": 0,
                "execution_time_ms": round(elapsed_ms, 2),
                "results": [],
            }

        # Transformasi query ke ruang vektor TF-IDF menggunakan vocabulary yang sama
        query_vector = self.vectorizer.transform([processed_query])

        # Hitung skor Cosine Similarity
        similarity_scores = cosine_similarity(query_vector, self.tfidf_matrix)[0]

        # Filter dokumen dengan skor di atas threshold
        matched_indices = np.where(similarity_scores > threshold)[0]
        total_found = len(matched_indices)

        if total_found == 0:
            elapsed_ms = (time.perf_counter() - start_time) * 1000
            return {
                "query": query,
                "processed_query": processed_query,
                "method": "Cosine Similarity (TF-IDF)",
                "total_found": 0,
                "execution_time_ms": round(elapsed_ms, 2),
                "results": [],
            }

        # Urutkan berdasarkan skor kemiripan tertinggi
        ranked_indices = matched_indices[np.argsort(-similarity_scores[matched_indices])]
        top_indices = ranked_indices[:top_k]

        results = []
        for rank, idx in enumerate(top_indices, 1):
            doc_id = self.doc_ids[idx]
            raw_doc = self.doc_lookup[doc_id]
            score = float(similarity_scores[idx])

            # Ambil cuplikan deskripsi (maksimal 200 karakter)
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
                "method": "Cosine Similarity",
            })

        elapsed_ms = (time.perf_counter() - start_time) * 1000

        return {
            "query": query,
            "processed_query": processed_query,
            "method": "Cosine Similarity (TF-IDF)",
            "total_found": total_found,
            "execution_time_ms": round(elapsed_ms, 2),
            "results": results,
        }
