"""
Komponen UI Perbandingan Algoritma untuk EVENTFIND
Menampilkan perbandingan berdampingan Cosine Similarity vs Jaccard Similarity,
metrik overlap, tabel pergeseran ranking, dan grafik perbandingan.
Kelompok 10 - Penelusuran Informasi
"""

import textwrap
from typing import Any, Dict
import pandas as pd
import streamlit as st

from components.charts import create_comparison_score_chart
from components.search_ui import render_event_card


def render_comparison_view(comp_result: Dict[str, Any]) -> None:
    """Merender tampilan perbandingan dua kolom algoritma secara komparatif."""
    query = comp_result["query"]
    proc_query = comp_result["processed_query"]
    cos_data = comp_result["cosine_data"]
    jac_data = comp_result["jaccard_data"]
    comp_table = comp_result["comparison_table"]
    overlap_cnt = comp_result["overlap_count"]
    overlap_pct = comp_result["overlap_percentage"]
    top_k = comp_result["top_k"]

    # 1. Metrik Banner
    banner_html = textwrap.dedent(
        f"""
        <div style="background: linear-gradient(135deg, #EEF2FF 0%, #F5F3FF 100%); border: 1px solid #C7D2FE; border-radius: 12px; padding: 16px 20px; margin-bottom: 24px;">
            <h4 style="margin: 0 0 6px 0; color: #3730A3;">⚖️ Perbandingan Algoritma untuk Query: "{query}"</h4>
            <div style="color: #4B5563; font-size: 13.5px;">
                <b>Query Terproses (Sastrawi):</b> <code>{proc_query}</code>
            </div>
        </div>
        """
    )
    st.markdown(banner_html, unsafe_allow_html=True)

    m1, m2, m3, m4 = st.columns(4)
    with m1:
        st.metric("Total Match Cosine", cos_data["total_found"])
    with m2:
        st.metric("Total Match Jaccard", jac_data["total_found"])
    with m3:
        st.metric(f"Overlap Top-{top_k}", f"{overlap_cnt} Dokumen", f"{overlap_pct}% kesamaan")
    with m4:
        st.metric(
            "Waktu Penelusuran",
            f"{cos_data['execution_time_ms']} ms",
            f"Jaccard: {jac_data['execution_time_ms']} ms",
        )

    st.markdown("---")

    # 2. Dua Kolom Hasil Pencarian Berdampingan
    col_left, col_right = st.columns(2)

    with col_left:
        st.markdown(
            '<div style="background-color: #4F46E5; color: white; padding: 10px 14px; border-radius: 8px 8px 0 0; font-weight: 700; font-size: 15px;">🔵 1. Cosine Similarity (TF-IDF)</div>',
            unsafe_allow_html=True,
        )
        cos_results = cos_data.get("results", [])
        if cos_results:
            for item in cos_results:
                render_event_card(item)
        else:
            st.info("Tidak ada dokumen yang cocok untuk Cosine Similarity.")

    with col_right:
        st.markdown(
            '<div style="background-color: #EC4899; color: white; padding: 10px 14px; border-radius: 8px 8px 0 0; font-weight: 700; font-size: 15px;">🟣 2. Jaccard Similarity (Token Set)</div>',
            unsafe_allow_html=True,
        )
        jac_results = jac_data.get("results", [])
        if jac_results:
            for item in jac_results:
                render_event_card(item)
        else:
            st.info("Tidak ada dokumen yang cocok untuk Jaccard Similarity.")

    st.markdown("---")

    # 3. Visualisasi Grafik Skor
    if comp_table:
        st.subheader("📊 Visualisasi Perbandingan Skor Kemiripan")
        fig = create_comparison_score_chart(comp_table, top_n=8)
        st.plotly_chart(fig, use_container_width=True)

    # 4. Tabel Perbandingan Ranking & Status Pergeseran
    st.subheader("📋 Matriks Komparasi Ranking Dokumen")
    if comp_table:
        df_comp = pd.DataFrame([
            {
                "Doc ID": r["doc_id"],
                "Judul Event": r["title"],
                "Rank Cosine": r["cosine_rank"],
                "Skor Cosine": f"{r['cosine_score']:.4f}",
                "Rank Jaccard": r["jaccard_rank"],
                "Skor Jaccard": f"{r['jaccard_score']:.4f}",
                "Status Ranking": r["status"],
            }
            for r in comp_table
        ])
        st.dataframe(df_comp, use_container_width=True, hide_index=True)
