"""
Komponen UI Kartu Hasil Pencarian untuk EVENTFIND
Merender kartu event responsif dengan tipografi modern, badge rapi,
dan tautan menuju dokumen sumber asli menggunakan komponen kontainer Streamlit.
Kelompok 10 - Penelusuran Informasi
"""

from typing import Any, Dict
import streamlit as st


def render_event_card(item: Dict[str, Any], show_method: bool = False) -> None:
    """Merender satu kartu hasil pencarian event modern yang rapi dan responsif."""
    rank = item.get("rank", 1)
    title = item.get("title", "Event Tanpa Judul")
    snippet = item.get("content_snippet", "")
    date = item.get("event_date", "Lihat jadwal")
    loc = item.get("event_location", "Indonesia")
    cat = item.get("category", "Seni & Budaya")
    performers = item.get("performers", "")
    source = item.get("source_name", "Web")
    url = item.get("source_url", "#")
    score = item.get("score_formatted", "0.0000")
    method = item.get("method", "")

    # Gunakan st.container(border=True) agar terjamin berbentuk kartu tanpa isu spasi HTML
    with st.container(border=True):
        col_badge, col_score = st.columns([3, 1])
        with col_badge:
            method_badge = f" &nbsp; :gray-background[{method}]" if show_method else ""
            st.markdown(
                f"**:blue-background[#{rank}]** &nbsp; "
                f"**:green-background[🌐 {source}]** &nbsp; "
                f":violet-background[🏷️ {cat}]"
                f"{method_badge}"
            )
        with col_score:
            st.markdown(
                f"<div style='text-align: right; font-weight: 700; color: #059669; font-size: 14px;'>"
                f"Similarity: {score}</div>",
                unsafe_allow_html=True,
            )

        # Judul Event dengan tautan
        st.markdown(f"#### [{title}]({url})")

        # Cuplikan deskripsi
        if snippet:
            st.write(snippet)

        st.markdown(
            f"<div style='font-size: 13px; color: #4B5563; margin-top: 8px;'>"
            f"📅 <b>Tanggal:</b> {date} &nbsp; | &nbsp; "
            f"📍 <b>Lokasi:</b> {loc}"
            f"{f' &nbsp; | &nbsp; 🎭 <b>Pengisi:</b> {performers}' if performers and len(performers) < 40 else ''}"
            f"</div>",
            unsafe_allow_html=True,
        )

        st.markdown("<div style='margin-top: 6px;'></div>", unsafe_allow_html=True)
        col_space, col_btn = st.columns([4, 1.2])
        with col_btn:
            st.link_button("Lihat Dokumen Asli ↗", url, use_container_width=True)
