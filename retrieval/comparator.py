"""
Retrieval Comparator untuk EVENTFIND
Membandingkan hasil perankingan Cosine Similarity dan Jaccard Similarity secara berdampingan
untuk query yang sama pada korpus dokumen yang identik.
Kelompok 10 - Penelusuran Informasi
"""

from typing import Any, Dict, List, Optional

from retrieval.cosine_similarity import CosineSimilarityModel
from retrieval.jaccard_similarity import JaccardSimilarityModel


class RetrievalComparator:
    """Manajer komparasi performa dan perankingan Cosine Similarity vs Jaccard Similarity."""

    def __init__(
        self,
        cosine_model: Optional[CosineSimilarityModel] = None,
        jaccard_model: Optional[JaccardSimilarityModel] = None,
    ):
        self.cosine_model = cosine_model if cosine_model else CosineSimilarityModel()
        self.jaccard_model = jaccard_model if jaccard_model else JaccardSimilarityModel()

    def compare(self, query: str, top_k: int = 10) -> Dict[str, Any]:
        """
        Menjalankan kedua algoritma untuk query yang sama dan menyusun matriks perbandingan.
        Mengembalikan:
        - query & processed_query
        - cosine_data & jaccard_data
        - comparison_table: list baris gabungan dengan ranking dan selisih posisi
        - overlap_count: jumlah dokumen yang sama-sama masuk top-k
        """
        cosine_res = self.cosine_model.search(query, top_k=top_k)
        jaccard_res = self.jaccard_model.search(query, top_k=top_k)

        cosine_list = cosine_res.get("results", [])
        jaccard_list = jaccard_res.get("results", [])

        # Petakan dokumen dan ranking masing-masing
        cosine_ranks = {item["doc_id"]: (item["rank"], item["score"], item["title"]) for item in cosine_list}
        jaccard_ranks = {item["doc_id"]: (item["rank"], item["score"], item["title"]) for item in jaccard_list}

        # Himpunan seluruh doc_id yang muncul di top_k salah satu atau kedua algoritma
        all_doc_ids = list(dict.fromkeys(
            [item["doc_id"] for item in cosine_list] + [item["doc_id"] for item in jaccard_list]
        ))

        comparison_table: List[Dict[str, Any]] = []
        overlap_count = 0

        for doc_id in all_doc_ids:
            in_cosine = doc_id in cosine_ranks
            in_jaccard = doc_id in jaccard_ranks

            c_rank = cosine_ranks[doc_id][0] if in_cosine else None
            c_score = cosine_ranks[doc_id][1] if in_cosine else 0.0

            j_rank = jaccard_ranks[doc_id][0] if in_jaccard else None
            j_score = jaccard_ranks[doc_id][1] if in_jaccard else 0.0

            title = cosine_ranks[doc_id][2] if in_cosine else jaccard_ranks[doc_id][2]

            # Analisis selisih ranking
            if in_cosine and in_jaccard:
                overlap_count += 1
                rank_diff = j_rank - c_rank
                if rank_diff == 0:
                    status = "Ranking Sama"
                elif rank_diff > 0:
                    status = f"Cosine Lebih Tinggi (+{rank_diff})"
                else:
                    status = f"Jaccard Lebih Tinggi (+{abs(rank_diff)})"
            elif in_cosine:
                rank_diff = None
                status = "Hanya di Top-K Cosine"
            else:
                rank_diff = None
                status = "Hanya di Top-K Jaccard"

            comparison_table.append({
                "doc_id": doc_id,
                "title": title,
                "cosine_rank": c_rank if c_rank is not None else "-",
                "cosine_score": c_score,
                "jaccard_rank": j_rank if j_rank is not None else "-",
                "jaccard_score": j_score,
                "rank_difference": rank_diff,
                "status": status,
            })

        # Urutkan tabel: yang muncul di kedua algoritma didahulukan
        comparison_table.sort(
            key=lambda x: (
                0 if x["cosine_rank"] != "-" and x["jaccard_rank"] != "-" else 1,
                x["cosine_rank"] if x["cosine_rank"] != "-" else 999,
                x["jaccard_rank"] if x["jaccard_rank"] != "-" else 999,
            )
        )

        overlap_percentage = round((overlap_count / max(top_k, 1)) * 100, 1)

        return {
            "query": query,
            "processed_query": cosine_res.get("processed_query", ""),
            "cosine_data": cosine_res,
            "jaccard_data": jaccard_res,
            "comparison_table": comparison_table,
            "overlap_count": overlap_count,
            "overlap_percentage": overlap_percentage,
            "top_k": top_k,
        }
