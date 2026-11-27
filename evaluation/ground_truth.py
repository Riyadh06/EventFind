"""
Ground Truth Dataset untuk Evaluasi Mesin Pencari EVENTFIND
Menyediakan himpunan dokumen relevan (*relevance judgments*) yang nyata dan terverifikasi
dari korpus database untuk 5 query evaluasi standar agenda seni, budaya, dan hiburan.
Kelompok 10 - Penelusuran Informasi
"""

import json
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Union

from config.settings import PROCESSED_DATA_DIR
from database.db_manager import DatabaseManager


GROUND_TRUTH_FILE = PROCESSED_DATA_DIR / "ground_truth.json"

# Daftar 5 query standar evaluasi penelusuran informasi
EVALUATION_QUERIES = [
    "konser musik festival",
    "pameran seni lukis",
    "tari tradisional budaya",
    "pertunjukan teater wayang",
    "bazaar kuliner festival",
]

# Kriteria kata kunci relevansi aktual per query
QUERY_RELEVANCE_CRITERIA: Dict[str, Dict[str, Any]] = {
    "konser musik festival": {
        "required_any": ["konser", "musik", "music", "band", "jazz", "rock", "pop", "sing", "lagu"],
        "supporting": ["festival", "fest", "live", "stage", "musisi", "orkestra"],
        "description": "Event yang menyajikan pertunjukan musik langsung, konser, atau festival musik.",
    },
    "pameran seni lukis": {
        "required_any": ["pameran", "pamer", "expo", "galeri", "exhibition", "show"],
        "supporting": ["seni", "lukis", "karya", "rupa", "art", "visual", "desain"],
        "description": "Event yang menampilkan pameran karya seni rupa, galeri lukisan, atau visual art.",
    },
    "tari tradisional budaya": {
        "required_any": ["tari", "dance", "tarian", "penari", "koreografi"],
        "supporting": ["tradisional", "budaya", "culture", "adat", "nusantara", "daerah", "etnik"],
        "description": "Event pertunjukan seni tari, tari tradisional nusantara, atau festival kebudayaan daerah.",
    },
    "pertunjukan teater wayang": {
        "required_any": ["teater", "theatre", "wayang", "drama", "lakon", "sandiwara"],
        "supporting": ["pentas", "pementasan", "seni", "budaya", "dalang", "panggung", "aktor"],
        "description": "Event pertunjukan seni panggung teater, drama, atau pementasan wayang kulit/orang.",
    },
    "bazaar kuliner festival": {
        "required_any": ["bazaar", "bazar", "kuliner", "food", "makanan", "jajanan"],
        "supporting": ["festival", "fest", "market", "pasar", "fair", "umkm", "tenant"],
        "description": "Event pesta kuliner, festival jajanan tradisional/modern, atau bazaar makanan.",
    },
}


def build_ground_truth(db_manager: Optional[DatabaseManager] = None) -> Dict[str, List[int]]:
    """
    Membangun ground truth relevansi nyata dari database SQLite.
    Setiap dokumen dinilai relevan jika memenuhi kriteria kata kunci wajib dan pendukung.
    """
    db = db_manager if db_manager else DatabaseManager()
    all_docs = db.get_all_documents()

    ground_truth: Dict[str, List[int]] = {}

    for query_str, criteria in QUERY_RELEVANCE_CRITERIA.items():
        relevant_ids = []
        req_words = criteria["required_any"]
        sup_words = criteria["supporting"]

        for doc in all_docs:
            doc_id = int(doc["id"])
            title = str(doc.get("title", "")).lower()
            category = str(doc.get("category", "")).lower()
            content = str(doc.get("content", "")).lower()

            combined_text = f"{title} {category} {content}"

            # Cek syarat kata wajib
            has_required = any(word in combined_text for word in req_words)
            # Cek syarat kata pendukung
            has_supporting = any(word in combined_text for word in sup_words)

            if has_required and has_supporting:
                relevant_ids.append(doc_id)

        ground_truth[query_str] = sorted(relevant_ids)

    # Simpan ke file disk untuk persistensi dan auditabilitas
    PROCESSED_DATA_DIR.mkdir(parents=True, exist_ok=True)
    with open(GROUND_TRUTH_FILE, "w", encoding="utf-8") as f:
        json.dump(
            {
                "description": "Ground Truth Relevance Judgments untuk EVENTFIND (Kelompok 10)",
                "total_queries": len(ground_truth),
                "queries": ground_truth,
            },
            f,
            indent=2,
            ensure_ascii=False,
        )

    return ground_truth


def get_ground_truth(force_rebuild: bool = False) -> Dict[str, Set[int]]:
    """
    Mengambil ground truth yang sudah tersimpan atau membangun baru jika belum ada.
    Mengembalikan dict pemetaan query -> Set[relevant_doc_id].
    """
    if force_rebuild or not GROUND_TRUTH_FILE.exists():
        raw_gt = build_ground_truth()
    else:
        with open(GROUND_TRUTH_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            raw_gt = data.get("queries", {})

    # Konversi list ID menjadi Set[int]
    return {q: set(map(int, ids)) for q, ids in raw_gt.items()}
