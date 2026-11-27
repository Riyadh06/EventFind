"""
EVENTFIND — GUI Streamlit Utama
Mesin Pencari Agenda Event Kebudayaan dan Seni Hiburan
Kelompok 10 - Penelusuran Informasi (2026/2027)
"""

import sys
import textwrap
import time
from pathlib import Path

# Setup path agar root project selalu terdaftar
PROJECT_ROOT = Path(__file__).resolve().parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import pandas as pd
import streamlit as st

from components.charts import (
    create_categories_bar_chart,
    create_evaluation_bar_chart,
    create_per_query_ap_chart,
    create_sources_donut_chart,
)
from components.comparison_ui import render_comparison_view
from components.search_ui import render_event_card
from database.db_manager import DatabaseManager
from evaluation.evaluator import IREvaluator
from indexing.indexer import InvertedIndex
from retrieval.comparator import RetrievalComparator
from retrieval.cosine_similarity import CosineSimilarityModel
from retrieval.jaccard_similarity import JaccardSimilarityModel

# -------------------------------------------------------------
# Konfigurasi Halaman Streamlit
# -------------------------------------------------------------
st.set_page_config(
    page_title="EVENTFIND — Agenda Budaya & Seni Indonesia",
    page_icon="🎭",
    layout="wide",
    initial_sidebar_state="expanded",
)

# -------------------------------------------------------------
# Custom Styling (CSS) Modern & Minimalis
# -------------------------------------------------------------
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

    html, body, [class*="css"] {
        font-family: 'Plus Jakarta Sans', sans-serif;
    }

    .main-header {
        background: linear-gradient(135deg, #1E1B4B 0%, #312E81 50%, #4338CA 100%);
        padding: 36px 32px;
        border-radius: 16px;
        color: white;
        margin-bottom: 24px;
        box-shadow: 0 4px 14px rgba(49, 46, 129, 0.15);
    }
    .main-title {
        font-size: 32px;
        font-weight: 800;
        letter-spacing: -0.5px;
        margin-bottom: 6px;
    }
    .main-tagline {
        font-size: 16px;
        font-weight: 400;
        color: #C7D2FE;
        margin-bottom: 0px;
    }
    .stat-card {
        background: white;
        border: 1px solid #E5E7EB;
        border-radius: 12px;
        padding: 16px 20px;
        text-align: center;
        box-shadow: 0 1px 2px rgba(0,0,0,0.05);
    }
    .stat-number {
        font-size: 26px;
        font-weight: 800;
        color: #4F46E5;
    }
    .stat-label {
        font-size: 13px;
        color: #6B7280;
        font-weight: 600;
        margin-top: 2px;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# -------------------------------------------------------------
# Resource Caching untuk Akselerasi Model IR
# -------------------------------------------------------------
@st.cache_resource(show_spinner="Memuat korpus dokumen & model IR...")
def get_cached_resources():
    """Menginisialisasi koneksi database, indexer, dan model retrieval dengan caching."""
    db = DatabaseManager()
    indexer = InvertedIndex()
    # Muat index dari disk jika ada, jika belum buat baru
    if not indexer.load_index():
        indexer.build_index()
        indexer.save_index()

    cosine_model = CosineSimilarityModel()
    jaccard_model = JaccardSimilarityModel(indexer=indexer)
    comparator = RetrievalComparator(cosine_model=cosine_model, jaccard_model=jaccard_model)
    evaluator = IREvaluator(cosine_model=cosine_model, jaccard_model=jaccard_model)

    return db, indexer, cosine_model, jaccard_model, comparator, evaluator


db, indexer, cosine_model, jaccard_model, comparator, evaluator = get_cached_resources()


# -------------------------------------------------------------
# Navigasi Sidebar
# -------------------------------------------------------------
with st.sidebar:
    st.markdown(
        textwrap.dedent(
            """
            <div style="text-align: center; padding: 12px 0 18px 0;">
                <span style="font-size: 40px;">🎭</span>
                <h2 style="margin: 4px 0 0 0; color: #1E1B4B; font-weight: 800; font-size: 22px;">EVENTFIND</h2>
                <div style="font-size: 12px; color: #6B7280; font-weight: 500;">Vertical Search Engine Agenda Event</div>
                <div style="font-size: 11px; background-color: #EEF2FF; color: #4338CA; padding: 2px 8px; border-radius: 9999px; display: inline-block; margin-top: 6px; font-weight: 700;">
                    Kelompok 10 • 2026/2027
                </div>
            </div>
            """
        ),
        unsafe_allow_html=True,
    )

    page = st.radio(
        "PILIH HALAMAN:",
        [
            "🏠 Beranda & Pencarian",
            "⚖️ Perbandingan Algoritma",
            "📈 Evaluasi Model IR",
            "🗄️ Database Event",
            "ℹ️ Tentang EVENTFIND",
        ],
        index=0,
    )

    st.markdown("---")
    db_stats = db.get_statistics()
    st.markdown(
        textwrap.dedent(
            f"""
            <div style="font-size: 12px; color: #4B5563; line-height: 1.6;">
                <b>Status Sistem:</b><br>
                • Total Dokumen: <b>{db_stats['total']}</b><br>
                • Dokumen Terproses: <b>{db_stats['processed_count']}</b><br>
                • Kosakata (Vocabulary): <b>{len(indexer.index)} term</b><br>
                • Status Index: <span style="color: #059669; font-weight: 700;">Aktif ✅</span>
            </div>
            """
        ),
        unsafe_allow_html=True,
    )


# -------------------------------------------------------------
# Inisialisasi Session State
# -------------------------------------------------------------
if "search_query" not in st.session_state:
    st.session_state["search_query"] = "konser musik festival"
if "selected_algo" not in st.session_state:
    st.session_state["selected_algo"] = "Cosine Similarity (TF-IDF)"
if "comparison_query" not in st.session_state:
    st.session_state["comparison_query"] = "festival seni tari nusantara"
if "home_searched_query" not in st.session_state:
    st.session_state["home_searched_query"] = ""
if "home_selected_algo" not in st.session_state:
    st.session_state["home_selected_algo"] = "Cosine Similarity (TF-IDF)"


# =============================================================
# HALAMAN 1 — BERANDA & PENCARIAN
# =============================================================
if page == "🏠 Beranda & Pencarian":
    st.markdown(
        textwrap.dedent(
            """
            <div class="main-header">
                <div style="display: flex; align-items: center; gap: 14px;">
                    <span style="font-size: 46px;">🎭</span>
                    <div>
                        <div class="main-title">EVENTFIND</div>
                        <div class="main-tagline">Temukan Agenda Budaya dan Seni Hiburan Indonesia</div>
                    </div>
                </div>
            </div>
            """
        ),
        unsafe_allow_html=True,
    )

    # Search Box di Beranda
    with st.container():
        sc1, sc2 = st.columns([3, 1])
        with sc1:
            home_query = st.text_input(
                "Kata Kunci Pencarian Event:",
                value=st.session_state.get("home_searched_query", ""),
                placeholder="Misal: konser musik jazz, pameran seni rupa, festival tari bali...",
                label_visibility="collapsed",
            )
        with sc2:
            current_algo_idx = 0 if "Cosine" in st.session_state.get("home_selected_algo", "") else 1
            home_algo = st.selectbox(
                "Pilihan Algoritma:",
                ["Cosine Similarity (TF-IDF)", "Jaccard Similarity"],
                index=current_algo_idx,
                label_visibility="collapsed",
            )

        # Query Chips Rekomendasi
        st.markdown("<div style='font-size: 12.5px; color: #6B7280; margin: 4px 0 12px 0;'>💡 Contoh pencarian: </div>", unsafe_allow_html=True)
        chip_cols = st.columns(5)
        sample_chips = [
            "konser musik jazz festival",
            "pameran seni lukis",
            "festival tari nusantara",
            "pertunjukan teater wayang",
            "bazaar kuliner malam",
        ]
        for idx, chip in enumerate(sample_chips):
            with chip_cols[idx]:
                if st.button(chip, key=f"chip_{idx}", use_container_width=True):
                    st.session_state["home_searched_query"] = chip
                    st.session_state["home_selected_algo"] = home_algo
                    st.session_state["search_query"] = chip
                    st.session_state["selected_algo"] = home_algo
                    st.rerun()

        if st.button("🔍 Cari Agenda Event Sekarang", type="primary", use_container_width=True):
            if home_query.strip():
                st.session_state["home_searched_query"] = home_query.strip()
                st.session_state["home_selected_algo"] = home_algo
                st.session_state["search_query"] = home_query.strip()
                st.session_state["selected_algo"] = home_algo
                st.rerun()
            else:
                st.warning("Silakan masukkan kata kunci pencarian terlebih dahulu.")

    # Tampilkan Hasil Pencarian Langsung di Halaman Beranda (Jika Sudah Melakukan Pencarian)
    active_home_q = st.session_state.get("home_searched_query", "").strip()
    active_home_algo = st.session_state.get("home_selected_algo", "Cosine Similarity (TF-IDF)")

    if active_home_q:
        st.markdown("---")
        
        # Jalankan algoritma retrieval
        if "Cosine" in active_home_algo:
            h_res = cosine_model.search(active_home_q, top_k=10)
        else:
            h_res = jaccard_model.search(active_home_q, top_k=10)

        st.markdown(
            textwrap.dedent(
                f"""
                <div style="background-color: #F8FAFC; border: 1px solid #E2E8F0; border-radius: 10px; padding: 12px 16px; margin: 12px 0 16px 0; font-size: 13.5px; color: #334155;">
                    🔍 Hasil pencarian untuk <b>"{h_res['query']}"</b> (Term Preprocessing: <code>{h_res['processed_query']}</code>)<br>
                    Metode: <b>{h_res['method']}</b> • Total Ditemukan: <b>{h_res['total_found']} dokumen</b> • Waktu Penelusuran: <b>{h_res['execution_time_ms']} ms</b>
                </div>
                """
            ),
            unsafe_allow_html=True,
        )

        h_results = h_res.get("results", [])
        if h_results:
            rh_c1, rh_c2 = st.columns([3, 1])
            with rh_c1:
                st.markdown(f"#### 🎯 Menampilkan Top {len(h_results)} Hasil Teratas:")
            with rh_c2:
                if st.button("❌ Bersihkan Hasil", key="clear_home_res", use_container_width=True):
                    st.session_state["home_searched_query"] = ""
                    st.rerun()

            for item in h_results:
                render_event_card(item)
        else:
            st.warning(f"Tidak ditemukan dokumen yang cocok untuk kata kunci '{active_home_q}'. Coba gunakan kata kunci lainnya.")

    st.markdown("---")

    # Statistik Jumlah Dokumen & Sumber Data
    st.subheader("📊 Statistik Korpus Dokumen EVENTFIND")
    stat1, stat2, stat3, stat4 = st.columns(4)

    with stat1:
        st.markdown(
            textwrap.dedent(
                f"""
                <div class="stat-card">
                    <div class="stat-number">{db_stats['total']}</div>
                    <div class="stat-label">TOTAL DOKUMEN EVENT</div>
                </div>
                """
            ),
            unsafe_allow_html=True,
        )
    with stat2:
        st.markdown(
            textwrap.dedent(
                f"""
                <div class="stat-card">
                    <div class="stat-number">{len(db_stats['by_source'])}</div>
                    <div class="stat-label">SUMBER WEBSITE RESMI</div>
                </div>
                """
            ),
            unsafe_allow_html=True,
        )
    with stat3:
        st.markdown(
            textwrap.dedent(
                f"""
                <div class="stat-card">
                    <div class="stat-number">{len(indexer.index):,}</div>
                    <div class="stat-label">KOSAKATA TERINDEKS</div>
                </div>
                """
            ),
            unsafe_allow_html=True,
        )
    with stat4:
        st.markdown(
            textwrap.dedent(
                f"""
                <div class="stat-card">
                    <div class="stat-number">{db_stats['processed_count']}</div>
                    <div class="stat-label">DOKUMEN TERPREPROSES</div>
                </div>
                """
            ),
            unsafe_allow_html=True,
        )

    st.markdown("<br>", unsafe_allow_html=True)
    g_col1, g_col2 = st.columns(2)
    with g_col1:
        fig_source = create_sources_donut_chart(db_stats["by_source"])
        st.plotly_chart(fig_source, use_container_width=True)
    with g_col2:
        fig_cat = create_categories_bar_chart(db_stats["by_category"], top_n=7)
        st.plotly_chart(fig_cat, use_container_width=True)


# =============================================================
# HALAMAN 2 — PERBANDINGAN ALGORITMA
# =============================================================
elif page == "⚖️ Perbandingan Algoritma":
    st.title("⚖️ Perbandingan Cosine Similarity vs Jaccard Similarity")
    st.markdown("Membandingkan performa dan perankingan kedua algoritma secara berdampingan untuk query yang sama pada korpus 329 dokumen.")

    c_query_col, c_btn_col = st.columns([4, 1])
    with c_query_col:
        comp_q = st.text_input(
            "Masukkan Query untuk Dibandingkan:",
            value=st.session_state.get("comparison_query", "festival seni tari nusantara"),
        )
    with c_btn_col:
        st.write("&nbsp;")
        run_comp_btn = st.button("Bandingkan ⚖️", type="primary", use_container_width=True)

    if comp_q.strip():
        comp_result = comparator.compare(comp_q, top_k=10)
        render_comparison_view(comp_result)


# =============================================================
# HALAMAN 4 — EVALUASI MODEL IR
# =============================================================
elif page == "📈 Evaluasi Model IR":
    st.title("📈 Evaluasi Kinerja Algoritma Information Retrieval")
    st.markdown(
        """
        Pengujian kinerja perankingan dihitung berdasarkan **Ground Truth nyata** (*Relevance Judgments*)
        pada seluruh 329 dokumen di database SQLite untuk 5 query standar mata kuliah Penelusuran Informasi.
        """
    )

    summary_eval = evaluator.evaluate_all(k=10)
    cos_sum = summary_eval["cosine"]
    jac_sum = summary_eval["jaccard"]

    # Ringkasan Metrik Kartu
    m1, m2, m3, m4 = st.columns(4)
    with m1:
        st.metric(
            "MAP (Mean Average Precision)",
            f"{cos_sum['map']:.4f}",
            f"Jaccard: {jac_sum['map']:.4f}",
        )
    with m2:
        st.metric(
            "Mean Precision@10",
            f"{cos_sum['mean_precision'] * 100:.1f}%",
            f"Jaccard: {jac_sum['mean_precision'] * 100:.1f}%",
        )
    with m3:
        st.metric(
            "Mean Recall@10",
            f"{cos_sum['mean_recall'] * 100:.1f}%",
            f"Jaccard: {jac_sum['mean_recall'] * 100:.1f}%",
        )
    with m4:
        st.metric(
            "Mean F1-Score@10",
            f"{cos_sum['mean_f1']:.4f}",
            f"Jaccard: {jac_sum['mean_f1']:.4f}",
        )

    st.markdown("---")

    # Grafik Visualisasi Evaluasi
    g1, g2 = st.columns(2)
    with g1:
        fig_eval = create_evaluation_bar_chart(summary_eval)
        st.plotly_chart(fig_eval, use_container_width=True)
    with g2:
        fig_ap = create_per_query_ap_chart(summary_eval["detailed_per_query"])
        st.plotly_chart(fig_ap, use_container_width=True)

    st.markdown("---")

    # Tabel Rincian Per Query
    st.subheader("📋 Rincian Hasil Evaluasi per Query (Top-10)")
    detail_rows = []
    for item in summary_eval["detailed_per_query"]:
        q = item["query"]
        rel_cnt = item["relevant_count"]
        cos = item["cosine"]
        jac = item["jaccard"]

        detail_rows.append({
            "Query Evaluasi": q,
            "Total Dokumen Relevan": rel_cnt,
            "P@10 (Cosine)": f"{cos['precision']:.4f}",
            "P@10 (Jaccard)": f"{jac['precision']:.4f}",
            "R@10 (Cosine)": f"{cos['recall']:.4f}",
            "R@10 (Jaccard)": f"{jac['recall']:.4f}",
            "F1@10 (Cosine)": f"{cos['f1_score']:.4f}",
            "F1@10 (Jaccard)": f"{jac['f1_score']:.4f}",
            "AP@10 (Cosine)": f"{cos['average_precision']:.4f}",
            "AP@10 (Jaccard)": f"{jac['average_precision']:.4f}",
        })

    df_eval = pd.DataFrame(detail_rows)
    st.dataframe(df_eval, use_container_width=True, hide_index=True)


# =============================================================
# HALAMAN 5 — DATABASE EVENT
# =============================================================
elif page == "🗄️ Database Event":
    st.title("🗄️ Eksplorasi Korpus Database EVENTFIND")
    st.markdown(f"Daftar dokumen event kebudayaan dan seni hiburan yang berhasil dikumpulkan (Total: **{db_stats['total']} dokumen**).")

    all_docs = db.get_all_documents()
    df_raw = pd.DataFrame(all_docs)

    # Filter Box
    f_col1, f_col2, f_col3 = st.columns([2, 1, 1])
    with f_col1:
        search_filter = st.text_input("🔍 Cari dalam Judul / Lokasi:", "")
    with f_col2:
        source_options = ["Semua Sumber"] + sorted(list(db_stats["by_source"].keys()))
        selected_source = st.selectbox("Filter Sumber:", source_options)
    with f_col3:
        cat_options = ["Semua Kategori"] + sorted(list(set(df_raw["category"].dropna())))
        selected_cat = st.selectbox("Filter Kategori:", cat_options[:15])

    # Terapkan filter
    df_filtered = df_raw.copy()
    if search_filter:
        df_filtered = df_filtered[
            df_filtered["title"].str.contains(search_filter, case=False, na=False)
            | df_filtered["event_location"].str.contains(search_filter, case=False, na=False)
        ]
    if selected_source != "Semua Sumber":
        df_filtered = df_filtered[df_filtered["source_name"] == selected_source]
    if selected_cat != "Semua Kategori":
        df_filtered = df_filtered[df_filtered["category"] == selected_cat]

    st.markdown(f"Menampilkan **{len(df_filtered)}** dari {len(df_raw)} dokumen.")

    # Kolom tampilan tabel
    display_cols = ["id", "title", "category", "event_date", "event_location", "source_name", "crawled_at"]
    st.dataframe(
        df_filtered[display_cols],
        column_config={
            "id": "ID",
            "title": "Judul Event",
            "category": "Kategori",
            "event_date": "Tanggal",
            "event_location": "Lokasi",
            "source_name": "Sumber",
            "crawled_at": "Waktu Crawl",
        },
        use_container_width=True,
        hide_index=True,
    )

    st.markdown("---")
    st.subheader("🔍 Pratinjau Dokumen Berdasarkan ID")
    selected_id = st.number_input("Masukkan ID Dokumen:", min_value=1, max_value=db_stats["total"], value=1, step=1)
    doc_detail = db.get_document_by_id(int(selected_id))
    if doc_detail:
        d1, d2 = st.columns(2)
        with d1:
            st.markdown(f"**Judul:** {doc_detail['title']}")
            st.markdown(f"**Sumber:** {doc_detail['source_name']} ([Buka Tautan Asli]({doc_detail['source_url']}))")
            st.markdown(f"**Tanggal:** {doc_detail['event_date']}")
            st.markdown(f"**Lokasi:** {doc_detail['event_location']}")
            st.markdown(f"**Kategori:** {doc_detail['category']}")
            st.markdown(f"**Pengisi Acara:** {doc_detail['performers']}")
        with d2:
            st.markdown("**Deskripsi Dokumen Asli:**")
            st.text_area("", value=doc_detail.get("content", ""), height=120, disabled=True, label_visibility="collapsed")
            st.markdown("**Teks Hasil Preprocessing (Sastrawi):**")
            st.text_area("", value=doc_detail.get("processed_content", ""), height=100, disabled=True, label_visibility="collapsed")


# =============================================================
# HALAMAN 6 — TENTANG EVENTFIND
# =============================================================
elif page == "ℹ️ Tentang EVENTFIND":
    st.title("ℹ️ Tentang Sistem EVENTFIND")
    st.markdown(
        """
        ### 🎭 EVENTFIND — Vertical Search Engine Agenda Event Seni & Budaya Indonesia
        **EVENTFIND** adalah sistem mesin pencari vertikal (*Vertical Search Engine*) khusus untuk menelusuri agenda seni,
        kebudayaan, festival, pameran, dan hiburan di Indonesia.

        Sistem ini dibangun untuk memenuhi tugas akhir mata kuliah **Penelusuran Informasi (Information Retrieval) 2026/2027**, **Kelompok 10**.

        ---

        ### ⚙️ Arsitektur & Pipeline Sistem
        Sistem mengimplementasikan alur kerja Information Retrieval modern secara menyeluruh:

        1. **Web Crawling & Data Ingestion:**
           - Pengumpulan otomatis minimal 300 dokumen event nyata dari **Loket.com**, **EventBanget.com**, dan **EventKampus.com**.
           - Dilengkapi *polite delay*, pencegahan duplikasi berbasis constraint URL unik, dan penyimpanan salinan mentah di `data/raw/`.

        2. **Database Management (SQLite):**
           - Penyimpanan dokumen terstruktur di `data/database.db` mencakup judul, deskripsi, tanggal, lokasi, kategori, pengisi acara, dan metadata sumber.

        3. **Indonesian Text Preprocessing (PySastrawi):**
           - **Case Folding:** Normalisasi huruf kecil (*lowercase*).
           - **Cleaning:** Pembersihan URL, tag HTML, angka numerik, dan simbol/tanda baca.
           - **Tokenization:** Pemecahan teks menjadi token kata dasar.
           - **Stopword Removal:** Eliminasi kata hubung Bahasa Indonesia non-informatif.
           - **Stemming (Sastrawi) dengan Memoization:** Reduksi kata berimbuhan menjadi kata dasar dengan kamus cache untuk performa tinggi.

        4. **Inverted Indexing:**
           - Struktur postings list memetakan term kata dasar ke daftar ID dokumen dan frekuensinya.
           - Disimpan dalam bentuk serialisasi JSON di `data/processed/index/inverted_index.json` untuk pencarian berkecepatan tinggi.

        5. **Retrieval Algorithms:**
           - **Cosine Similarity (TF-IDF):** Pembobotan *Term Frequency - Inverse Document Frequency* dengan normalisasi L2 pada ruang vektor.
           - **Jaccard Similarity:** Pengukuran derajat irisan himpunan token $J(A,B) = \\frac{|A \\cap B|}{|A \\cup B|}$.

        6. **Evaluasi Objektif (Ground Truth):**
           - Evaluasi ilmiah menggunakan metrik **Precision@K**, **Recall@K**, **F1-Score@K**, dan **MAP (Mean Average Precision)** berdasarkan penilaian relevansi dokumen aktual.

        ---

        ### 👥 Kelompok 10 — Penelusuran Informasi
        - Semester 5 / Tahun Akademik 2026/2027
        - Teknologi: Python 3.12, Streamlit, SQLite, Scikit-Learn, PySastrawi, Plotly, BeautifulSoup4, Requests, Pytest.
        """
    )
